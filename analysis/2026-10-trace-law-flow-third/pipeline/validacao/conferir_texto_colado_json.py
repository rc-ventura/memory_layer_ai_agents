"""Base 3: o texto que o agente escreveu dentro do `json.loads` é cópia do que ele viu impresso?

Na cascata (29/12/2026), 150 de 161 falhas de `json.loads` sem ligação com as seis ferramentas liam um texto escrito no
código do agente. Hipótese: ele copia o retorno impresso e cola de volta (o gesto da unidade `U_repr_colado`). Este
script olha **todas** as falhas de `json.loads` de `U_tipo_retorno`, separa as que leem um texto do código e compara esse
texto com o que o agente já tinha visto (observações e mensagens de erro dos passos anteriores do mesmo papel):

- cópia do trecho: metade ou mais do texto, em pedaços de 40 letras e números, já tinha aparecido;
- cópia pelas chaves: o critério que o pipeline já usa na `U_repr_colado` (2 ou mais pares "chave": "texto", com 2 ou mais
  dessas chaves já impressas);
- curto: menos de 40 letras e números (um valor inicial como `""` ou `"{}"`); não é cópia;
- diferente: longo, com histórico visível e sem cópia;
- sem como saber: nenhum passo anterior visível, ou não achei o texto no código.

Limites fixados antes de rodar, sobre as falhas que leem texto do código: 70% ou mais de cópias → SÃO DA U_repr_colado;
menos de 40% → NÃO SÃO; entre os dois, MISTO. O "sem como saber" entra dos dois jeitos (nenhuma é cópia, todas são): se
isso mudar a faixa, ou com menos de 30 casos, SEM RESPOSTA.

Limites da medida: a base 3 só tem o passo anterior ao erro e os outros passos com erro da execução, então uma cópia de um
passo mais antigo aparece como "diferente" (a conta de cópias é um piso); as chaves iguais não provam cópia letra a letra,
por isso as duas formas saem separadas. Não muda a classificação. Só imprime contagens, nomes de papel e o motivo do
`json.loads`; o texto não sai do ambiente. Não grava nada. Uso, da raiz:
    uv run python analysis/2026-10-trace-law-flow-third/pipeline/validacao/conferir_texto_colado_json.py
"""
import argparse
import ast
import json
from pathlib import Path
import re
import sys
import unicodedata
import warnings

import pandas as pd

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import analisar_cascata_tipo_retorno as ac  # noqa: E402
import contar_evidencia_memoria_harness as ev  # noqa: E402
import contar_origem_texto_como_dict as co  # noqa: E402
import detalhar_falhas_json_tipo_retorno as dj  # noqa: E402
import validar_hipotese_tipo_retorno as vh  # noqa: E402

P = AQUI.parent
ANALYSIS = P.parents[1]
MINIMO, PEDACO = 30, 40
TEXTO = "texto escrito no código do agente"
TRECHO, CHAVES, CURTO, DIFERENTE, SEM_SABER = ("cópia do trecho", "cópia pelas chaves", "curto (valor inicial)",
                                               "diferente do que foi visto", "sem como saber")
CLASSES = (TRECHO, CHAVES, CURTO, DIFERENTE, SEM_SABER)
# o mesmo padrão do pipeline (base_pipeline.PAR_CHAVE_TEXTO), conferido por teste
PAR_CHAVE_TEXTO = re.compile(r"[\"']([^\"'\n]{1,60})[\"']\s*:\s*[\"']")


def normal(texto):
    """Só letras e números, sem acento, sem as marcas de escape (o impresso e o colado escapam de formas diferentes)."""
    t = re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), texto)
    t = re.sub(r"\\+[nrt]", " ", t)
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]", "", t.lower())


