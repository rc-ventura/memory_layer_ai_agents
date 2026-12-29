"""O agente espelho se comporta como o JoogleAnalytics de produção? E quais perguntas ele consegue rodar?

Três comandos (o porquê está em ../fase-1/validacao-espelho.md):

  extrair   lê um ou mais traces completos (coluna `txt_etap_memo`, CSV ou parquet) e grava um JSONL com uma linha por
            chamada do agente: a pergunta do usuário, os domínios liberados e o perfil do comportamento. Serve para a
            produção e para o espelho: o perfil dos dois sai da mesma regra.
  comparar  junta produção e espelho pela pergunta e mostra, lado a lado, o que cada um fez.
  acesso    separa as perguntas pelas tabelas que a produção usou: liberada, sem acesso, a conferir ou indefinida.

O JSONL tem a pergunta do usuário: só grava fora do repositório e não sai do ambiente da base. Na tela saem só
contagens, nomes de tabela, de ferramenta e de modelo, e o código da pergunta (hash). Nenhum modelo julga nada.
"""
import argparse
import ast
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
from statistics import median
import sys

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "analysis"))
from leitor_trace import ler_trace  # noqa: E402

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
AREAS = ("trabalhista", "civel", "cobranca", "criminal", "tributari", "seguros", "oficio", "consultivo")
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


def ler_tarefa(tarefa):
    """(pergunta, domínios liberados, hash do modelo da tarefa). O modelo é o texto sem a pergunta e sem os domínios."""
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
    return pergunta, dominios, codigo_hash(modelo)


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


