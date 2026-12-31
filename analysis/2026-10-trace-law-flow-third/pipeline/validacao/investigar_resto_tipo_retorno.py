"""Base 3: os erros de `U_tipo_retorno` ainda sem destino (2.215 em 31/12/2026): quem errou, o agente ou a ferramenta?

Para cada erro, o script lê o que o agente tentou fazer, de qual ferramenta veio o valor e o que o contrato dela promete.
A base 3 não tem o prompt: o contrato é lido nos prompts das bases 1 e 2, e supõe-se que vale também na 3.

A. **Quem errou?**
   - a ferramenta: prometeu dicionário, lista ou número e entregou texto; prometeu JSON e entregou outra coisa; ou
     devolveu uma frase de erro (quando o motivo não é o argumento do agente);
   - o agente: o contrato já dizia que era texto (ou que já era dicionário), ou o valor foi escrito por ele;
   - sem como saber: não achei a origem, achei mais de uma, nenhum prompt diz o tipo, ou o valor é um campo do retorno.
   Limites fixados antes de rodar na base 3, por grupo: 70% ou mais do agente → O AGENTE; 70% ou mais da ferramenta → A
   FERRAMENTA; nenhum dos dois, MISTO. Se os casos sem como saber puderem mudar a resposta, ou com menos de 30 casos, SEM
   RESPOSTA.
B. **Converter resolve?** O passo seguinte, por leitura. Sem veredito.
C. **O texto aprovado da candidata do argumento errado cobre as recusas?** (as 346 recusas na validação) Limites: 70% ou
   mais são troca de tipo ("esperava X, veio Y") → O TEXTO COBRE; menos de 40% → NÃO COBRE; entre os dois, EM PARTE.

O script não diz se o prompt induziu o erro: isso pede ler os trechos do prompt, depois. As perguntas vieram dos 37 casos
da base 1, lidos à mão; lá o resultado é descrição, não teste.

Limites da medida: a origem é lida do código (passo anterior e passo do erro), sem executar; numa conta com vários nomes, a
ferramenta citada pode não ser a do texto; "campo do retorno" não tem tipo no contrato.

Não grava nada. Imprime só contagens e nomes (de ferramenta, papel e tipo). Uso, da raiz:
    uv run python analysis/2026-10-trace-law-flow-third/pipeline/validacao/investigar_resto_tipo_retorno.py
"""
import argparse
import ast
from collections import defaultdict
import json
from pathlib import Path
import re
import subprocess
import sys
import warnings

import pandas as pd

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import analisar_cascata_tipo_retorno as ac  # noqa: E402
import classificar_valor_tratado_como_dict as cv  # noqa: E402
import contar_evidencia_memoria_harness as ev  # noqa: E402
import contar_origem_texto_como_dict as co  # noqa: E402
import separar_casos_para_leitura as sl  # noqa: E402
import validar_hipotese_tipo_retorno as vh  # noqa: E402

P = AQUI.parent
ANALYSIS = P.parents[1]
MINIMO = 30
BASES = {"base 1": "2026-09-trace-law-flow", "base 2": "2026-09-trace-law-flow-second"}

# o que o contrato promete
C_JSON, C_TEXTO, C_DICT, C_LISTA, C_NUMERO = "texto JSON", "texto", "dicionário", "lista", "número"
C_MUDA, C_NAO_DIZ, C_FORA = "muda com a versão", "não diz", "fora dos prompts"
ESTRUTURA = (C_DICT, C_LISTA, C_NUMERO)
# os grupos
G_CONTA, G_LISTA, G_LOADS, G_DICT, G_OUTRA = ("texto numa conta", "valor que parece lista", "json.loads que falha",
                                              "texto aberto como dicionário", "outra forma")
