"""Base 3: as três contas que faltavam para fechar a hipótese das falhas de `json.loads` nas seis ferramentas.

Sobre as 529 falhas no 1º caractere, no retorno direto (as mesmas de `analisar_recuperacao_json.py`). Os limites foram
fixados ANTES de rodar (08 e 09/12/2026):

1. Mesma chamada, nova conversão. Casos em que o passo seguinte repete a mesma chamada e converte de novo com
   `json.loads` (30 ou mais): se 50% ou mais passam sem erro no passo seguinte, sustenta FALHA PASSAGEIRA da ferramenta;
   se menos de 20%, sustenta que a falha DEPENDE DO CASO (a mesma chamada falha de novo); entre os dois, INCONCLUSIVO.
2. Como a execução termina. Compara a distribuição do código de status da execução entre quem desiste (entrega a
   resposta no passo seguinte) e quem tenta de novo (repete a chamada, muda os argumentos ou chama outra ferramenta).
   Com 30 casos ou mais em cada grupo, DIFERE se algum código muda 15 pontos ou mais de um grupo para o outro. O que
   cada código significa não está no trace: quem lê o resultado olha na tabela de domínio da base.
3. Concentração por dia (o dia em que a execução COMEÇOU, `dat_hor_inio_exeo`; `anomesdia` é o corte do lote, não serve).
   Os 5 dias com mais falhas: CONCENTRADO (parece incidente da plataforma) se juntam 20% ou mais
   das falhas E pelo menos o DOBRO da parcela que todos os erros do mesmo papel têm nesses mesmos dias; senão,
   ESPALHADO (parece falha contínua e intermitente).

Só imprime contagens. As datas dos dias ficam escondidas (aparecem só com `--mostrar-dias`, para ler no ambiente, sem
fotografar). Não grava nada. Uso, da raiz:
    uv run python analysis/2026-10-trace-law-flow-third/pipeline/validacao/fechar_hipotese_json_tipo_retorno.py
"""
import argparse
import json
from pathlib import Path
import sys
import warnings

import pandas as pd

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import analisar_recuperacao_json as ar  # noqa: E402
import contar_evidencia_memoria_harness as ev  # noqa: E402

P = AQUI.parent
ANALYSIS = P.parents[1]
CONVERTE = "código · converte de novo com json.loads"
TENTA_DE_NOVO = (ar.MESMA, ar.ARGUMENTOS, ar.OUTRA)


def item1(F):
    """(casos, quantos passam sem erro, veredito) para a mesma chamada com nova conversão."""
    d = F[(F["estratégia"] == ar.MESMA) & F[CONVERTE]]
    n = len(d)
    ok = int((~d["erra no seguinte"]).sum())
    if n < 30:
        return n, ok, f"SEM RESPOSTA: só {n} casos (mínimo 30)"
    r = ok / n
    if r >= 0.5:
        return n, ok, f"FALHA PASSAGEIRA da ferramenta: {ok} de {n} ({r:.0%}) passam sem erro (limite 50%)"
    if r < 0.2:
        return n, ok, f"DEPENDE DO CASO: só {ok} de {n} ({r:.0%}) passam sem erro (limite 20%)"
    return n, ok, f"INCONCLUSIVO: {ok} de {n} ({r:.0%}) passam sem erro (entre 20% e 50%)"


def item2(F):
    """(tabela de status por grupo, veredito): desiste × tenta de novo."""
    desiste = F[F["estratégia"] == ar.DESISTE]
    tenta = F[F["estratégia"].isin(TENTA_DE_NOVO)]
    codigos = sorted(set(F["status"].dropna().astype(str)))
    linhas = []
    for c in codigos:
        a = (desiste["status"].astype(str) == c).mean() if len(desiste) else float("nan")
        b = (tenta["status"].astype(str) == c).mean() if len(tenta) else float("nan")
        linhas.append((c, int((desiste["status"].astype(str) == c).sum()), f"{a:.0%}",
                       int((tenta["status"].astype(str) == c).sum()), f"{b:.0%}", abs(a - b)))
    t = pd.DataFrame(linhas, columns=["código de status", "desistem", "% desistem", "tentam de novo", "% tentam", "dif"])
    if len(desiste) < 30 or len(tenta) < 30:
        return t, f"SEM RESPOSTA: {len(desiste)} desistem e {len(tenta)} tentam de novo (mínimo 30 em cada)"
    maiores = t[t["dif"] >= 0.15]
    if maiores.empty:
        return t, f"NÃO DIFERE: nenhum código muda 15 pontos ({len(desiste)} desistem, {len(tenta)} tentam de novo)"
    return t, "DIFERE no código " + ", ".join(
        f"{r['código de status']} ({r['% desistem']} × {r['% tentam']})" for _, r in maiores.iterrows())


