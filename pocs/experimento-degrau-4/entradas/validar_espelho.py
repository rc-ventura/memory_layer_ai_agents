"""O agente espelho se comporta como o JoogleAnalytics de produção? E quais perguntas ele consegue rodar?

Cinco comandos (o porquê está em ../fase-1/validacao-espelho.md):

  extrair   lê um ou mais traces completos (coluna `txt_etap_memo`, CSV ou parquet) e grava um JSONL com uma linha por
            chamada do agente: a pergunta do usuário, os domínios liberados e o perfil do comportamento. Serve para a
            produção e para o espelho: o perfil dos dois sai da mesma regra.
  comparar  avalia o espelho por duas óticas: a configuração (é o mesmo agente?) e o comportamento (age igual?).
            No fim, lista as tabelas que a produção usou e o que falta no espelho.
  conferir  mostra cada chamada extraída, para saber se a pergunta e o texto da tarefa foram lidos certo.
  acesso    separa as perguntas pelas tabelas que a produção usou: liberada, sem acesso, a conferir ou indefinida.
  sortear   das liberadas, tira as quase iguais e sorteia duas listas separadas: a da validação e a do experimento.

O JSONL tem a pergunta do usuário: só grava fora do repositório e não sai do ambiente da base. Na tela saem só
contagens, nomes de tabela, de ferramenta e de modelo, e o código da pergunta (hash). Nenhum modelo julga nada.

Sem argumentos, `extrair` lê as bases 1 e 2, e tudo é gravado na pasta `espelho`, ao lado do repositório.
"""
import argparse
import ast
from collections import Counter, defaultdict
import difflib
import hashlib
import json
from pathlib import Path
import random
import re
from statistics import median
import sys
import unicodedata

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "analysis"))
from leitor_trace import ler_trace  # noqa: E402

PASTA = REPO.parent / "espelho"
TRACES = [REPO / "analysis/2026-09-trace-law-flow/data", REPO / "analysis/2026-09-trace-law-flow-second/data"]
DOMINIOS_DO_ESPELHO = ["civel", "analytics", "civelingestao", "teste_dimensoes", "cobranca"]   # informados em 29/12/2026
PERGUNTA = re.compile(r"\*\*User request:\*\*\s*`(.*?)`\s*\n\s*-\s*\*\*Allowed domains:\*\*", re.S)
DOMINIOS = re.compile(r"\*\*Allowed domains:\*\*\s*`(.*?)`", re.S)
FERRAMENTA = re.compile(r"^\s*def (\w+)\(", re.M)
IDENT = r'(?:"[^"]+"|`[^`]+`|[A-Za-z_]\w*)'
TABELA = re.compile(rf"\b(?:from|join)\s+({IDENT}(?:\s*\.\s*{IDENT})+)", re.I)
# O Athena escreve "or requester is not authorized" também quando a coluna não existe: isso não é falta de acesso.
FALHA_CONSULTA = re.compile(r"Query falhou|Error calling tool 'run_query'")
NEGADO = re.compile(r"Access ?Denied|Insufficient (?:Lake Formation )?permission|not authorized to perform|"
                    r"acesso negado", re.I)
VAZIO = re.compile(r"Empty DataFrame|RAW_RESULT: \[\]|(?m:^\s*\[\]\s*$)")
NAO_ACHOU = re.compile(r"base n\S{1,3}o encontrada|TABLE_NOT_FOUND|SCHEMA_NOT_FOUND", re.I)
AREAS = ("trabalhista", "civel", "cobranca", "criminal", "tributari", "seguros", "oficio", "consultivo")
CONSULTA = {"select_databases", "get_schema", "run_query"}   # as que decidem; enviar gráfico ou Excel só informa
REPETICOES, MINIMO = 5, 4   # quem diverge na primeira execução repete até 5 e passa com 4 iguais (29/12/2026)
CONFIGURACAO = (("modelo", "modelos"), ("texto da tarefa", "modelo_tarefa"), ("prompt de sistema", "prompt_sistema"),
                ("ferramentas disponíveis", "declaradas"))
EXTENSOES = (".csv", ".csv.xz", ".csv.gz", ".parquet")
ERRO_PANDAS = re.compile(r"variable `(?:pd|pandas)` is not defined")
ERRO_JSON = re.compile(r"variable `json` is not defined")


def texto(c):
    if isinstance(c, list):
        return " ".join(str(p.get("text", "")) for p in c if isinstance(p, dict))
    return str(c or "")


def codigo_hash(t):
    return hashlib.sha256(t.encode("utf-8")).hexdigest()[:10]


def normalizar(p):
    """A pergunta sem a menção ao agente, sem caixa e sem espaço a mais: a chave que junta produção e espelho."""
    return re.sub(r"\s+", " ", re.sub(r"@[\w-]+", " ", p)).strip().lower()