GRUPOS = (G_CONTA, G_LISTA, G_LOADS, G_DICT, G_OUTRA)
# o que houve
L_ERRO, L_LETRA, L_JSON, L_REPR = ("usou a frase de erro da ferramenta", "percorreu o texto letra por letra",
                                   "não converteu o JSON", "dicionário do Python em texto")
L_COMUM, L_LISTA, L_CONTA = "abriu um texto comum", "era lista mesmo, não texto", "fez conta com texto"
L_NAO_JSON, L_JA_ERA, L_OUTRA = "json.loads em algo que não abre", "json.loads no que já era objeto", "outra"
LEITURAS = (L_ERRO, L_LETRA, L_JSON, L_REPR, L_COMUM, L_LISTA, L_CONTA, L_NAO_JSON, L_JA_ERA, L_OUTRA)
AGENTE, FERRAMENTA, INCERTO = "agente", "ferramenta", "sem como saber"
QUEM = (AGENTE, FERRAMENTA, INCERTO)
DIRETO, CAMPO = "retorno inteiro", "campo do retorno"
SEM_ORIGEM, VARIAS, DO_AGENTE = "(não achei a origem)", "(mais de uma origem)", "(escrito ou montado pelo agente)"
OUTRA_FUNCAO = "(outra função)"

CHAVE = re.compile(r"Could not index [\s\S]* with '([^'\n]*)': TypeError")
ATRIBUTO = re.compile(r"has no attribute '?(\w+)")
PARA_NUMERO = re.compile(r"could not convert string to float: ['\"]?([\s\S]*)")
CONVERTE = re.compile(r"json\.loads|literal_eval|\bloads\(|\bfloat\(|\bint\(|\bDecimal\(|\.replace\(|read_json")
DEF = re.compile(r"def (\w+)\(((?:(?!\bdef ).)*?)\)\s*->\s*([^\n:]+):\s*\"\"\"(.*?)\"\"\"", re.S)


def promete(assinatura, doc):
    """O tipo que o contrato promete, pela descrição; a assinatura só vale quando a descrição não diz."""
    d = " ".join(doc.split())
    if re.search(r"json string|string json|string de json", d, re.I):
        return C_JSON
    m = re.search(r"\bReturns?:\s*(\w+)(.*?)(?:\bArgs:|$)", d)
    tipo = m.group(1).lower() if m else ""
    if tipo in ("str", "string"):
        return C_JSON if re.search(r"\bjson\b", m.group(2), re.I) else C_TEXTO
    for tipos, nome in ((("dict", "dicionario", "dicionário"), C_DICT), (("list", "lista", "tuple"), C_LISTA),
                        (("float", "int", "number"), C_NUMERO)):
        if tipo in tipos:
            return nome
    if re.search(r"\breturns (?:a list|documents)\b|\bretorna(?:r|ndo)? (?:uma |a )?(?:lista|documentos)\b", d, re.I):
        return C_LISTA
    if re.search(r"\breturns a dict|\bretorna(?:r|ndo)? (?:um |o )?dicion", d, re.I):
        return C_DICT
    if re.search(r"\breturns (?:the text|a summary)\b|\bretorna(?:r|ndo)? o texto\b", d, re.I):
        return C_TEXTO
    return {"str": C_TEXTO, "string": C_TEXTO, "dict": C_DICT, "list": C_LISTA, "float": C_NUMERO,
            "int": C_NUMERO}.get(assinatura.strip().lower(), C_NAO_DIZ)


def contratos_dos_prompts(prompts):
    achados = defaultdict(set)
    for prompt in set(prompts):
        for nome, _, assinatura, doc in DEF.findall(prompt or ""):
            achados[nome].add(promete(assinatura, doc))
    return achados


def juntar(por_base):
    """{ferramenta: o que promete}. O que uma versão não diz, outra pode dizer; se elas discordam, 'muda com a versão'."""
    todos = defaultdict(set)
    for contratos in por_base.values():
        for nome, tipos in contratos.items():
            todos[nome] |= set(tipos)
    saida = {}
    for nome, tipos in todos.items():
        ditos = tipos - {C_NAO_DIZ}
        saida[nome] = C_NAO_DIZ if not ditos else next(iter(ditos)) if len(ditos) == 1 else C_MUDA
    return saida


