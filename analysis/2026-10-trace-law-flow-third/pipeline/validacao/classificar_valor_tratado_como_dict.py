"""Base 3: o que veio no lugar do dicionário? Um JSON em texto ou uma frase de erro da ferramenta?

Em `U_tipo_retorno`, o agente trata um texto como dicionário (ou lista). A mensagem do interpretador traz o **próprio
valor**, então dá para separar duas causas:

- o retorno é um JSON em texto: faltou converter (é tipo de retorno);
- o retorno é uma frase de erro ("Error calling tool…", "Input validation error…"): a ferramenta falhou e o agente
  seguiu como se tivesse dado certo. Converter com `json.loads` não resolve.

Pista (base 1, 30/12/2026): nas três ferramentas do RespostaBacen, os 7 erros de texto indexado por chave eram frase de
erro; quando dão certo, elas devolvem dicionário.

Fatias: as seis ferramentas que prometem texto JSON; as três do RespostaBacen; as outras ferramentas (entre elas, as que
prometem dicionário); sem origem única; o valor que parece lista; outro valor sem o atributo pedido.

Limites fixados antes de rodar na base 3, por fatia: 70% ou mais de frases de erro → A FERRAMENTA FALHOU; menos de 40% →
É TIPO DE RETORNO; entre os dois, MISTO. O que não dá para classificar (sem valor na mensagem, um texto que parece erro
mas não tem as duas formas conhecidas, ou uma letra só, de quem percorreu o texto como lista) entra dos dois jeitos: se mudar a faixa, ou com menos de 30 casos, SEM
RESPOSTA.

Limites da medida: o `json.loads` que falha não traz o valor na mensagem, então o problema 2 (584) não entra; a origem é
lida do código, sem executar. Não grava nada. Imprime só contagens e nomes (de ferramenta, papel e motivo); o texto da
mensagem não sai do ambiente. Uso, da raiz:
    uv run python analysis/2026-10-trace-law-flow-third/pipeline/validacao/classificar_valor_tratado_como_dict.py
"""
import argparse
import ast
import json
from pathlib import Path
import re
import sys
import warnings

import pandas as pd

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import contar_evidencia_memoria_harness as ev  # noqa: E402
import contar_origem_texto_como_dict as co  # noqa: E402
import validar_hipotese_tipo_retorno as vh  # noqa: E402

P = AQUI.parent
ANALYSIS = P.parents[1]
MINIMO = 30
BACEN = ("draft_resposta", "get_reclamacao_text", "resposta_orgao_regulador")

FALHOU, RECUSADO = "a ferramenta falhou", "argumento recusado na validação"
JSON_OK, REPR, PARTIDO = "JSON em texto, converte", "dicionário do Python em texto", "parece JSON, não se lê"
LETRA_JSON, LETRA = "uma letra só, abre um JSON", "uma letra só, de outro texto"
PARECE_ERRO, OUTRO, SEM_VALOR = "outro texto que parece erro", "outro texto", "sem o valor na mensagem"
CLASSES = (FALHOU, RECUSADO, JSON_OK, REPR, PARTIDO, LETRA_JSON, LETRA, PARECE_ERRO, OUTRO, SEM_VALOR)
FRASE_DE_ERRO, INCERTO = (FALHOU, RECUSADO), (LETRA, PARECE_ERRO, SEM_VALOR)

F_SEIS, F_BACEN = "as seis que prometem texto JSON", "as três do RespostaBacen"
F_OUTRAS, F_SEM = "outras ferramentas", "sem origem única"
F_LISTA, F_ATRIBUTO = "valor que parece lista", "outro valor sem o atributo"
FATIAS = (F_SEIS, F_BACEN, F_OUTRAS, F_SEM, F_LISTA, F_ATRIBUTO)