def quase_igual(p):
    """A mesma pergunta mudando só número, data, acento ou pontuação cai na mesma chave. Não pega troca de palavra."""
    s = unicodedata.normalize("NFKD", normalizar(p))
    s = re.sub(r"\d+", "#", "".join(c for c in s if not unicodedata.combining(c)))
    return re.sub(r"(?:# ?)+", "# ", re.sub(r"[^a-z#]+", " ", s)).strip()


def ler_tarefa(tarefa):
    """(pergunta, domínios liberados, modelo da tarefa). O modelo é o texto sem a pergunta e sem os domínios."""
    p, d = PERGUNTA.search(tarefa), DOMINIOS.search(tarefa)
    pergunta = p.group(1).strip() if p else None
    bloco = d.group(1) if d else ""
    dominios = []
    for linha in bloco.splitlines():
        nome = linha.strip().strip("|").split("|")[0].strip()
        if nome and nome != "nomeDominioIngestao" and not re.fullmatch(r"[:\-\s]+", nome):
            dominios.append(nome)
    modelo = tarefa
    if bloco:
        modelo = modelo.replace(bloco, "<dominios>")
    if pergunta:
        modelo = modelo.replace(p.group(1), "<pergunta>", 1)
    return pergunta, dominios, modelo


def ler_codigo(code, ferramentas):
    """(ferramentas chamadas, na ordem; tabelas citadas no SQL). O SQL é procurado só dentro dos textos do código."""
    try:
        arvore = ast.parse(code)
    except (SyntaxError, ValueError):
        chamadas = [m for m in re.findall(r"\b(\w+)\s*\(", code) if m in ferramentas]
        textos = [re.sub(r"(?m)^\s*from\s+\S+\s+import\b.*$", "", code)]
    else:
        nos = [n for n in ast.walk(arvore) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
               and n.func.id in ferramentas]
        chamadas = [n.func.id for n in sorted(nos, key=lambda n: (n.lineno, n.col_offset))]
        textos = [n.value for n in ast.walk(arvore) if isinstance(n, ast.Constant) and isinstance(n.value, str)]
    tabelas = {re.sub(r'[\s"`]', "", t).lower() for s in textos if re.search(r"\bselect\b", s, re.I)
               for t in TABELA.findall(s)}
    return chamadas, tabelas


def pedidas_ao_schema(code):
    """As bases pedidas ao get_schema, quando o nome está escrito na chamada."""
    try:
        nos = ast.walk(ast.parse(code))
    except (SyntaxError, ValueError):
        return set()
    return {v.value.strip().lower() for n in nos
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "get_schema"
            for v in [*n.args, *(k.value for k in n.keywords)] if isinstance(v, ast.Constant) and isinstance(v.value, str)}


def perfil(tarefa, acoes):
    """O comportamento de uma chamada do agente, por regra."""
    pergunta, dominios, modelo_tarefa = ler_tarefa(tarefa)
    msgs = (acoes[0].get("model_input_messages") or []) if acoes else []
    sistema = texto(msgs[0].get("content")) if msgs and isinstance(msgs[0], dict) else ""
    declaradas = sorted(set(FERRAMENTA.findall(sistema)))
    ferramentas = set(declaradas) | {"select_databases", "get_schema", "run_query", "final_answer"}
    chamadas, tabelas, modelos, erros, nao_achou, achou = [], set(), set(), [], set(), set()
    falhas = negadas = vazias = tokens = 0
    for s in acoes:
        c, t = ler_codigo(str(s.get("code_action") or ""), ferramentas)
        chamadas += c
        tabelas |= t
        msg = str((s.get("error") or {}).get("message") or "")
        if msg:
            erros.append(msg)
        saida = str(s.get("observations") or "") + "\n" + msg
        # um passo que pede várias bases e recebe a mensagem não diz qual faltou: a que responder em outro passo sai da lista
        citadas = t | pedidas_ao_schema(str(s.get("code_action") or ""))
        if NAO_ACHOU.search(saida):
            nao_achou |= citadas
        elif not msg and not FALHA_CONSULTA.search(saida):
            achou |= citadas
        falhas += bool(FALHA_CONSULTA.search(saida))
        negadas += bool(NEGADO.search(saida))
        vazias += "run_query" in c and bool(VAZIO.search(saida))
        raw = (s.get("model_output_message") or {}).get("raw")
        if isinstance(raw, dict) and raw.get("model"):
            modelos.add(raw["model"])
        tokens += int((s.get("token_usage") or {}).get("total_tokens") or 0)
    fluxo = ("consultou" if "run_query" in chamadas else
             "só procurou a base" if {"select_databases", "get_schema"} & set(chamadas) else "não consultou")
    return {"pergunta": pergunta, "chave": codigo_hash(normalizar(pergunta)) if normalizar(pergunta or "") else None,   # só a menção ao agente não é pergunta
            "dominios": dominios, "modelo_tarefa": codigo_hash(modelo_tarefa), "tarefa": tarefa, "prompt_sistema": codigo_hash(sistema), "sistema": sistema,
            "modelos": sorted(modelos), "fluxo": fluxo, "declaradas": declaradas, "ferramentas": chamadas, "tabelas": sorted(tabelas),
            "nao_encontradas": sorted(nao_achou - achou), "encontradas": sorted(achou),
            "passos": len(acoes), "tokens": tokens, "erros": len(erros),
            "erro_pandas": any(ERRO_PANDAS.search(e) for e in erros),
            "erro_json": any(ERRO_JSON.search(e) for e in erros),
            "consultas_com_falha": falhas, "acesso_negado": negadas, "consultas_vazias": vazias,
            "consultas": chamadas.count("run_query"),
            "respondeu": any(s.get("is_final_answer") for s in acoes) or "final_answer" in chamadas}