def ler_contratos():
    """Um processo por base, porque o `base_pipeline` de cada uma tem o mesmo nome. Base ausente só reduz os contratos."""
    por_base = {}
    for base in BASES:
        r = subprocess.run([sys.executable, str(Path(__file__).resolve()), "--contratos-da", base], capture_output=True,
                           text=True, encoding="utf-8", errors="replace")
        linha = next((l for l in r.stdout.splitlines() if l.startswith("CONTRATOS ")), None)
        if r.returncode == 0 and linha:
            por_base[base] = json.loads(linha.removeprefix("CONTRATOS "))
        else:
            erro = (r.stderr.strip().splitlines() or ["?"])[-1].split(":")[0]
            print(f"aviso: não li os contratos da {base} ({erro})")
    return por_base


def imprimir_contratos(base):
    sys.path[:0] = [str(ANALYSIS / BASES[base] / "pipeline"), str(ANALYSIS)]
    import base_pipeline as bp
    import evidencia_harness_falha_como_texto as eh
    achados = contratos_dos_prompts(s[3] for s in eh.ler(bp))
    print("CONTRATOS " + json.dumps({n: sorted(t) for n, t in achados.items()}, ensure_ascii=True))


def grupo_do_erro(msg, texto_numa_conta):
    if "JSONDecodeError" in msg or "JSON object must be str" in msg:
        return G_LOADS
    if texto_numa_conta.search(msg) or "multiply sequence" in msg or PARA_NUMERO.search(msg):
        return G_CONTA
    v = cv.valor(msg)
    if co.forma(msg):
        return G_DICT
    if v is not None:
        return G_LISTA if v[:1] == "[" else G_DICT
    return G_OUTRA


def leitura(grupo, msg):
    if grupo == G_LOADS:
        return L_JA_ERA if "JSON object must be str" in msg else L_NAO_JSON
    if grupo == G_CONTA:
        m = PARA_NUMERO.search(msg)
        return L_ERRO if m and cv.classe(m.group(1).strip()) in cv.FRASE_DE_ERRO else L_CONTA
    v = cv.valor(msg)
    if not v:
        return L_OUTRA
    classe = cv.classe(v)
    if classe in (cv.LETRA, cv.LETRA_JSON):
        return L_LETRA
    if classe in cv.FRASE_DE_ERRO:
        return L_ERRO
    if grupo == G_LISTA and not re.match(r"\[\s*(?:\{\s*)?\"", v):   # o Python imprime a lista com aspas simples; o JSON, duplas
        return L_LISTA
    return {cv.JSON_OK: L_JSON, cv.PARTIDO: L_JSON, cv.REPR: L_REPR}.get(classe, L_COMUM)


def expressoes(arvore, grupo, msg):
    """O que a linha que falhou usou errado."""
    nos = list(ast.walk(arvore))
    if grupo == G_LOADS:
        return [n.args[0] for n in nos if isinstance(n, ast.Call) and n.args and (
            getattr(n.func, "attr", None) in ("loads", "literal_eval") or getattr(n.func, "id", None) == "loads")]
    if grupo == G_CONTA:
        partes = [x for n in nos if isinstance(n, ast.BinOp) for x in (n.left, n.right)]
        partes += [x for n in nos if isinstance(n, ast.AugAssign) for x in (n.target, n.value)]
        partes += [n.value for n in nos if isinstance(n, ast.FormattedValue) and n.format_spec]
        partes += [n.args[0] for n in nos if isinstance(n, ast.Call) and n.args
                   and getattr(n.func, "id", None) in ("float", "int", "round", "Decimal", "sum")]
        return [x for x in partes if not isinstance(x, (ast.BinOp, ast.Constant, ast.JoinedStr))]
    chave = CHAVE.search(msg)
    if chave:
        alvos = [n.value for n in nos if isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Constant)
                 and n.slice.value == chave.group(1)]
        return alvos or [n.value for n in nos if isinstance(n, ast.Subscript)]
    atributo = ATRIBUTO.search(msg)
    return [n.value for n in nos if isinstance(n, ast.Attribute) and atributo and n.attr == atributo.group(1)]


