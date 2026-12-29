"""`U_tipo_retorno`, o grupo "a ferramenta promete texto JSON e o agente trata como dicionário": é memória ou harness?

Duas leituras, o mesmo erro (o de `contar_origem_texto_como_dict.py`, com todas as origens dentro do grupo):

- **base 2** (trace completo, com prompt): `--base2`. Por versão do prompt do papel: quantas execuções chamaram uma
  ferramenta do grupo, quantas tiveram o erro, e o que aquela versão diz (json na lista de imports, `json.loads` no
  texto, o `Returns:` da petição). Se a taxa muda junto com o prompt, o conserto é no prompt (harness); se o erro
  aparece igual em todas, é lição para o agente (memória).
- **base 3** (sem prompt, janela de passos): sem argumento. Por mês; o que o agente tinha à mão quando errou; e o passo
  seguinte (converteu? deu erro? qual?).

Não grava nada. Imprime só contagens, meses, hash de versão do prompt e nomes. Uso, da raiz:
    uv run python analysis/2026-10-trace-law-flow-third/pipeline/validacao/contar_evidencia_memoria_harness.py --base2
    uv run python analysis/2026-10-trace-law-flow-third/pipeline/validacao/contar_evidencia_memoria_harness.py
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import warnings

import pandas as pd

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import contar_origem_texto_como_dict as co  # noqa: E402

P = AQUI.parent
ANALYSIS = P.parents[1]
GRUPO = ("get_peticao_inicial_from_pasta", "ingestao_peticao_inicial", "plano_mestre_contestacao", "busca_hibrida",
         "geracao_seccional_contestacao", "auditoria_coerencia")
PAPEL = "ontestacaoCivel"
CONVERTE = re.compile(r"json\.loads|literal_eval")


def texto(v):
    return "" if v is None or (not isinstance(v, str) and pd.isna(v)) else str(v)


def chama(codigo, ferramentas):
    return any(re.search(rf"\b{re.escape(f)}\s*\(", codigo) for f in ferramentas)


def do_grupo(anteriores, codigo, msg, grupo):
    """O erro é de texto tratado como dicionário e todo o texto da linha veio de ferramentas do grupo?"""
    f = co.forma(msg)
    achou = co.LINHA.search(msg) if f else None
    if not achou:
        return False
    fora = co.nao_ferramentas([*anteriores, codigo])
    env = {}
    for c in anteriores:
        co.atribuir(c, env, fora)
    trecho = achou.group(1).strip()
    primeira = trecho.splitlines()[0].strip() if trecho else ""
    numero = next((i for i, l in enumerate(codigo.splitlines(), 1) if primeira and primeira in l), None)
    co.atribuir(codigo, env, fora, numero + len(trecho.splitlines()) - 1 if numero else None)
    origens = {o[0] for o in co.candidatos(trecho, f, env, fora) or ()}
    return bool(origens) and origens <= set(grupo)


def tipo_do_seguinte(msg, submecanismo):
    if re.search(r"variable `json` is not defined", msg):
        return "json usado sem import"
    if re.search(r"Import (?:of|from) json\b", msg):
        return "import do json recusado"
    if co.forma(msg):
        return "texto tratado como dicionário de novo"
    return str(submecanismo(msg))


# ---------------------------------------------------------------- base 2: por versão do prompt

def por_versao(S, grupo, papel):
    """S: um passo por linha (exec_id, agente, role, idx, mes, code, err_msg, sysprompt)."""
    S = S[S.role.astype(str).str.contains(papel)]
    linhas = []
    for (exec_id, _, _), g in S.groupby(["exec_id", "agente", "role"], sort=False):
        g = g.sort_values("idx")
        prompt = next((p for p in map(texto, g.sysprompt) if p), "")
        anteriores, erros = [], 0
        for p in g.itertuples():
            codigo = texto(p.code)
            erros += do_grupo(anteriores, codigo, texto(p.err_msg), grupo)
            anteriores.append(codigo)
        lista = re.search(r"only from the following list of modules: \[(.*?)\]", prompt)
        peticao = re.search(r"def get_peticao_inicial_from_pasta\b.*?Returns?:\s*(\w+)", prompt, re.S)
        todo = "\n".join(anteriores)
        linhas.append({
            "versao": hashlib.sha256(prompt.encode("utf-8")).hexdigest()[:8], "mes": str(g.mes.iloc[0]),
            "chamou": chama(todo, grupo), "com_erro": erros > 0, "erros": erros,
            "converteu": chama(todo, grupo) and bool(CONVERTE.search(todo)),
            "json_na_lista": "sem a frase" if not lista else ("sim" if "'json'" in lista.group(1) else "nao"),
            "loads_no_prompt": prompt.count("json.loads"),
            "returns_peticao": peticao.group(1).lower() if peticao else "—"})
    return pd.DataFrame(linhas)


def resumo_versoes(T):
    return T.groupby("versao").agg(
        de=("mes", "min"), ate=("mes", "max"), execs=("chamou", "size"), chamaram=("chamou", "sum"),
        com_erro=("com_erro", "sum"), erros=("erros", "sum"), converteram=("converteu", "sum"),
        json_lista=("json_na_lista", "first"), loads=("loads_no_prompt", "first"),
        returns=("returns_peticao", "first")).sort_values(["de", "ate"])


# ---------------------------------------------------------------- base 3: o contexto do erro

def contexto(t, grupo, submecanismo):
    """t: um erro por linha (exec_id, mes, err_msg, code, anterior, seguinte_code, seguinte_err, tem_seguinte)."""
    linhas = []
    for e in t.itertuples():
        msg, codigo, anterior = texto(e.err_msg), texto(e.code), texto(e.anterior)
        if not do_grupo([anterior], codigo, msg, grupo):
            continue
        seguinte, erro_seg = texto(e.seguinte_code), texto(e.seguinte_err)
        junto = anterior + "\n" + codigo
        no_passo = chama(codigo, grupo)
        linhas.append({
            "exec_id": e.exec_id, "mes": str(e.mes),
            "chamou_no_proprio_passo": no_passo,
            "chamou_antes_e_imprimiu": not no_passo and chama(anterior, grupo) and "print(" in anterior,
            "ja_importava_json": bool(re.search(r"\bimport json\b|\bimport [\w, ]*\bjson\b", junto)),
            "ja_convertia_outro_valor": bool(CONVERTE.search(junto)),
            "tem_seguinte": bool(e.tem_seguinte),
            "seguinte_converte": bool(CONVERTE.search(seguinte)),
            "seguinte_com_erro": bool(erro_seg),
            "tipo_do_erro_seguinte": tipo_do_seguinte(erro_seg, submecanismo) if erro_seg else None})
    return pd.DataFrame(linhas)


def imprimir_contexto(C):
    n = len(C)
    print(n, "erros do grupo |", C.exec_id.nunique() if n else 0, "execuções")
    if not n:
        return
    print("\nA · por mês")
    print(C.groupby("mes").agg(erros=("exec_id", "size"), execucoes=("exec_id", "nunique")).to_string())
    print("\nB · o que o agente tinha à mão quando errou (erros)")
    for k, rotulo in (("chamou_no_proprio_passo", "chamou a ferramenta e acessou no mesmo passo (não viu o retorno)"),
                      ("chamou_antes_e_imprimiu", "chamou no passo anterior e imprimiu algo"),
                      ("ja_importava_json", "já tinha `import json`"),
                      ("ja_convertia_outro_valor", "já usava json.loads em outro ponto")):
        print(f"{int(C[k].sum()):6}  {rotulo}")
    S = C[C.tem_seguinte]
    print("\nC · o passo seguinte:", len(S), "com passo seguinte")
    print(S.groupby(["seguinte_converte", "seguinte_com_erro"]).size().rename("erros").to_string())
    print("\nD · quando o passo seguinte deu erro, qual")
    print(S.tipo_do_erro_seguinte.dropna().value_counts().head(8).to_string())


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--base2", action="store_true", help="o trace completo da base 2 (o TRACE do pipeline dela)")
    p.add_argument("--trace", type=Path, help="outro trace completo, no lugar do da base 2")
    p.add_argument("--rodada", type=Path, default=P / "resultados" / "observada_dbd40c0f4d3604b1")
    p.add_argument("--fonte", type=Path, help="o parquet da base 3 (padrão: o do pipeline)")
    p.add_argument("--ferramentas", help="outras ferramentas no lugar do grupo, separadas por vírgula")
    p.add_argument("--papel", default=PAPEL)
    a = p.parse_args(argv)
    for fluxo in (sys.stdout, sys.stderr):
        if hasattr(fluxo, "reconfigure"):
            fluxo.reconfigure(encoding="utf-8", errors="replace")
    warnings.filterwarnings("ignore", category=SyntaxWarning)   # do código do agente, que só é lido
    grupo = tuple(a.ferramentas.split(",")) if a.ferramentas else GRUPO

    if a.base2 or a.trace:
        pasta = "2026-09-trace-law-flow" if a.trace else "2026-09-trace-law-flow-second"
        sys.path.insert(0, str(ANALYSIS / pasta / "pipeline"))
        import base_pipeline as bp
        if a.trace:
            bp.TRACE = str(a.trace)
        S = pd.DataFrame(bp.explodir_memoria(bp.carregar_trace())[1])
        T = por_versao(S, grupo, a.papel)
        print("papel com", a.papel, "|", len(T), "execuções")
        if len(T):
            pd.set_option("display.width", 200)
            print(resumo_versoes(T).to_string())
        return 0

    sys.path[:0] = [str(P), str(ANALYSIS)]
    import base_pipeline as bp
    import mineracao_observada as mo
    from episodios_trace import contexto_local
    R = mo.caminho_io(a.rodada.resolve())
    man = json.loads((R / "manifesto.json").read_text(encoding="utf-8"))
    ext = man.get("extracao") or "v2"
    carga = bp.carregar_carga(a.fonte or Path(bp.EXTRACOES[ext]), ext)
    casos = mo.ler_artefato(R, "perfis/U_tipo_retorno/casos.csv", rodada_id=man["rodada_id"], fonte_id=man["fonte_id"])
    passos = carga.steps[["step_ref", "err_msg", "code", "mes"]].astype({"step_ref": str})
    t = casos[["step_ref", "exec_id"]].merge(passos, on="step_ref", how="left")
    ctx = contexto_local(carga)
    antes = [ctx.get((r, -1), {}) for r in t.step_ref]
    depois = [ctx.get((r, 1), {}) for r in t.step_ref]
    t["anterior"] = [x.get("code") for x in antes]
    t["seguinte_code"] = [x.get("code") for x in depois]
    t["seguinte_err"] = [x.get("err_msg") for x in depois]
    t["tem_seguinte"] = [bool(texto(x.get("code")) or texto(x.get("err_msg"))) for x in depois]
    imprimir_contexto(contexto(t, grupo, bp.submecanismo))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