def chamadas_do_papel(df, papel):
    """(linhas do JSONL, papéis vistos, execuções com a memória ilegível). Cada TaskStep abre uma chamada."""
    linhas, papeis, ilegiveis = [], Counter(), 0
    for _, r in df[df["txt_etap_memo"].notna()].iterrows():
        try:
            memo = json.loads(r["txt_etap_memo"])
        except ValueError:
            ilegiveis += 1
            continue
        if not isinstance(memo, dict):
            ilegiveis += 1
            continue
        papeis.update(memo.keys())
        grupos = []
        passos = memo.get(papel)
        for s in passos if isinstance(passos, list) else []:
            if not isinstance(s, dict):
                continue
            if s.get("__class__") == "TaskStep":
                grupos.append((str(s.get("task") or ""), []))
            elif s.get("__class__") == "ActionStep":
                if not grupos:
                    grupos.append(("", []))
                grupos[-1][1].append(s)
        for n, (tarefa, acoes) in enumerate(grupos, start=1):
            linhas.append({"exec_id": r["cod_idef_exeo"], "chamada": n, "inicio": r.get("dat_hor_inio_exeo"),
                           "status": r.get("cod_idef_stat_exeo_aget"), **perfil(tarefa, acoes)})
    return linhas, papeis, ilegiveis


def ler_jsonl(caminho):
    with open(caminho, encoding="utf-8") as fh:
        return [json.loads(l) for l in fh if l.strip()]


def area(nome):
    """A área jurídica escrita no nome de uma tabela ou de um domínio (None se não houver)."""
    return next((a for a in AREAS if a in nome.lower()), None)


def situacao(tabelas, dominios, liberadas=frozenset()):
    """Pela área no nome da tabela: é uma pista, porque o trace não diz a que domínio cada tabela pertence.
    `liberadas` (`banco` ou `banco.tabela`) são as conferidas à mão e valem mais que o nome."""
    if not tabelas:
        return "indefinida"
    areas = {area(d) for d in dominios} - {None}
    sit = set()
    for t in tabelas:
        if t in liberadas or t.rsplit(".", 1)[0] in liberadas:
            sit.add("liberada")
        elif area(t) is None:
            sit.add("a conferir")
        else:
            sit.add("liberada" if area(t) in areas else "sem acesso")
    return next(x for x in ("sem acesso", "a conferir", "liberada") if x in sit)


def ler_liberadas(caminho):
    if not caminho:
        return frozenset()
    linhas = Path(caminho).read_text(encoding="utf-8-sig").splitlines()
    return {l.strip().lower() for l in linhas if l.strip() and not l.lstrip().startswith("#")}


def arquivos(caminhos):
    """Cada caminho é um arquivo de trace ou uma pasta com eles."""
    saida = []
    for c in caminhos:
        saida += sorted(f for f in c.iterdir() if f.name.lower().endswith(EXTENSOES)) if c.is_dir() else [c]
    return saida


def por_pergunta(linhas):
    g = defaultdict(list)
    for l in linhas:
        if l["chave"]:
            g[l["chave"]].append(l)
    return g


def diferenca(base, t):
    """Quantas linhas mudam de um texto para o outro, e em que seção. O título é sempre do texto-base."""
    base, t, secoes, dif = base.splitlines(), t.splitlines(), Counter(), [0, 0]
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, base, t, autojunk=False).get_opcodes():
        if op != "equal":
            dif[0] += i2 - i1
            dif[1] += j2 - j1
            titulo = next((x for x in reversed(base[:max(i1, 1)]) if x.startswith("#")), "começo do texto")
            secoes[titulo.strip("# ")] += 1
    return f"{dif[0]} linhas a menos, {dif[1]} a mais | onde: {dict(secoes)}"