def origem(anterior, codigo, msg, grupo, le, ferramentas):
    """(ferramenta ou de onde veio, retorno inteiro ou campo)."""
    (anterior, codigo), linha = ac.seguir_auxiliares([anterior, codigo], msg, ferramentas)
    a = vh.ambiente([anterior], codigo, linha)
    arvore = co.le(a[0]) if a else None
    if arvore is None:
        return SEM_ORIGEM, "—"
    achadas = {co.origem(x, a[1], a[2]) for x in expressoes(arvore, grupo, msg)}
    if grupo == G_CONTA and any(not de.startswith("(") for de, _ in achadas):
        achadas = {o for o in achadas if not o[0].startswith("(")}   # numa conta, a ferramenta interessa mais que o resto
    de = {o[0] for o in achadas}
    if len(de) != 1:
        return (VARIAS if de else SEM_ORIGEM), "—"
    de = de.pop()
    if de in ("(texto escrito pelo agente)", "(montado pelo agente)"):
        return DO_AGENTE, "—"
    if de == "(outra função)":
        return OUTRA_FUNCAO, "—"
    if de.startswith("("):
        return SEM_ORIGEM, "—"
    niveis = max(sum(p in ("campo ou item", "convertido") for p in caminho) for _, caminho in achadas)
    return de, DIRETO if niveis <= (1 if le == L_LETRA else 0) else CAMPO   # a letra é um item do próprio texto


def quem(le, de, como, contrato, motivo):
    if le == L_ERRO:
        return AGENTE if motivo in ("argumento_do_agente", "json_invalido") else FERRAMENTA
    if de == DO_AGENTE:
        return AGENTE
    if de.startswith("(") or como != DIRETO or contrato in (C_MUDA, C_NAO_DIZ, C_FORA) or le == L_OUTRA:
        return INCERTO
    if le == L_NAO_JSON:   # prometeu texto comum e o agente quis converter
        return AGENTE if contrato == C_TEXTO else FERRAMENTA
    if le in (L_JA_ERA, L_LISTA):
        return AGENTE if contrato in ESTRUTURA else FERRAMENTA
    return FERRAMENTA if contrato in ESTRUTURA else AGENTE


def motivo_da_frase(msg, motivo_da_falha):
    m = PARA_NUMERO.search(msg)
    falha = cv.ERRO_DA_FERRAMENTA.search(m.group(1) if m else cv.valor(msg) or "")
    return motivo_da_falha(falha.group(2)) if falha else "argumento_do_agente"   # sem o nome: recusa na validação


def medir(t, contratos, bp):
    """t: um erro sem destino por linha (exec_id, role, err_msg, code, anterior, seguinte_code, seguinte_err)."""
    linhas = []
    for e in t.itertuples():
        msg, codigo, anterior = ev.texto(e.err_msg), ev.texto(e.code), ev.texto(e.anterior)
        g = grupo_do_erro(msg, bp.TEXTO_NUMA_CONTA)
        le = leitura(g, msg)
        de, como = origem(anterior, codigo, msg, g, le, set(contratos))
        contrato = "—" if de.startswith("(") else contratos.get(de, C_FORA)
        motivo = motivo_da_frase(msg, bp.motivo_da_falha) if le == L_ERRO else None
        seg_codigo, seg_erro = ev.texto(e.seguinte_code), ev.texto(e.seguinte_err)
        linhas.append({"exec_id": e.exec_id, "role": str(e.role), "grupo": g, "leitura": le, "origem": de, "como": como,
                       "contrato": contrato, "quem": quem(le, de, como, contrato, motivo),
                       "tem_seguinte": bool(seg_codigo or seg_erro), "converte": bool(CONVERTE.search(seg_codigo)),
                       "seguinte_erra": bool(seg_erro)})
    return pd.DataFrame(linhas, columns=["exec_id", "role", "grupo", "leitura", "origem", "como", "contrato", "quem",
                                         "tem_seguinte", "converte", "seguinte_erra"])