def concentracao(dias_falhas, dias_base, k=5):
    """(parcela das falhas, parcela da base nos mesmos dias, razão, dias com falha, os k dias)."""
    falhas = dias_falhas.dropna().astype(str).value_counts()
    base = dias_base.dropna().astype(str).value_counts()
    top = list(falhas.head(k).index)
    pf = falhas.head(k).sum() / falhas.sum() if falhas.sum() else float("nan")
    pb = base.reindex(top).fillna(0).sum() / base.sum() if base.sum() else float("nan")
    return pf, pb, (pf / pb if pb else float("inf")), len(falhas), top


def item3(dias_falhas, dias_base):
    pf, pb, razao, n_dias, top = concentracao(dias_falhas, dias_base)
    if dias_falhas.dropna().empty:
        return None, "SEM RESPOSTA: nenhuma falha com dia"
    if n_dias <= 1:
        return None, "SEM RESPOSTA: todas as falhas caem em um só dia; confira a coluna de data"
    sufixo = f"5 dias juntam {pf:.0%} das falhas e {pb:.0%} de todos os erros do papel (razão {razao:.1f}); {n_dias} dias com falha"
    if pf >= 0.20 and razao >= 2:
        return top, "CONCENTRADO (parece incidente da plataforma): " + sufixo
    return top, "ESPALHADO (parece falha contínua e intermitente): " + sufixo


def dia_da_execucao(df):
    """{identificador da execução: AAAAMMDD do início} a partir de cod_idef_exeo e dat_hor_inio_exeo."""
    d = df[["cod_idef_exeo", "dat_hor_inio_exeo"]].drop_duplicates("cod_idef_exeo")
    dia = pd.to_datetime(d["dat_hor_inio_exeo"], format="mixed", errors="coerce").dt.strftime("%Y%m%d")
    return dict(zip(d["cod_idef_exeo"].astype(str), dia))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--rodada", type=Path, default=P / "resultados" / "observada_dbd40c0f4d3604b1")
    p.add_argument("--fonte", type=Path, help="o parquet da base 3 (padrão: o do pipeline)")
    p.add_argument("--ferramentas", help="outras ferramentas no lugar do grupo, separadas por vírgula")
    p.add_argument("--mostrar-dias", action="store_true", help="mostra as datas dos 5 dias (não fotografar)")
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
    depois = [ctx.get((r, 1), {}) for r in t.step_ref]
    t["seguinte_code"] = [x.get("code") for x in depois]
    t["seguinte_thought"] = [x.get("thought") for x in depois]
    t["seguinte_err"] = [x.get("err_msg") for x in depois]

    F = ar.medir(t, grupo)
    if not len(F):
        print("0 falhas no 1o caractere, no retorno direto das ferramentas do grupo")
        return 0
    meta = carga.steps[["step_ref", "role", "status"]].astype({"step_ref": str})
    F = F.merge(meta, on="step_ref", how="left")
    fonte = a.fonte or Path(bp.EXTRACOES[ext])
    dias = dia_da_execucao(pd.read_parquet(fonte, columns=["cod_idef_exeo", "dat_hor_inio_exeo"]))
    print(len(F), "falhas no 1o caractere, no retorno direto |", F.exec_id.nunique(), "execuções")

    n, ok, veredito = item1(F)
    print(f"\n1 · mesma chamada com nova conversão: {veredito}")
    print(pd.crosstab([F["estratégia"] == ar.MESMA, F[CONVERTE]], F["erra no seguinte"],
                      rownames=["mesma chamada", "converte de novo"], colnames=["erra no seguinte"]).to_string())

    t2, veredito = item2(F)
    print(f"\n2 · como a execução termina: {veredito}")
    print(t2.drop(columns="dif").to_string(index=False))

    papeis = set(F["role"].dropna())
    base = carga.steps[carga.steps["role"].isin(papeis)]
    top, veredito = item3(F["exec_id"].astype(str).map(dias), base["exec_id"].astype(str).map(dias))
    print(f"\n3 · concentração por dia: {veredito}")
    if top and a.mostrar_dias:
        print("dias (não fotografar):", ", ".join(top))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