def mesmo_nome(dele, dela):
    """`modelo-2025-04-14` e `modelo`: o mesmo nome, mas um dos lados não registrou a versão."""
    sem = lambda ms: {re.sub(r"-\d{4}-\d{2}-\d{2}$", "", m) for m in ms}
    return bool(dele and dela) and sem(dele) == sem(dela) and set(dela) == sem(dela)


def configuracao(producao, espelho):
    """[(item, produção, espelho, igual)]; igual é None quando o trace do espelho não basta para dizer. A referência é a execução mais recente da produção: a memória entraria nela."""
    # continuação de conversa não traz o texto-padrão da tarefa: só entra se não houver outra
    producao = [l for l in producao if l["chave"]] or producao
    espelho = [l for l in espelho if l["chave"]] or espelho
    ref = max(producao, key=lambda l: str(l["inicio"]))
    saida = []
    for nome, campo in CONFIGURACAO:
        dela = sorted({json.dumps(e[campo], ensure_ascii=False) for e in espelho})
        igual = dela == [json.dumps(ref[campo], ensure_ascii=False)]
        if not igual and campo == "modelos" and all(mesmo_nome(ref[campo], e[campo]) for e in espelho):
            igual = None
        saida.append((nome, json.dumps(ref[campo], ensure_ascii=False), dela, igual))
    return ref, saida


def sem_banco(tabelas):
    """Só o nome da tabela: o banco muda de um ambiente para o outro e não é escolha do agente."""
    return tuple(sorted({t.rsplit(".", 1)[-1] for t in tabelas}))


def bate(e, ps):
    """O espelho fez o que alguma execução da produção fez: o fluxo, as tabelas e as ferramentas de consulta."""
    def caminho(l):
        return l["fluxo"], sem_banco(l["tabelas"]), frozenset(l["ferramentas"]) & CONSULTA
    return caminho(e) in {caminho(p) for p in ps}


def julgar(iguais):
    """`iguais`: um booleano por execução do espelho, na ordem em que rodaram."""
    if not iguais:
        return "não rodou"
    if iguais[0]:
        return "passa"
    cinco = iguais[:REPETICOES]
    if cinco.count(False) > REPETICOES - MINIMO:
        return "ler o trace"
    return "passa" if len(cinco) == REPETICOES else f"repetir mais {REPETICOES - len(cinco)}"


def comparar(producao, espelho, dominios=None, liberadas=frozenset()):
    """Uma linha por pergunta da produção. Pergunta sem acesso liberado não é julgada."""
    P, E, saida = por_pergunta(producao), por_pergunta(espelho), []
    for chave, ps in P.items():
        es = sorted(E.get(chave, []), key=lambda l: str(l["inicio"]))
        fluxos, tabelas = {p["fluxo"] for p in ps}, {sem_banco(p["tabelas"]) for p in ps}
        usadas = {t for p in ps for t in p["tabelas"]}
        acesso = situacao(usadas, dominios, liberadas) if dominios else "não informado"
        iguais = [bate(e, ps) for e in es]
        saida.append({
            "pergunta": chave, "acesso": acesso, "iguais": iguais,
            "resultado": julgar(iguais) if acesso in ("liberada", "não informado") else f"não julgada ({acesso})",
            "tabelas_producao": sorted(usadas), "tabelas_espelho": sorted({t for e in es for t in e["tabelas"]}),
            "chamadas_producao": sorted({f for p in ps for f in p["ferramentas"]}),
            "chamadas_espelho": sorted({f for e in es for f in e["ferramentas"]}),
            "mesmas_chamadas": sum(set(e["ferramentas"]) in [set(p["ferramentas"]) for p in ps] for e in es),
            "vazias_espelho": sum(e["consultas_vazias"] > 0 for e in es),
            "consultas": (median(p["consultas"] for p in ps), median(e["consultas"] for e in es) if es else None),
            "n_producao": len(ps), "n_espelho": len(es),
            "fluxo_producao": sorted(fluxos), "fluxo_espelho": dict(Counter(e["fluxo"] for e in es)),
            "mesmo_fluxo": sum(e["fluxo"] in fluxos for e in es),
            "mesmas_tabelas": sum(sem_banco(e["tabelas"]) in tabelas for e in es),
            "acesso_negado_espelho": sum(e["acesso_negado"] > 0 for e in es),
            "passos": (median(p["passos"] for p in ps), median(e["passos"] for e in es) if es else None),
            "erros": (median(p["erros"] for p in ps), median(e["erros"] for e in es) if es else None),
            "erro_pandas": (sum(p["erro_pandas"] for p in ps), sum(e["erro_pandas"] for e in es)),
            "mesmos_dominios": {tuple(sorted(p["dominios"])) for p in ps} == {tuple(sorted(e["dominios"])) for e in es}
            if es else None})
    return saida, sorted(set(E) - set(P))