def veredito(E):
    n = len(E)
    if n < MINIMO:
        return "SEM RESPOSTA", f"só {n} casos (mínimo {MINIMO})"
    q = E["quem"].value_counts()
    ag, fe, sem = (int(q.get(x, 0)) for x in QUEM)
    numeros = f"agente {ag} ({ag / n:.0%}) | ferramenta {fe} ({fe / n:.0%}) | sem como saber {sem} ({sem / n:.0%})"
    if ag / n >= 0.70:
        return "O AGENTE", numeros
    if fe / n >= 0.70:
        return "A FERRAMENTA", numeros
    return ("MISTO" if (ag + sem) / n < 0.70 and (fe + sem) / n < 0.70 else "SEM RESPOSTA"), numeros


def motivo_da_recusa(v):
    m = cv.motivo_do_recusado(v)
    if m != "outro":
        return m
    if re.match(r"\d+ validation errors? for ", v):
        return "outra: vários campos na mesma mensagem"
    return ("outra: valor fora da lista aceita" if "is not one of" in v else "outra: campo a mais"
            if "Additional properties" in v else "outra")


def passou_none(codigos):
    for arvore in filter(None, map(co.le, codigos)):
        for n in ast.walk(arvore):
            if isinstance(n, ast.Call) and any(isinstance(x, ast.Constant) and x.value is None
                                               for x in [*n.args, *(k.value for k in n.keywords)]):
                return True
    return False


def medir_recusas(t):
    linhas = []
    for e in t.itertuples():
        v = cv.valor(ev.texto(e.err_msg))
        if cv.classe(v) == cv.RECUSADO:
            linhas.append({"exec_id": e.exec_id, "role": str(e.role), "motivo": motivo_da_recusa(v),
                           "none_escrito": passou_none([ev.texto(e.anterior), ev.texto(e.code)])})
    return pd.DataFrame(linhas, columns=["exec_id", "role", "motivo", "none_escrito"])


def veredito_recusas(R):
    n = len(R)
    if n < MINIMO:
        return "SEM RESPOSTA", f"só {n} casos (mínimo {MINIMO})"
    troca = int(R["motivo"].str.startswith("esperava").sum())
    return ("O TEXTO COBRE" if troca / n >= 0.70 else "NÃO COBRE" if troca / n < 0.40 else "EM PARTE",
            f"{troca} de {n} são troca de tipo ({troca / n:.0%}; limites 70% e 40%)")


def tabela(E, chaves, n):
    g = E.groupby(chaves).agg(erros=("exec_id", "size"), exec=("exec_id", "nunique"), papeis=("role", "nunique"))
    g = g.sort_values("erros", ascending=False)
    return f"{g.head(n).reset_index().to_string(index=False)}\nlinhas mostradas: {min(n, len(g))} de {len(g)}"