INDEXADO = re.compile(r"Could not index ([\s\S]*) with [\s\S]*?: TypeError: string indices")
ATRIBUTO = re.compile(r"\bObject ([\s\S]*) has no attribute \w+")
ERRO_DA_FERRAMENTA = re.compile(r"Error calling tool '(\w+)'\s*:?\s*([^\n]*)")
CARA_DE_ERRO = re.compile(r"\W*(?:erros?|errors?|falha|failed|failure|exception|traceback|n[ãa]o (?:foi|foram|h[áa])|nenhum|"
                          r"unable|invalid|unauthorized|timeout|\w+(?:Error|Exception)\b)", re.I)


def valor(msg):
    """O valor que o agente tentou abrir, como a mensagem o imprime; None se ela não o traz."""
    m = msg.split("due to:", 1)[-1]   # antes disso vem o código do agente, que pode ter as mesmas palavras
    achou = INDEXADO.search(m) or ATRIBUTO.search(m)
    return achou.group(1).strip() if achou else None


def classe(v):
    if not v:
        return SEM_VALOR
    if len(v) == 1:   # o agente percorreu o texto como se fosse uma lista: cada item é uma letra
        return LETRA_JSON if v in "[{" else LETRA
    if v.startswith("Error calling tool"):
        return FALHOU
    if re.match(r"Input validation error|\d+ validation errors? for ", v):
        return RECUSADO
    corpo = re.sub(r"^```\w*\s*|\s*```$", "", v)
    if corpo[:1] in ("{", "["):
        for le, nome in ((json.loads, JSON_OK), (ast.literal_eval, REPR)):
            try:
                le(corpo)
                return nome
            except (ValueError, SyntaxError, MemoryError, RecursionError):
                pass
        return PARTIDO
    return PARECE_ERRO if CARA_DE_ERRO.match(v) else OUTRO


def fatia(msg, origens, v):
    if co.forma(msg):
        if origens and origens <= set(ev.GRUPO):
            return F_SEIS
        if origens and origens <= set(BACEN):
            return F_BACEN
        return F_OUTRAS if len(origens) == 1 and not next(iter(origens)).startswith("(") else F_SEM
    return F_LISTA if v[:1] == "[" else F_ATRIBUTO


def motivo_do_recusado(v):
    """O que a validação recusou, sem o valor: o tipo esperado ou o campo que falta."""
    achou = re.search(r"is not of type '(\w+)'", v)
    if achou:
        recebido = re.sub(r"^Input validation error:\s*", "", v)[:1]
        veio = {"[": "lista", "{": "dicionário", "'": "texto", '"': "texto", "N": "None"}.get(recebido, "outro")
        return f"esperava {achou.group(1)}, veio {veio}"
    return "falta campo obrigatório" if "is a required property" in v else "outro"


def medir(t, motivo_da_falha):
    """t: um erro da unidade por linha (exec_id, role, err_msg, code, anterior, seguinte_err, tem_seguinte)."""
    linhas = []
    for e in t.itertuples():
        msg, codigo, anterior = ev.texto(e.err_msg), ev.texto(e.code), ev.texto(e.anterior)
        v = valor(msg)
        if not co.forma(msg) and v is None:
            continue   # json.loads, texto numa conta e `'tipo' object has no attribute`: outra forma, sem o valor
        origens = vh.origens_do_acesso([anterior], codigo, msg)
        c = classe(v)
        falha = ERRO_DA_FERRAMENTA.match(v or "")
        linhas.append({
            "exec_id": e.exec_id, "role": str(e.role), "fatia": fatia(msg, origens, v or ""), "classe": c,
            "origem": next(iter(origens)) if len(origens) == 1 else ("mais de uma" if origens else "(não identificada)"),
            "nomeada": falha.group(1) if falha else None,
            "motivo": motivo_da_falha(falha.group(2)) if falha else motivo_do_recusado(v) if c == RECUSADO else None,
            "tem_seguinte": bool(e.tem_seguinte), "seguinte_erra": bool(ev.texto(e.seguinte_err))})
    return pd.DataFrame(linhas, columns=["exec_id", "role", "fatia", "classe", "origem", "nomeada", "motivo",
                                         "tem_seguinte", "seguinte_erra"])


def faixa(parte):
    return "A FERRAMENTA FALHOU" if parte >= 0.70 else ("É TIPO DE RETORNO" if parte < 0.40 else "MISTO")