def bases(producao, espelho, dominios, liberadas=frozenset()):
    """[(tabela, acesso, situação no espelho, perguntas que dependem dela)], das tabelas que a produção usou."""
    P, E = por_pergunta(producao), por_pergunta(espelho)
    def nomes(linhas, campo):
        return {n for l in linhas for n in sem_banco(l.get(campo, []))}
    achou, nao_achou = nomes(espelho, "encontradas"), nomes(espelho, "nao_encontradas")
    usos = defaultdict(set)
    for chave, ps in P.items():
        for t in {t for p in ps for t in p["tabelas"]}:
            usos[t].add(chave)
    saida = []
    for t, chaves in usos.items():
        nome = sem_banco([t])[0]
        if nome in achou:
            sit = "existe"
        elif nome in nao_achou:
            sit = "não encontrada"
        elif any(c in E and nome not in nomes(E[c], "tabelas") for c in chaves):
            sit = "não usada"
        else:
            sit = "não testada"
        saida.append((t, situacao({t}, dominios, liberadas), sit, len(chaves)))
    return sorted(saida, key=lambda b: (-b[3], b[0]))


def mostrar_bases(linhas):
    print("\n3 · BASES: o que falta no espelho? (as tabelas que a produção usou)")
    grupos = (("PEDIR A CÓPIA: o espelho respondeu que não encontrou", lambda a, s: a != "sem acesso" and s == "não encontrada"),
              ("CONFERIR SE EXISTE: a pergunta rodou no espelho, mas sem usar esta tabela", lambda a, s: a != "sem acesso" and s == "não usada"),
              ("AINDA NÃO TESTADA no espelho", lambda a, s: a != "sem acesso" and s == "não testada"),
              ("EXISTE no espelho", lambda a, s: a != "sem acesso" and s == "existe"),
              ("FORA DOS SEUS DOMÍNIOS: depende de acesso", lambda a, s: a == "sem acesso"))
    for titulo, cabe in grupos:
        g = [b for b in linhas if cabe(b[1], b[2])]
        if g:
            print(f"  {titulo}")
        for t, acesso, _, n in g:
            print(f"    {t} | {n} pergunta{'s' if n > 1 else ''}" + (" | domínio a conferir" if acesso == "a conferir" else ""))


def cmd_extrair(a, erro):
    if a.saida.resolve().is_relative_to(REPO):
        erro("--saida deve ficar fora do repositório: o arquivo tem a pergunta do usuário")
    todas, vistos = [], set()
    for trace in arquivos(a.trace):
        df = ler_trace(str(trace))
        if "txt_etap_memo" not in df.columns:
            print(f"{trace.name}: pulado, não é um trace completo (sem a coluna txt_etap_memo)")
            continue
        linhas, papeis, ilegiveis = chamadas_do_papel(df, a.papel)
        novas = [l for l in linhas if (l["exec_id"], l["chamada"]) not in vistos]
        vistos |= {(l["exec_id"], l["chamada"]) for l in novas}
        print(f"{trace.name}: {len({l['exec_id'] for l in novas})} execuções, {len(novas)} chamadas do {a.papel}"
              f" | repetidas de outro arquivo: {len(linhas) - len(novas)} | memória ilegível: {ilegiveis}")
        if not linhas:
            print("  nenhuma. Papéis com 'analytics' no nome:",
                  sorted(p for p in papeis if "analytics" in p.lower()) or "nenhum")
        todas += [{"arquivo": trace.name, **l} for l in novas]
    a.saida.parent.mkdir(parents=True, exist_ok=True)
    with open(a.saida, "w", encoding="utf-8") as fh:
        fh.writelines(json.dumps(l, ensure_ascii=False) + "\n" for l in todas)
    print(f"\nperguntas distintas: {len(por_pergunta(todas))} | chamadas sem pergunta reconhecida: "
          f"{sum(l['chave'] is None for l in todas)}")
    print("fluxo:", dict(Counter(l["fluxo"] for l in todas)))
    print("modelo:", dict(Counter(m for l in todas for m in l["modelos"])))
    print("versões do texto da tarefa:", dict(Counter(l["modelo_tarefa"] for l in todas)),
          "| do prompt de sistema:", dict(Counter(l["prompt_sistema"] for l in todas)))
    print("com o erro do pandas:", sum(l["erro_pandas"] for l in todas), "| do json:", sum(l["erro_json"] for l in todas),
          "| com acesso negado:", sum(l["acesso_negado"] > 0 for l in todas))
    print("ferramentas declaradas no prompt:", sorted({f for l in todas for f in l["declaradas"]}))
    print("tabelas consultadas (chamadas que usam cada uma):")
    for t, n in Counter(t for l in todas for t in l["tabelas"]).most_common():
        print(f"  {n:4d}  {t}")
    print(f"gravado em {a.saida} (tem a pergunta do usuário: não sai do ambiente)")