def seguinte(E):
    linhas = []
    for nome in LEITURAS:
        x = E[(E["leitura"] == nome) & E["tem_seguinte"]]
        if len(x):
            c = x[x["converte"]]
            linhas.append({"leitura": nome, "com_seguinte": len(x), "sem_erro": int((~x["seguinte_erra"]).sum()),
                           "converte": len(c), "converte_sem_erro": int((~c["seguinte_erra"]).sum())})
    return pd.DataFrame(linhas).to_string(index=False) if linhas else "(nenhum passo seguinte)"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--rodada", type=Path, default=P / "resultados" / "observada_dbd40c0f4d3604b1")
    p.add_argument("--fonte", type=Path, help="o parquet da base 3 (padrão: o do pipeline)")
    p.add_argument("--contratos-da", choices=tuple(BASES), help=argparse.SUPPRESS)
    a = p.parse_args(argv)
    for fluxo in (sys.stdout, sys.stderr):
        if hasattr(fluxo, "reconfigure"):
            fluxo.reconfigure(encoding="utf-8", errors="replace")
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    if a.contratos_da:
        imprimir_contratos(a.contratos_da)
        return 0

    por_base = ler_contratos()
    contratos = juntar(por_base)
    sys.path[:0] = [str(P), str(ANALYSIS)]
    import base_pipeline as bp
    import mineracao_observada as mo
    from episodios_trace import contexto_local
    R = mo.caminho_io(a.rodada.resolve())
    man = json.loads((R / "manifesto.json").read_text(encoding="utf-8"))
    ext = man.get("extracao") or "v2"
    carga = bp.carregar_carga(a.fonte or Path(bp.EXTRACOES[ext]), ext)
    casos = mo.ler_artefato(R, "perfis/U_tipo_retorno/casos.csv", rodada_id=man["rodada_id"], fonte_id=man["fonte_id"])
    passos = carga.steps[["step_ref", "err_msg", "code", "role"]].astype({"step_ref": str})
    t = casos[["step_ref", "exec_id"]].merge(passos, on="step_ref", how="left")
    ctx = contexto_local(carga)
    t["anterior"] = [ctx.get((r, -1), {}).get("code") for r in t.step_ref]
    t["seguinte_code"] = [ctx.get((r, 1), {}).get("code") for r in t.step_ref]
    t["seguinte_err"] = [ctx.get((r, 1), {}).get("err_msg") for r in t.step_ref]
    destino = pd.Series([sl.monte(ev.texto(e.anterior), ev.texto(e.code), ev.texto(e.err_msg), bp.motivo_da_falha) or "—"
                         for e in t.itertuples()], index=t.index, dtype=object)

    pd.set_option("display.width", 250)
    E = medir(t[destino == "—"], contratos, bp)
    print("RESTO DE U_tipo_retorno · versão 1")
    print("erros da unidade:", len(t), "| sem destino:", len(E), "(31/12: 2.215) | contratos lidos:",
          ", ".join(f"{b} {len(c)}" for b, c in por_base.items()) or "nenhum")
    if len(E):
        print("\nA · quem errou, por grupo (limite 70%)")
        for g in GRUPOS:
            if (E["grupo"] == g).any():
                v, numeros = veredito(E[E["grupo"] == g])
                print(f"{g} ({(E['grupo'] == g).sum()}): {v}\n   {numeros}")
        print("\nA1 · o que houve, por quem errou")
        print(pd.crosstab(E["leitura"], E["quem"], margins=True, margins_name="total")
              .reindex(index=[*LEITURAS, "total"], columns=[*QUEM, "total"], fill_value=0).to_string())
        print("\nA2 · a origem do valor\n" + tabela(E, ["grupo", "origem", "como", "contrato", "leitura"], 35))
        print("\nA3 · por papel\n" + tabela(E, ["grupo", "role"], 15))
        print("\nB · o passo seguinte\n" + seguinte(E))
    X = medir_recusas(t[destino == "monte_4"])
    v, numeros = veredito_recusas(X)
    print(f"\nC · argumento errado: o texto aprovado cobre? {v}\n   {numeros}")
    if len(X):
        print(tabela(X, ["motivo"], 20))
        nulo = X[X["motivo"].str.endswith("veio None")]
        print("veio None:", len(nulo), "| com `None` escrito numa chamada:", int(nulo["none_escrito"].sum()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
