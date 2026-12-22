"""Base 3: o que veio no lugar do JSON, quando o `json.loads` falha no retorno direto de uma ferramenta do grupo.

Sobre as 583 falhas em retorno direto (528 "Expecting value no 1º caractere", 54 "Extra data", 1 outra), olha o texto
que o agente imprimiu **no próprio passo do erro** (o log que o interpretador guarda até a falha) e o que ele fez no
passo seguinte. Só imprime contagens; nenhum texto sai.

Limite da medida (fixado antes de rodar): o primeiro texto impresso é o retorno da ferramenta só quando o agente
imprimiu o retorno antes de converter. Quem ficou sem texto não entra na leitura. Sem texto são dois casos que a
primeira versão misturava: "código sem print" (o agente não olhou) e "tem print, log vazio" (algo foi impresso e saiu
em branco: a assinatura de um retorno vazio). O print conta só até a linha que falhou.

Leitura, sobre as falhas "Expecting value (no 1o caractere)" em que o agente imprimiu algo (limites fixados antes):
- menos de 30% imprimiu: SEM RESPOSTA por esta medida;
- 70% ou mais começa com bloco markdown: a ferramenta devolve o JSON dentro de um bloco ```json (conserto: tirar o bloco);
- 70% ou mais começa com letra: a ferramenta devolve texto comum, frase ou mensagem (conserto: conferir antes de converter);
- 70% ou mais começa como JSON: o formato não explica (o impresso pode não ser o retorno);
- nenhum chega a 70%: MISTO, a memória trata mais de um caso.

Não grava nada. Uso, da raiz:
    uv run python analysis/2026-10-trace-law-flow-third/pipeline/validacao/classificar_retorno_nao_json.py
"""
import argparse
import json
from pathlib import Path
import re
import sys
import warnings

import pandas as pd

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import contar_evidencia_memoria_harness as ev  # noqa: E402
import detalhar_falhas_json_tipo_retorno as dj  # noqa: E402

P = AQUI.parent
ANALYSIS = P.parents[1]
SEM_PRINT, LOG_VAZIO = "código sem print", "tem print, log vazio"
MARKDOWN, JSON, LETRA, OUTRO = ("começa com bloco markdown", "começa como JSON", "começa com letra",
                                "começa com outro caractere")
SEM_TEXTO = (SEM_PRINT, LOG_VAZIO)
PRINT = re.compile(r"\bprint\s*\(")
ERRO = re.compile(r"\b(erro|error|falha|failed|exception|traceback|desculp|sorry|n[aã]o foi poss[ií]vel)\b", re.I)
DECODIFICADOR = re.compile(r"raw_decode|literal_eval|strict\s*=\s*False")


def impresso(observacoes):
    """O que o agente imprimiu no passo (o log depois de 'Execution logs:'), sem o resto da observação."""
    t = ev.texto(observacoes)
    i = t.find("Execution logs:")
    if i < 0:
        return ""
    t = t[i + len("Execution logs:"):]
    j = t.find("Last output from code snippet")
    return (t[:j] if j >= 0 else t).strip()


def antes_da_falha(codigo, msg):
    """O código até a linha que falhou (a linha em si fica de fora; o que vem depois dela não rodou)."""
    achou = dj.co.LINHA.search(msg)
    trecho = achou.group(1).strip() if achou else ""
    primeira_linha = trecho.splitlines()[0].strip() if trecho else ""
    linhas = codigo.splitlines()
    for i, linha in enumerate(linhas):
        if primeira_linha and primeira_linha in linha:
            return "\n".join(linhas[:i])
    return codigo


def primeira(texto, tem_print=False):
    if not texto:
        return LOG_VAZIO if tem_print else SEM_PRINT
    if texto.startswith("```"):
        return MARKDOWN
    if texto[0] in "{[":
        return JSON
    return LETRA if texto[0].isalpha() else OUTRO