def cmd_comparar(a, erro):
    producao, espelho = ler_jsonl(a.producao), ler_jsonl(a.espelho)
    if not producao or not espelho:
        erro("produção ou espelho sem nenhuma execução")
    ref, itens = configuracao(producao, espelho)
    print(f"1 · CONFIGURAÇÃO: é o mesmo agente? (referência: a execução de produção mais recente, {ref['inicio']})")
    for nome, dele, dela, igual in itens:
        rotulo = {True: "igual", None: "MESMO NOME, versão não registrada no espelho", False: "DIFERENTE"}[igual]
        print(f"  {nome}: {rotulo}" + ("" if igual else f"\n    produção: {dele}\n    espelho:  {dela}"))
        if igual is False and nome in ("texto da tarefa", "prompt de sistema"):
            campo, ler = ("tarefa", lambda t: ler_tarefa(t)[2]) if nome == "texto da tarefa" else ("sistema", str)
            if not ref.get(campo):
                print("    onde muda: não dá para dizer; rode o `extrair` de novo com esta versão do script")
                continue
            for t in sorted({ler(e[campo]) for e in espelho if e["chave"]}):
                print(f"    {codigo_hash(t)}: {diferenca(ler(ref[campo]), t)}")
            codigo = "modelo_tarefa" if campo == "tarefa" else "prompt_sistema"
            iguais = sorted(str(p["inicio"]) for p in producao if p["chave"] and p[codigo] in {e[codigo] for e in espelho})
            print("    igual a outra versão da produção:", f"sim, a de {iguais[-1]}" if iguais else "não, a nenhuma")
    duvida = [i[0] for i in itens if i[3] is None]
    print("  resultado:", "DIFERENTE: corrigir, ou declarar na ficha, antes do resto" if any(i[3] is False for i in itens) else
          f"igual no que o trace mostra; falta confirmar: {', '.join(duvida)}" if duvida else "igual")
    print("\n2 · COMPORTAMENTO: ele age igual?")
    linhas, sobra = comparar(producao, espelho, a.dominios, ler_liberadas(a.tabelas_liberadas))
    linhas = [l for l in linhas if l["n_espelho"] or a.todas]
    sn = {True: "sim", False: "NÃO", None: "-"}
    for l in linhas:
        n = l["n_espelho"]
        print(f"\npergunta {l['pergunta']} · acesso: {l['acesso']} · produção {l['n_producao']}x, espelho {n}x")
        print(f"  fluxo: produção {l['fluxo_producao']} | espelho {l['fluxo_espelho']} | igual em {l['mesmo_fluxo']} de {n}")
        print(f"  tabelas iguais em {l['mesmas_tabelas']} de {n} | acesso negado no espelho em {l['acesso_negado_espelho']} de {n}"
              f" | consulta vazia no espelho em {l['vazias_espelho']} de {n}")
        if n and (l["mesmas_tabelas"] < n or l["tabelas_producao"] != l["tabelas_espelho"]):
            if l["mesmas_tabelas"] == n:
                print("    o nome completo não é o mesmo (o banco conta só como informação):")
            print(f"    produção: {l['tabelas_producao']}\n    espelho:  {l['tabelas_espelho']}")
        print(f"  mesmas ferramentas chamadas em {l['mesmas_chamadas']} de {n}")
        if n and l["mesmas_chamadas"] < n:
            print(f"    produção: {l['chamadas_producao']}\n    espelho:  {l['chamadas_espelho']}")
        print(f"  mediana de passos {l['passos'][0]} x {l['passos'][1]} | de consultas {l['consultas'][0]} x {l['consultas'][1]} | de erros {l['erros'][0]} x {l['erros'][1]}"
              f" | com o erro do pandas {l['erro_pandas'][0]} de {l['n_producao']} x {l['erro_pandas'][1]} de {n}")
        print(f"  mesmos domínios: {sn[l['mesmos_dominios']]} | comportamento: {l['resultado']}")
    print(f"\nresultado, por pergunta: {dict(Counter(l['resultado'] for l in linhas))}")
    print(f"perguntas da produção rodadas no espelho: {sum(l['n_espelho'] > 0 for l in linhas)}"
          f" | perguntas do espelho sem par na produção: {len(sobra)}")
    P, E = por_pergunta(producao), por_pergunta(espelho)
    for c in sobra:
        igual, perto = max((difflib.SequenceMatcher(None, normalizar(E[c][0]["pergunta"]), normalizar(ps[0]["pergunta"]),
                                                    autojunk=False).ratio(), k) for k, ps in P.items()) if P else (0, "-")
        print(f"  {c}: a mais parecida da produção é a {perto} ({igual:.0%} do texto igual)"
              f" | tabelas no espelho: {sorted({t for l in E[c] for t in l['tabelas']})}")
    for sit in sorted({l["acesso"] for l in linhas}):
        g = [l for l in linhas if l["acesso"] == sit and l["n_espelho"]]
        n = sum(l["n_espelho"] for l in g)
        print(f"  acesso {sit}: {len(g)} perguntas, {n} execuções do espelho | mesmo fluxo "
              f"{sum(l['mesmo_fluxo'] for l in g)} | mesmas tabelas {sum(l['mesmas_tabelas'] for l in g)}"
              f" | mesmas ferramentas {sum(l['mesmas_chamadas'] for l in g)}")
    mostrar_bases(bases(producao, espelho, a.dominios, ler_liberadas(a.tabelas_liberadas)))