def classificar(texto, visto):
    """Em qual classe cai o texto lido pelo `json.loads`, dado tudo o que o agente já tinha visto."""
    if texto is None:
        return SEM_SABER
    t = normal(texto)
    if len(t) < PEDACO:
        return CURTO
    v = normal(visto)
    if not v:
        return SEM_SABER
    pedacos = [t[i:i + PEDACO] for i in range(0, len(t) - PEDACO + 1, PEDACO)]
    if sum(p in v for p in pedacos) >= len(pedacos) / 2:
        return TRECHO
    chaves = set(PAR_CHAVE_TEXTO.findall(texto))
    vistas = sum(bool(re.search(r"[\"']" + re.escape(c) + r"[\"']\s*:", visto)) for c in chaves)
    return CHAVES if vistas >= 2 else DIFERENTE


def _literal(no, atribuicoes):
    """O texto de uma expressão que é (ou aponta para) um texto do código; None se não for."""
    if isinstance(no, ast.Constant) and isinstance(no.value, str):
        return no.value
    if isinstance(no, ast.JoinedStr):
        return "".join(v.value for v in no.values if isinstance(v, ast.Constant))
    if isinstance(no, ast.Name):
        for i in range(len(atribuicoes) - 1, -1, -1):
            if atribuicoes[i][0] == no.id:
                return _literal(atribuicoes[i][1], atribuicoes[:i])
    if isinstance(no, ast.Call):
        if getattr(no.func, "id", None) == "str" and no.args:
            return _literal(no.args[0], atribuicoes)
        if isinstance(no.func, ast.Attribute):
            return _literal(no.func.value, atribuicoes)
    if isinstance(no, ast.IfExp):
        return _literal(no.body, atribuicoes)
    if isinstance(no, ast.BoolOp):
        return _literal(no.values[0], atribuicoes)
    return None


def _atribuicoes(codigo, ate_linha=None):
    arvore = co.le(codigo)
    achadas = [(n.lineno, n.col_offset, alvo.id, n.value) for n in (ast.walk(arvore) if arvore else ())
               if isinstance(n, ast.Assign) for alvo in n.targets if isinstance(alvo, ast.Name)]
    return [(nome, valor) for linha, _, nome, valor in sorted(achadas, key=lambda a: a[:2])
            if ate_linha is None or linha <= ate_linha]


def texto_lido(anterior, codigo, msg):
    """O maior texto do código que o `json.loads` da linha que falhou leu; None se não achei."""
    achou = co.LINHA.search(msg)
    arvore = co.le(achou.group(1).strip()) if achou else None
    if arvore is None:
        return None
    trecho = achou.group(1).strip()
    numero = next((i for i, l in enumerate(codigo.splitlines(), 1) if trecho.splitlines()[0].strip() in l), None)
    antes = _atribuicoes(anterior) + _atribuicoes(codigo, numero + len(trecho.splitlines()) - 1 if numero else None)
    lidos = [_literal(n.args[0], antes) for n in ast.walk(arvore) if isinstance(n, ast.Call) and n.args and (
        getattr(n.func, "attr", None) in ("loads", "literal_eval") or getattr(n.func, "id", None) == "loads")]
    return max((x for x in lidos if x is not None), key=len, default=None)


def origem(anterior, codigo, msg, grupo):
    o = vh.origens_do_loads([anterior], codigo, msg)
    if o & set(grupo):
        return "retorno de uma das seis ferramentas"
    if "(texto escrito pelo agente)" in o:
        return TEXTO
    if not o or co.SEM_ATRIBUICAO[0] in o:
        return "sem origem visível"
    # sem o nome: pode ser de função escrita pelo agente
    return "outra expressão do agente" if all(x.startswith("(") for x in o) else "chamada de fora das seis"


def medir(t, grupo):
    """t: um erro por linha (exec_id, role, err_msg, code, anterior, visto). Uma linha por falha de `json.loads`."""
    linhas = []
    for e in t.itertuples():
        msg, codigo, anterior = ev.texto(e.err_msg), ev.texto(e.code), ev.texto(e.anterior)
        if "JSONDecodeError" not in msg:
            continue
        (anterior, codigo), msg = ac.seguir_auxiliares([anterior, codigo], msg, grupo)
        de = origem(anterior, codigo, msg, grupo)
        classe = classificar(texto_lido(anterior, codigo, msg), ev.texto(e.visto)) if de == TEXTO else None
        linhas.append({"exec_id": e.exec_id, "role": str(e.role), "origem": de, "classe": classe, "motivo": dj.motivo(msg)})
    return pd.DataFrame(linhas, columns=["exec_id", "role", "origem", "classe", "motivo"])


