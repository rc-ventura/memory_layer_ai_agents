"""Base 3: as falhas de `json.loads` em valor vindo das ferramentas que prometem texto JSON — por quê?

O item 1 de `validar_hipotese_tipo_retorno.py` falhou, mas ele não separa duas causas. Aqui, para cada falha: o que foi
lido (o **retorno** da ferramenta ou um **campo** tirado dele, antes ou depois de um método de texto) e o motivo que o
`json.loads` deu. Como ler:
- retorno direto, falha no 1º caractere: a ferramenta às vezes não devolve JSON (vazio, frase, mensagem de erro);
- retorno direto, caractere de controle: a ferramenta devolve JSON mal formado;
- campo: o agente converteu um pedaço que já era texto comum; o retorno em si era JSON.

Não muda o veredito nem os limites. Não grava nada. Imprime só contagens, nomes de ferramenta e as chaves do contrato.
Uso, da raiz:
    uv run python analysis/2026-10-trace-law-flow-third/pipeline/validacao/detalhar_falhas_json_tipo_retorno.py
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
# as chaves que os contratos das seis declaram (lidas no prompt da base 1): só estas aparecem na tela
CHAVES = {"textos_filtered", "des_assn_caus", "nom_crtr_prso_juri", "fatos", "causa_de_pedir", "pedidos",
          "pediu_dano_moral", "analogas_utilizadas", "score_similaridade", "fatos_negados", "fatos_admitidos",
          "teses_adotadas", "pedidos_do_reu", "linha_defensiva_geral", "narrativa_fatos_banco", "modo_geracao",
          "secoes_geradas", "secoes_com_falha", "secao_omitida", "provas_para_anexar", "score_coerencia",
          "contradicoes_detectadas", "trechos_corrigidos"}
MOTIVO = re.compile(r"(Expecting value|Expecting property name|Extra data|Unterminated string|Expecting ',' delimiter|"
                    r"Invalid control character|Invalid \\escape)[^\n]*?\(char (\d+)")


def motivo(msg):
    m = MOTIVO.search(msg)
    if not m:
        return "outro"
    return m.group(1) + (" (no 1o caractere)" if m.group(2) == "0" else " (no meio)")


def chave_lida(argumento):
    """A chave do contrato que o `json.loads` leu direto (`json.loads(r['fatos'])`, `.get('fatos')`), se houver."""
    chave = None
    if isinstance(argumento, ast.Subscript) and isinstance(argumento.slice, ast.Constant):
        chave = argumento.slice.value
    elif isinstance(argumento, ast.Call) and getattr(argumento.func, "attr", None) == "get" and argumento.args \
            and isinstance(argumento.args[0], ast.Constant):
        chave = argumento.args[0].value
    if chave is None:
        return "—"
    return chave if chave in CHAVES else "(outra chave)"


def falhas(anteriores, codigo, msg, grupo):
    """[(ferramenta, como chegou, chave)] do que o `json.loads` da linha tentou ler e veio de uma ferramenta do grupo."""
    a = vh.ambiente(anteriores, codigo, msg)
    arvore = co.le(a[0]) if a else None
    if arvore is None:
        return []
    achados = []
    for n in ast.walk(arvore):
        if isinstance(n, ast.Call) and n.args and (getattr(n.func, "attr", None) in ("loads", "literal_eval")
                                                   or getattr(n.func, "id", None) == "loads"):
            de, caminho = co.origem(n.args[0], a[1], a[2])
            if de in grupo:
                achados.append((de, " > ".join(caminho) or "retorno direto", chave_lida(n.args[0])))
    return achados


def medir(t, grupo):
    """Uma linha por falha de `json.loads` em valor do grupo (a primeira leitura da linha que veio dele)."""
    linhas = []
    for e in t.itertuples():
        msg = ev.texto(e.err_msg)
        if "JSONDecodeError" not in msg:
            continue
        achados = falhas([ev.texto(e.anterior)], ev.texto(e.code), msg, set(grupo))
        if achados:
            de, como, chave = achados[0]
            linhas.append({"exec_id": e.exec_id, "ferramenta": de, "como_chegou": como, "chave": chave,
                           "motivo": motivo(msg)})
    return pd.DataFrame(linhas, columns=["exec_id", "ferramenta", "como_chegou", "chave", "motivo"])


def tabela(F, chaves, n=20):
    t = F.groupby(chaves).agg(falhas=("exec_id", "size"), execucoes=("exec_id", "nunique"))
    t = t.sort_values("falhas", ascending=False)
    return f"{t.head(n).to_string()}\nlinhas mostradas: {min(n, len(t))} de {len(t)}"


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
    passos = carga.steps[["step_ref", "err_msg", "code"]].astype({"step_ref": str})
    t = casos[["step_ref", "exec_id"]].merge(passos, on="step_ref", how="left")
    ctx = contexto_local(carga)
    t["anterior"] = [ctx.get((r, -1), {}).get("code") for r in t.step_ref]

    F = medir(t, grupo)
    print(len(F), "falhas de json.loads em valor das ferramentas do grupo |", F.exec_id.nunique(), "execuções")
    if len(F):
        print("\nA · o que foi lido e por que falhou")
        print(tabela(F, ["como_chegou", "motivo"], 12))
        print("\nB · por ferramenta e chave")
        print(tabela(F, ["ferramenta", "como_chegou", "chave"], 20))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