def cmd_conferir(a, erro):
    linhas = ler_jsonl(a.producao)
    if any("tarefa" not in l for l in linhas):
        erro("o arquivo é de uma versão antiga do script: rode o `extrair` de novo")
    codigos = {e: f"E{i}" for i, e in enumerate(dict.fromkeys(l["exec_id"] for l in linhas), start=1)}
    print("execução · chamada · pergunta · texto da tarefa (tamanho) · fluxo · passos · modelo")
    for l in linhas:
        print(f"  {codigos[l['exec_id']]:4s} {l['chamada']}  {l['chave'] or 'não lida':10s}  {l['modelo_tarefa']} ({len(l['tarefa'])})"
              f"  {l['fluxo']}  {l['passos']}  {', '.join(l['modelos']) or 'sem modelo'}")
    nao = [l for l in linhas if not l["chave"]]
    print(f"\npergunta não lida: {len(nao)} | na 1ª chamada da execução: {sum(l['chamada'] == 1 for l in nao)}"
          f" | em continuação (2ª em diante): {sum(l['chamada'] > 1 for l in nao)}")
    print(f"  dessas, têm 'User request' no texto: {sum('User request' in l['tarefa'] for l in nao)}")
    lidas = [l for l in linhas if l["chave"]]
    if not lidas:
        return
    textos = {l["modelo_tarefa"]: ler_tarefa(l["tarefa"])[2] for l in lidas}
    vezes = Counter(l["modelo_tarefa"] for l in lidas)
    comum = vezes.most_common(1)[0][0]
    print(f"\nversões do texto da tarefa, só nas perguntas lidas: {len(vezes)} (a mais comum: {comum}, {vezes[comum]}x)")
    for h, t in textos.items():
        if h == comum:
            continue
        print(f"  {h} ({vezes[h]}x): {diferenca(textos[comum], t)}")


def cmd_acesso(a, erro):
    if a.saida and a.saida.resolve().is_relative_to(REPO):
        erro("--saida deve ficar fora do repositório: o arquivo tem a pergunta do usuário")
    liberadas, grupos = ler_liberadas(a.tabelas_liberadas), por_pergunta(ler_jsonl(a.producao))
    sit = {c: situacao({t for l in ls for t in l["tabelas"]}, a.dominios, liberadas) for c, ls in grupos.items()}
    print(f"perguntas distintas: {len(sit)} |", dict(Counter(sit.values())))
    usos = Counter(t for ls in grupos.values() for t in {t for l in ls for t in l["tabelas"]})
    for t, n in usos.most_common():
        print(f"  {n:4d}  {situacao({t}, a.dominios, liberadas):11s} {t}")
    if a.saida:
        a.saida.parent.mkdir(parents=True, exist_ok=True)
        with open(a.saida, "w", encoding="utf-8") as fh:
            for c, ls in grupos.items():
                if sit[c] in ("liberada", "a conferir"):
                    fh.write(json.dumps({"acesso": sit[c], "chave": c, "pergunta": ls[0]["pergunta"]}, ensure_ascii=False) + "\n")
        print(f"liberadas e a conferir gravadas em {a.saida} (tem a pergunta do usuário: não sai do ambiente)")