def veredito(E):
    n = len(E)
    if n < MINIMO:
        return "SEM RESPOSTA", f"só {n} casos (mínimo {MINIMO})"
    erro, incerto = int(E["classe"].isin(FRASE_DE_ERRO).sum()), int(E["classe"].isin(INCERTO).sum())
    piso, teto = erro / n, (erro + incerto) / n
    numeros = f"{erro} de {n} são frase de erro ({piso:.0%}); com os {incerto} incertos, até {teto:.0%}"
    return (faixa(piso) if faixa(piso) == faixa(teto) else "SEM RESPOSTA"), numeros


def cruzar(E, linha, coluna):
    return pd.crosstab(E[linha], E[coluna], margins=True, margins_name="total").to_string()


def por_ferramenta(F, n=20):
    E = F[F["fatia"].isin((F_SEIS, F_BACEN, F_OUTRAS))]
    if not len(E):
        return "(nenhuma)"
    t = E.groupby("origem").agg(erros=("exec_id", "size"), execucoes=("exec_id", "nunique"),
                                frase_de_erro=("classe", lambda c: int(c.isin(FRASE_DE_ERRO).sum())),
                                json_converte=("classe", lambda c: int((c == JSON_OK).sum())))
    t = t.sort_values("erros", ascending=False)
    return f"{t.head(n).to_string()}\nlinhas mostradas: {min(n, len(t))} de {len(t)}"


def seguinte(F):
    E = F[F["tem_seguinte"]]
    t = E.groupby("classe").agg(com_seguinte=("exec_id", "size"), sem_erro=("seguinte_erra", lambda s: int((~s).sum())))
    t["parte_sem_erro"] = (t["sem_erro"] / t["com_seguinte"]).map("{:.0%}".format)
    return t.to_string()


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--rodada", type=Path, default=P / "resultados" / "observada_dbd40c0f4d3604b1")
    p.add_argument("--fonte", type=Path, help="o parquet da base 3 (padrão: o do pipeline)")
    a = p.parse_args(argv)
    for fluxo in (sys.stdout, sys.stderr):
        if hasattr(fluxo, "reconfigure"):
            fluxo.reconfigure(encoding="utf-8", errors="replace")
    warnings.filterwarnings("ignore", category=SyntaxWarning)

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
    depois = [ctx.get((r, 1), {}) for r in t.step_ref]
    t["anterior"] = [ctx.get((r, -1), {}).get("code") for r in t.step_ref]
    t["seguinte_err"] = [x.get("err_msg") for x in depois]
    t["tem_seguinte"] = [bool(ev.texto(x.get("code")) or ev.texto(x.get("err_msg"))) for x in depois]

    F = medir(t, bp.motivo_da_falha)
    print("VALOR TRATADO COMO DICIONÁRIO · versão 1")
    print("erros da unidade:", len(t), "| com o valor tratado como dicionário ou lista:", len(F), "| execuções:",
          F.exec_id.nunique())
    if not len(F):
        return 0
    for f in FATIAS:
        leitura, numeros = veredito(F[F["fatia"] == f])
        print(f"\n{f}: {leitura}\n   {numeros}")
    print("\nA · o que veio, por fatia")
    print(pd.crosstab(F["classe"], F["fatia"]).reindex(index=CLASSES, columns=FATIAS, fill_value=0)
          .rename(columns=dict(zip(FATIAS, ("seis", "bacen", "outras", "sem_origem", "lista", "atributo")))).to_string())
    print("\nB · por ferramenta de origem\n" + por_ferramenta(F))
    E = F[F["classe"].isin(FRASE_DE_ERRO)]
    if len(E):
        print("\nC · frases de erro: o motivo, por fatia\n" + cruzar(E, "motivo", "fatia"))
        print("\nD · frases de erro: a ferramenta que a mensagem nomeia\n" + E["nomeada"].fillna("(não nomeia)").value_counts().head(20).to_string())
        print("\nE · frases de erro, por papel\n" + E["role"].value_counts().head(15).to_string())
    print("\nF · o passo seguinte passa sem erro?\n" + seguinte(F))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