def medir(t, grupo):
    """t: um erro da unidade por linha (exec_id, err_msg, code, anterior, observations, seguinte_code, seguinte_err).
    Uma linha por falha de `json.loads` no retorno direto de uma ferramenta do grupo."""
    linhas = []
    for e in t.itertuples():
        msg = ev.texto(e.err_msg)
        if "JSONDecodeError" not in msg:
            continue
        achados = [a for a in dj.falhas([ev.texto(e.anterior)], ev.texto(e.code), msg, set(grupo))
                   if a[1] == "retorno direto"]
        if not achados:
            continue
        ferramenta = achados[0][0]
        codigo = ev.texto(e.code)
        log, depois = impresso(e.observations), ev.texto(e.seguinte_code)
        tem_print = bool(PRINT.search(antes_da_falha(codigo, msg)))
        linhas.append({
            "exec_id": e.exec_id, "ferramenta": ferramenta, "motivo": dj.motivo(msg), "primeira": primeira(log, tem_print),
            "cerca em algum ponto": "```" in log, "chave entre aspas em algum ponto": '{"' in log,
            "palavra de erro": bool(ERRO.search(log)),
            "seguinte trata a cerca": "```" in depois, "seguinte usa outro decodificador": bool(DECODIFICADOR.search(depois)),
            "seguinte chama a ferramenta de novo": bool(re.search(rf"\b{ferramenta}\s*\(", depois)),
            "seguinte também erra": pd.notna(e.seguinte_err) and ev.texto(e.seguinte_err) != ""})
        linhas[-1]["seguinte chama de novo e não erra"] = (linhas[-1]["seguinte chama a ferramenta de novo"]
                                                           and not linhas[-1]["seguinte também erra"])
    return pd.DataFrame(linhas, columns=["exec_id", "ferramenta", "motivo", "primeira", "cerca em algum ponto",
                                         "chave entre aspas em algum ponto", "palavra de erro",
                                         "seguinte trata a cerca", "seguinte usa outro decodificador",
                                         "seguinte chama a ferramenta de novo", "seguinte também erra",
                                         "seguinte chama de novo e não erra"])


def leitura(F):
    """O veredito pelos limites fixados, sobre as falhas no 1º caractere."""
    d = F[F.motivo.str.startswith("Expecting value")]
    n = len(d)
    if not n:
        return "sem falhas no 1o caractere"
    imprimiu = d[~d.primeira.isin(SEM_TEXTO)]
    k = len(imprimiu)
    if k < 0.30 * n:
        return f"SEM RESPOSTA por esta medida: só {k} de {n} imprimiram antes (limite 30%)"
    for nome, rotulo in ((MARKDOWN, "BLOCO MARKDOWN: a ferramenta devolve o JSON dentro de um bloco ```json"),
                         (LETRA, "TEXTO COMUM: a ferramenta devolve frase ou mensagem, não JSON"),
                         (JSON, "PARECE JSON: o formato não explica a falha")):
        q = int((imprimiu.primeira == nome).sum())
        if q >= 0.70 * k:
            return f"{rotulo} ({q} de {k} que imprimiram; {k} de {n} imprimiram)"
    return f"MISTO: nenhum formato chega a 70% ({k} de {n} imprimiram)"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--rodada", type=Path, default=P / "resultados" / "observada_dbd40c0f4d3604b1")
    p.add_argument("--fonte", type=Path, help="o parquet da base 3 (padrão: o do pipeline)")
    p.add_argument("--ferramentas", help="outras ferramentas no lugar do grupo, separadas por vírgula")
    a = p.parse_args(argv)
    for fluxo in (sys.stdout, sys.stderr):
        if hasattr(fluxo, "reconfigure"):
            fluxo.reconfigure(encoding="utf-8", errors="replace")
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    grupo = tuple(a.ferramentas.split(",")) if a.ferramentas else ev.GRUPO

    sys.path[:0] = [str(P), str(ANALYSIS)]
    import base_pipeline as bp
    import mineracao_observada as mo
    from episodios_trace import contexto_local
    R = mo.caminho_io(a.rodada.resolve())
    man = json.loads((R / "manifesto.json").read_text(encoding="utf-8"))
    ext = man.get("extracao") or "v2"
    carga = bp.carregar_carga(a.fonte or Path(bp.EXTRACOES[ext]), ext)
    casos = mo.ler_artefato(R, "perfis/U_tipo_retorno/casos.csv", rodada_id=man["rodada_id"], fonte_id=man["fonte_id"])
    passos = carga.steps[["step_ref", "err_msg", "code", "observations"]].astype({"step_ref": str})
    t = casos[["step_ref", "exec_id"]].merge(passos, on="step_ref", how="left")
    ctx = contexto_local(carga)
    t["anterior"] = [ctx.get((r, -1), {}).get("code") for r in t.step_ref]
    depois = [ctx.get((r, 1), {}) for r in t.step_ref]
    t["seguinte_code"] = [x.get("code") for x in depois]
    t["seguinte_err"] = [x.get("err_msg") for x in depois]

    F = medir(t, grupo)
    print(len(F), "falhas de json.loads no retorno direto das ferramentas do grupo |", F.exec_id.nunique(), "execuções")
    if not len(F):
        return 0
    print("\nLEITURA:", leitura(F))
    print("\nA · como começa o que o agente imprimiu no passo do erro")
    print(pd.crosstab(F.motivo, F.primeira).T.to_string())
    flags = [c for c in F.columns if c not in ("exec_id", "ferramenta", "motivo", "primeira")]
    print("\nB · sinais (falhas com o sinal, por motivo)")
    b = F.groupby("motivo")[flags].sum().T
    b.loc["total de falhas"] = F.groupby("motivo").size()
    print(b.to_string())
    print("\nC · por ferramenta")
    print(pd.crosstab(F.ferramenta, F.primeira).to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