def sortear(grupos, n_validacao, minimo, semente):
    """(validação, experimento, quase iguais tiradas). Se faltar pergunta, quem encolhe é a validação."""
    familias = defaultdict(list)
    for c in sorted(grupos):
        familias[quase_igual(grupos[c][0]["pergunta"])].append(c)
    sorteio = random.Random(semente)
    ordem = [sorteio.choice(familias[f]) for f in sorted(familias)]
    sorteio.shuffle(ordem)
    n = min(n_validacao, max(0, len(ordem) - minimo))
    return ordem[:n], ordem[n:], len(grupos) - len(ordem)


def cmd_sortear(a, erro):
    if a.pasta.resolve().is_relative_to(REPO):
        erro("--pasta deve ficar fora do repositório: as listas têm a pergunta do usuário")
    destinos = [a.pasta / "validacao.jsonl", a.pasta / "experimento.jsonl"]
    if any(d.exists() for d in destinos):
        erro(f"já há listas sorteadas em {a.pasta}: não se sorteia de novo por cima")
    liberadas, grupos = ler_liberadas(a.tabelas_liberadas), por_pergunta(ler_jsonl(a.producao))
    livres = {c: ls for c, ls in grupos.items()
              if situacao({t for l in ls for t in l["tabelas"]}, a.dominios, liberadas) == "liberada"}
    *listas, tiradas = sortear(livres, a.validacao, a.minimo_experimento, a.semente)
    print(f"perguntas distintas: {len(grupos)} | liberadas: {len(livres)} | quase iguais tiradas: {tiradas} | semente {a.semente}")
    a.pasta.mkdir(parents=True, exist_ok=True)
    for destino, chaves in zip(destinos, listas):
        conteudo = "".join(json.dumps({"ordem": i, "chave": c, "pergunta": livres[c][0]["pergunta"]}, ensure_ascii=False) + "\n"
                           for i, c in enumerate(chaves, start=1)).encode("utf-8")
        destino.write_bytes(conteudo)
        print(f"  {destino.name}: {len(chaves)} perguntas | sha256 {hashlib.sha256(conteudo).hexdigest()}")
    if len(listas[0]) < a.validacao:
        print(f"ATENÇÃO: não há {a.validacao + a.minimo_experimento} perguntas; a validação ficou com {len(listas[0])}"
              f" para o experimento manter as suas (mínimo {a.minimo_experimento})")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="comando", required=True)
    e = sub.add_parser("extrair", help="perguntas e perfil do comportamento, de um ou mais traces completos")
    e.add_argument("--trace", type=Path, nargs="+", default=TRACES, help="arquivos ou pastas")
    e.add_argument("--papel", default="JoogleAnalytics", help="o nome do agente dentro do trace")
    e.add_argument("--saida", type=Path, default=PASTA / "producao.jsonl", help="o JSONL, FORA do repositório")
    k = sub.add_parser("conferir", help="cada chamada extraída, sem texto do usuário")
    k.add_argument("--producao", type=Path, default=PASTA / "producao.jsonl")
    c = sub.add_parser("comparar", help="produção x espelho, pergunta a pergunta")
    c.add_argument("--producao", type=Path, default=PASTA / "producao.jsonl")
    c.add_argument("--espelho", required=True, type=Path)
    f = sub.add_parser("acesso", help="separa as perguntas pelo acesso às tabelas")
    f.add_argument("--producao", type=Path, default=PASTA / "producao.jsonl")
    c.add_argument("--todas", action="store_true", help="lista também as perguntas que o espelho não rodou")
    s = sub.add_parser("sortear", help="as listas da validação e do experimento, sem pergunta em comum")
    s.add_argument("--producao", type=Path, default=PASTA / "producao.jsonl")
    s.add_argument("--pasta", required=True, type=Path, help="onde gravar as duas listas, FORA do repositório")
    s.add_argument("--validacao", type=int, default=20)
    s.add_argument("--minimo-experimento", type=int, default=66)
    s.add_argument("--semente", type=int, default=20261229)
    for x in (c, f, s):
        x.add_argument("--dominios", nargs="+", default=DOMINIOS_DO_ESPELHO, help="os domínios liberados do usuário do espelho")
        x.add_argument("--tabelas-liberadas", type=Path, help="as conferidas à mão: `banco` ou `banco.tabela` por linha")
    f.add_argument("--saida", type=Path, default=PASTA / "para_testar.jsonl", help="as liberadas e as a conferir, FORA do repositório")
    a = p.parse_args(argv)
    for fluxo in (sys.stdout, sys.stderr):
        if hasattr(fluxo, "reconfigure"):
            fluxo.reconfigure(encoding="utf-8", errors="replace")
    {"extrair": cmd_extrair, "comparar": cmd_comparar, "acesso": cmd_acesso, "sortear": cmd_sortear, "conferir": cmd_conferir}[a.comando](a, p.error)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
