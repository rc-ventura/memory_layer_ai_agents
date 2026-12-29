"""Base 3: os quatro itens que fecham a hipótese do grupo "promete texto JSON" de `U_tipo_retorno`.

Hipótese (aprovada em 08/12/2026): o agente trata o retorno como dicionário porque escreve o acesso antes de ver o que
voltou. Os limites abaixo foram fixados **antes** de olhar os números:

1. as seis ferramentas devolvem JSON válido: as falhas de `json.loads` sobre valor delas são no máximo 5% do tamanho do
   grupo (se as falhas sem origem identificada puderem estourar o limite, o item fica sem resposta);
2. o agente acessa no mesmo bloco da chamada: em 90% ou mais, a ferramenta que devolveu o valor é chamada no passo;
3. o grupo é do ContestacaoCivel: 95% ou mais;
4. consertada uma, ele tropeça na seguinte: nos erros de texto-como-dicionário do passo seguinte, a maioria é de outra
   das seis.

Lê a janela da base 3 (passo anterior, do erro e seguinte); a leitura é do código, sem executar. Não grava nada.
Imprime só contagens e nomes de função e de papel. Uso, da raiz:
    uv run python analysis/2026-10-trace-law-flow-third/pipeline/validacao/validar_hipotese_tipo_retorno.py
"""
import argparse
import ast
from collections import Counter
import json
from pathlib import Path
import sys
import warnings

import pandas as pd

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import contar_evidencia_memoria_harness as ev  # noqa: E402
import contar_origem_texto_como_dict as co  # noqa: E402

P = AQUI.parent
ANALYSIS = P.parents[1]
SEM_ORIGEM = "sem origem identificada"


def ambiente(anteriores, codigo, msg):
    """(linha que falhou, o que cada nome vale até ela, nomes que não são ferramenta); None se a mensagem não a traz."""
    achou = co.LINHA.search(msg)
    if not achou:
        return None
    fora = co.nao_ferramentas([*anteriores, codigo])
    env = {}
    for c in anteriores:
        co.atribuir(c, env, fora)
    trecho = achou.group(1).strip()
    primeira = trecho.splitlines()[0].strip() if trecho else ""
    numero = next((i for i, l in enumerate(codigo.splitlines(), 1) if primeira and primeira in l), None)
    co.atribuir(codigo, env, fora, numero + len(trecho.splitlines()) - 1 if numero else None)
    return trecho, env, fora


def origens_do_acesso(anteriores, codigo, msg):
    """De onde veio o que a linha tratou como dicionário (vazio se não for esse erro)."""
    f = co.forma(msg)
    a = ambiente(anteriores, codigo, msg) if f else None
    return {o[0] for o in co.candidatos(a[0], f, a[1], a[2]) or ()} if a else set()


def origens_do_loads(anteriores, codigo, msg):
    """De onde veio o texto que o `json.loads` da linha não conseguiu ler."""
    a = ambiente(anteriores, codigo, msg)
    arvore = co.le(a[0]) if a else None
    if arvore is None:
        return set()
    argumentos = [n.args[0] for n in ast.walk(arvore) if isinstance(n, ast.Call) and n.args and (
        getattr(n.func, "attr", None) in ("loads", "literal_eval") or getattr(n.func, "id", None) == "loads")]
    return {co.origem(x, a[1], a[2])[0] for x in argumentos}


def medir(t, grupo):
    """t: um erro da unidade por linha (role, err_msg, code, anterior, seguinte_code, seguinte_err)."""
    grupo = set(grupo)
    tamanho, no_passo = 0, 0
    papeis, loads, seguinte = Counter(), Counter(), Counter()
    for e in t.itertuples():
        msg, codigo, anterior = ev.texto(e.err_msg), ev.texto(e.code), ev.texto(e.anterior)
        if "JSONDecodeError" in msg:
            o = origens_do_loads([anterior], codigo, msg)
            if o & grupo:
                loads.update(sorted(o & grupo)[:1])
            elif not o or all(x.startswith("(") for x in o):
                loads[SEM_ORIGEM] += 1
            else:
                loads["fora do grupo"] += 1
            continue
        o = origens_do_acesso([anterior], codigo, msg)
        if not o or not o <= grupo:
            continue
        tamanho += 1
        papeis[str(e.role)] += 1
        no_passo += origens_do_acesso([], codigo, msg) == o
        depois = ev.texto(e.seguinte_err)
        if co.forma(depois):
            n = origens_do_acesso([anterior, codigo], ev.texto(e.seguinte_code), depois)
            if n and n <= grupo:
                seguinte["a mesma ferramenta" if n & o else "outra das seis"] += 1
            else:
                seguinte["fora do grupo ou sem origem"] += 1
    return {"tamanho": tamanho, "no_passo": no_passo, "papeis": papeis, "loads": loads, "seguinte": seguinte}


def vereditos(m, grupo):
    """[(item, veredito, os números)] pelos limites fixados."""
    n = m["tamanho"]
    if not n:
        return []
    do_grupo = sum(q for k, q in m["loads"].items() if k in set(grupo))
    sem = m["loads"][SEM_ORIGEM]
    limite = 0.05 * n
    um = "falha" if do_grupo > limite else ("sem resposta" if do_grupo + sem > limite else "confirma")
    contestacao = sum(q for k, q in m["papeis"].items() if "ontestacaoCivel" in k)
    seguintes, outra = sum(m["seguinte"].values()), m["seguinte"]["outra das seis"]
    return [
        ("1 · JSON válido", um, f"{do_grupo} falhas de json.loads em valor das seis (limite {limite:.0f}); {sem} sem origem"),
        ("2 · acessa no mesmo passo", "confirma" if m["no_passo"] >= 0.90 * n else "falha",
         f"{m['no_passo']} de {n} ({m['no_passo'] / n:.0%}; limite 90%)"),
        ("3 · ContestacaoCivel", "confirma" if contestacao >= 0.95 * n else "falha",
         f"{contestacao} de {n} ({contestacao / n:.0%}; limite 95%)"),
        ("4 · tropeça na seguinte", "sem resposta" if not seguintes else ("confirma" if outra > seguintes / 2 else "falha"),
         f"{outra} de {seguintes} erros do passo seguinte são de outra das seis (limite: maioria)")]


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
    passos = carga.steps[["step_ref", "err_msg", "code", "role"]].astype({"step_ref": str})
    t = casos[["step_ref"]].merge(passos, on="step_ref", how="left")
    ctx = contexto_local(carga)
    t["anterior"] = [ctx.get((r, -1), {}).get("code") for r in t.step_ref]
    depois = [ctx.get((r, 1), {}) for r in t.step_ref]
    t["seguinte_code"] = [x.get("code") for x in depois]
    t["seguinte_err"] = [x.get("err_msg") for x in depois]

    m = medir(t, grupo)
    print("erros da unidade:", len(t), "| do grupo:", m["tamanho"])
    for item, veredito, numeros in vereditos(m, grupo):
        print(f"\n{item}: {veredito.upper()}\n   {numeros}")
    print("\nfalhas de json.loads na unidade, por origem:")
    for k, q in m["loads"].most_common(12):
        print(f"{q:6}  {k}")
    print("\nerro de texto-como-dicionário no passo seguinte:", dict(m["seguinte"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