def perfil(tarefa, acoes):
    """O comportamento de uma chamada do agente, por regra."""
    pergunta, dominios, modelo_tarefa = ler_tarefa(tarefa)
    msgs = (acoes[0].get("model_input_messages") or []) if acoes else []
    sistema = texto(msgs[0].get("content")) if msgs and isinstance(msgs[0], dict) else ""
    declaradas = sorted(set(FERRAMENTA.findall(sistema)))
    ferramentas = set(declaradas) | {"select_databases", "get_schema", "run_query", "final_answer"}
    chamadas, tabelas, modelos, erros = [], set(), set(), []
    falhas = negadas = vazias = tokens = 0
    for s in acoes:
        c, t = ler_codigo(str(s.get("code_action") or ""), ferramentas)
        chamadas += c
        tabelas |= t
        msg = str((s.get("error") or {}).get("message") or "")
        if msg:
            erros.append(msg)
        saida = str(s.get("observations") or "") + "\n" + msg
        falhas += bool(FALHA_CONSULTA.search(saida))
        negadas += bool(NEGADO.search(saida))
        vazias += "run_query" in c and bool(VAZIO.search(saida))
        raw = (s.get("model_output_message") or {}).get("raw")
        if isinstance(raw, dict) and raw.get("model"):
            modelos.add(raw["model"])
        tokens += int((s.get("token_usage") or {}).get("total_tokens") or 0)
    fluxo = ("consultou" if "run_query" in chamadas else
             "só procurou a base" if {"select_databases", "get_schema"} & set(chamadas) else "não consultou")
    return {"pergunta": pergunta, "chave": codigo_hash(normalizar(pergunta)) if pergunta else None,
            "dominios": dominios, "modelo_tarefa": modelo_tarefa, "prompt_sistema": codigo_hash(sistema),
            "modelos": sorted(modelos), "fluxo": fluxo, "declaradas": declaradas, "ferramentas": chamadas, "tabelas": sorted(tabelas),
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


def comparar(producao, espelho, dominios=None, liberadas=frozenset()):
    """Uma linha por pergunta da produção. Não dá veredito: mostra em quantas execuções do espelho cada item bate."""
    P, E, saida = por_pergunta(producao), por_pergunta(espelho), []
    for chave, ps in P.items():
        es = E.get(chave, [])
        fluxos, tabelas = {p["fluxo"] for p in ps}, {tuple(p["tabelas"]) for p in ps}
        usadas = {t for p in ps for t in p["tabelas"]}
        saida.append({
            "pergunta": chave, "acesso": situacao(usadas, dominios, liberadas) if dominios else "não informado",
            "tabelas_producao": sorted(usadas), "tabelas_espelho": sorted({t for e in es for t in e["tabelas"]}),
            "chamadas_producao": sorted({f for p in ps for f in p["ferramentas"]}),
            "chamadas_espelho": sorted({f for e in es for f in e["ferramentas"]}),
            "mesmas_chamadas": sum(set(e["ferramentas"]) in [set(p["ferramentas"]) for p in ps] for e in es),
            "so_producao": sorted({f for p in ps for f in p["declaradas"]} - {f for e in es for f in e["declaradas"]}) if es else None,
            "so_espelho": sorted({f for e in es for f in e["declaradas"]} - {f for p in ps for f in p["declaradas"]}) if es else None,
            "vazias_espelho": sum(e["consultas_vazias"] > 0 for e in es),
            "consultas": (median(p["consultas"] for p in ps), median(e["consultas"] for e in es) if es else None),
            "n_producao": len(ps), "n_espelho": len(es),
            "fluxo_producao": sorted(fluxos), "fluxo_espelho": dict(Counter(e["fluxo"] for e in es)),
            "mesmo_fluxo": sum(e["fluxo"] in fluxos for e in es),
            "mesmas_tabelas": sum(tuple(e["tabelas"]) in tabelas for e in es),
            "acesso_negado_espelho": sum(e["acesso_negado"] > 0 for e in es),
            "passos": (median(p["passos"] for p in ps), median(e["passos"] for e in es) if es else None),
            "erros": (median(p["erros"] for p in ps), median(e["erros"] for e in es) if es else None),
            "erro_pandas": (sum(p["erro_pandas"] for p in ps), sum(e["erro_pandas"] for e in es)),
            "mesmo_modelo": {m for p in ps for m in p["modelos"]} == {m for e in es for m in e["modelos"]} if es else None,
            "mesma_tarefa": {p["modelo_tarefa"] for p in ps} == {e["modelo_tarefa"] for e in es} if es else None,
            "mesmo_prompt": {p["prompt_sistema"] for p in ps} == {e["prompt_sistema"] for e in es} if es else None,
            "mesmos_dominios": {tuple(sorted(p["dominios"])) for p in ps} == {tuple(sorted(e["dominios"])) for e in es}
            if es else None})
    return saida, len(set(E) - set(P))


def cmd_extrair(a, erro):
    if a.saida.resolve().is_relative_to(REPO):
        erro("--saida deve ficar fora do repositório: o arquivo tem a pergunta do usuário")
    todas, vistos = [], set()
    for trace in arquivos(a.trace):
        linhas, papeis, ilegiveis = chamadas_do_papel(ler_trace(str(trace)), a.papel)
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
    linhas, sobra = comparar(ler_jsonl(a.producao), ler_jsonl(a.espelho), a.dominios, ler_liberadas(a.tabelas_liberadas))
    sn = {True: "sim", False: "NÃO", None: "-"}
    for l in linhas:
        n = l["n_espelho"]
        print(f"\npergunta {l['pergunta']} · acesso: {l['acesso']} · produção {l['n_producao']}x, espelho {n}x")
        print(f"  fluxo: produção {l['fluxo_producao']} | espelho {l['fluxo_espelho']} | igual em {l['mesmo_fluxo']} de {n}")
        print(f"  tabelas iguais em {l['mesmas_tabelas']} de {n} | acesso negado no espelho em {l['acesso_negado_espelho']} de {n}"
              f" | consulta vazia no espelho em {l['vazias_espelho']} de {n}")
        if n and l["mesmas_tabelas"] < n:
            print(f"    produção: {l['tabelas_producao']}\n    espelho:  {l['tabelas_espelho']}")
        print(f"  mesmas ferramentas chamadas em {l['mesmas_chamadas']} de {n}")
        if n and l["mesmas_chamadas"] < n:
            print(f"    produção: {l['chamadas_producao']}\n    espelho:  {l['chamadas_espelho']}")
        if l["so_producao"] or l["so_espelho"]:
            print(f"    disponíveis só na produção: {l['so_producao']} | só no espelho: {l['so_espelho']}")
        print(f"  mediana de passos {l['passos'][0]} x {l['passos'][1]} | de consultas {l['consultas'][0]} x {l['consultas'][1]} | de erros {l['erros'][0]} x {l['erros'][1]}"
              f" | com o erro do pandas {l['erro_pandas'][0]} de {l['n_producao']} x {l['erro_pandas'][1]} de {n}")
        print(f"  mesmo modelo: {sn[l['mesmo_modelo']]} | mesmo texto da tarefa: {sn[l['mesma_tarefa']]}"
              f" | mesmo prompt de sistema: {sn[l['mesmo_prompt']]} | mesmos domínios: {sn[l['mesmos_dominios']]}")
    print(f"\nperguntas da produção: {len(linhas)} | sem execução no espelho: {sum(not l['n_espelho'] for l in linhas)}"
          f" | perguntas do espelho sem par na produção: {sobra}")
    for sit in sorted({l["acesso"] for l in linhas}):
        g = [l for l in linhas if l["acesso"] == sit and l["n_espelho"]]
        n = sum(l["n_espelho"] for l in g)
        print(f"  acesso {sit}: {len(g)} perguntas, {n} execuções do espelho | mesmo fluxo "
              f"{sum(l['mesmo_fluxo'] for l in g)} | mesmas tabelas {sum(l['mesmas_tabelas'] for l in g)}"
              f" | mesmas ferramentas {sum(l['mesmas_chamadas'] for l in g)}")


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
                if sit[c] == "liberada":
                    fh.write(json.dumps({"chave": c, "pergunta": ls[0]["pergunta"]}, ensure_ascii=False) + "\n")
        print(f"liberadas gravadas em {a.saida} (tem a pergunta do usuário: não sai do ambiente)")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="comando", required=True)
    e = sub.add_parser("extrair", help="perguntas e perfil do comportamento, de um ou mais traces completos")
    e.add_argument("--trace", required=True, type=Path, nargs="+", help="arquivos ou pastas")
    e.add_argument("--papel", default="JoogleAnalytics", help="o nome do agente dentro do trace")
    e.add_argument("--saida", required=True, type=Path, help="o JSONL, FORA do repositório")
    c = sub.add_parser("comparar", help="produção x espelho, pergunta a pergunta")
    c.add_argument("--producao", required=True, type=Path)
    c.add_argument("--espelho", required=True, type=Path)
    f = sub.add_parser("acesso", help="separa as perguntas pelo acesso às tabelas")
    f.add_argument("--producao", required=True, type=Path)
    for x, obrigatorio in ((c, False), (f, True)):
        x.add_argument("--dominios", nargs="+", required=obrigatorio, help="os domínios liberados do usuário do espelho")
        x.add_argument("--tabelas-liberadas", type=Path, help="as conferidas à mão: `banco` ou `banco.tabela` por linha")
    f.add_argument("--saida", type=Path, help="as perguntas liberadas, FORA do repositório")
    a = p.parse_args(argv)
    for fluxo in (sys.stdout, sys.stderr):
        if hasattr(fluxo, "reconfigure"):
            fluxo.reconfigure(encoding="utf-8", errors="replace")
    {"extrair": cmd_extrair, "comparar": cmd_comparar, "acesso": cmd_acesso}[a.comando](a, p.error)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