def faixa(parte):
    return "SÃO DA U_repr_colado" if parte >= 0.70 else ("NÃO SÃO DA U_repr_colado" if parte < 0.40 else "MISTO")


def veredito(F):
    E = F[F["origem"] == TEXTO]
    n = len(E)
    if n < MINIMO:
        return "SEM RESPOSTA", f"só {n} falhas leem texto do código (mínimo {MINIMO})"
    copias, sem = int(E["classe"].isin((TRECHO, CHAVES)).sum()), int((E["classe"] == SEM_SABER).sum())
    piso, teto = copias / n, (copias + sem) / n
    numeros = f"{copias} de {n} são cópia ({piso:.0%}); com as {sem} sem como saber, até {teto:.0%} (limites 70% e 40%)"
    return (faixa(piso) if faixa(piso) == faixa(teto) else "SEM RESPOSTA"), numeros


def cruzar(E, linha, coluna):
    return pd.crosstab(E[linha], E[coluna], margins=True, margins_name="total").to_string()


def historico(alvos, steps, slots):
    """{step_ref: o que o agente já tinha visto}: observações e mensagens de erro dos passos anteriores do mesmo papel.
    steps: exec_id, agente, role, step, step_ref, observations, err_msg. slots: {(step_ref, offset): passo vizinho}."""
    chave = ["exec_id", "agente", "role"]
    por_papel = {k: g.to_dict("records") for k, g in steps.groupby(chave, sort=False, dropna=False)}
    vistos = {}
    for e in steps[steps["step_ref"].isin(set(alvos))].to_dict("records"):
        passos = {}
        def junta(p, numero):
            if numero is not None and pd.notna(numero) and pd.notna(e["step"]) and numero < e["step"]:
                passos.setdefault(numero, []).extend([ev.texto(p.get("observations")), ev.texto(p.get("err_msg"))])
        for r in por_papel.get(tuple(e[c] for c in chave), []):
            junta(r, r["step"])
            for offset in (-1, 1, 2):
                vizinho = slots.get((r["step_ref"], offset), {})
                junta(vizinho, vizinho.get("step"))
        # o passo anterior vale mesmo sem número
        textos = [ev.texto(slots.get((e["step_ref"], -1), {}).get("observations"))]
        vistos[e["step_ref"]] = "\n".join(x for x in textos + [x for n in sorted(passos) for x in passos[n]] if x)
    return vistos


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
    steps = carga.steps.astype({"step_ref": str})
    t = casos[["step_ref", "exec_id"]].merge(steps[["step_ref", "err_msg", "code", "role"]], on="step_ref", how="left")
    ctx = contexto_local(carga)
    t["anterior"] = [ctx.get((r, -1), {}).get("code") for r in t.step_ref]
    json_ = t[t.err_msg.map(lambda m: "JSONDecodeError" in ev.texto(m))]
    vistos = historico(json_.step_ref, steps[["exec_id", "agente", "role", "step", "step_ref", "observations", "err_msg"]], ctx)
    t["visto"] = t.step_ref.map(vistos)

    F = medir(t, ev.GRUPO)
    print("CONFERIR TEXTO COLADO · versão 1")
    print("erros da unidade:", len(t), "| falhas de json.loads:", len(F), "| execuções:", F.exec_id.nunique())
    if not len(F):
        return 0
    leitura, numeros = veredito(F)
    print(f"\nO texto colado é cópia do que ele viu? {leitura}\n   {numeros}")
    print("\nA · o que o json.loads leu, em todas as falhas\n" + F["origem"].value_counts().to_string())
    E = F[F["origem"] == TEXTO]
    if len(E):
        print("\nB · o texto escrito no código\n" + E["classe"].value_counts().reindex(CLASSES, fill_value=0).to_string())
        print("\nC · por motivo da falha\n" + cruzar(E, "motivo", "classe"))
        print("\nD · por papel\n" + cruzar(E, "role", "classe"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
