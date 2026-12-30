"""Base 3: quando a ferramenta devolve uma frase de erro, de quem é o erro: da ferramenta, do harness ou do agente?

Em 30/12/2026, `classificar_valor_tratado_como_dict.py` achou 1.032 erros de `U_tipo_retorno` em que o agente abriu uma
frase de erro ("Error calling tool…") como se fosse o resultado. Aqui, quatro perguntas:

A. **"Assunto não previsto" (491).** A ferramenta não atende o caso, ou o agente passou um código fora da lista? Pista
   (base 1, 6 casos): o código passado era o nome do mesmo assunto em outra ferramenta, ou quase igual a um aceito, e no
   passo seguinte o agente usou um código da lista. Limites fixados antes de rodar:
   - código trocado (aceito por outra ferramenta, ou quase igual a um aceito) em 70% ou mais → CÓDIGO TROCADO; menos de
     40% → A FERRAMENTA NÃO ATENDE O CASO; entre os dois, MISTO;
   - no passo seguinte, com um código da lista na mesma ferramenta, a recusa some em 75% ou mais → TROCAR RESOLVE; menos
     de 50% → NÃO RESOLVE; entre os dois, PARCIAL.
   O que não dá para ler entra dos dois jeitos: se mudar a faixa, ou com menos de 30 casos, SEM RESPOSTA.
B. **A falha da plataforma (18) e o motivo não reconhecido (39).** Qual regra casou, em qual ferramenta.
C. **O agente podia ter visto?** A chamada que falhou está no próprio passo do erro (ele não viu a frase antes de abrir)
   ou no anterior? O código confere o retorno?
D. **Os 584 `json.loads` que falham no retorno direto das seis.** A frase de erro da ferramenta aparece no que o agente
   imprimiu nesse passo ou no seguinte? É um piso: quem não imprimiu fica como "não aparece". Sem veredito.

Limites da medida: o código passado só é lido quando é um texto fixo no argumento com "assunto" no nome; as listas aceitas
vêm das próprias mensagens; "a recusa some" não prova que a resposta da ferramenta foi boa.

Não grava nada. Imprime só contagens, meses e nomes (de ferramenta, papel, classe de exceção e regra); as mensagens, os
códigos e o código do agente não saem. `--mostrar-motivos` mostra o motivo mascarado dos não reconhecidos, para LER no
ambiente, sem fotografar. Uso, da raiz:
    uv run python analysis/2026-10-trace-law-flow-third/pipeline/validacao/investigar_falha_da_ferramenta.py
"""
import argparse
import ast
from collections import Counter, defaultdict
from difflib import SequenceMatcher
import json
from pathlib import Path
import re
import sys
import unicodedata
import warnings

import pandas as pd

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import classificar_valor_tratado_como_dict as cv  # noqa: E402
import contar_evidencia_memoria_harness as ev  # noqa: E402
import contar_origem_texto_como_dict as co  # noqa: E402
import detalhar_falhas_json_tipo_retorno as dj  # noqa: E402

P = AQUI.parent
ANALYSIS = P.parents[1]
MINIMO = 30

DE_OUTRA, QUASE, OUTRO = "aceito por outra ferramenta", "quase igual a um aceito", "sem relação com os aceitos"
NA_LISTA, SEM_LER = "está na lista (contradição)", "não deu para ler o código ou a lista"
TROCADO = (DE_OUTRA, QUASE)
CLASSES = (DE_OUTRA, QUASE, OUTRO, NA_LISTA, SEM_LER)
SEG_ACEITO, SEG_OUTRO, SEG_SEM = "mesma ferramenta, código da lista", "mesma ferramenta, outro código", "não chama de novo"
LISTA = re.compile(r"previsto[^\[]{0,40}(\[[^\]]*\])", re.I)
RECUSA = re.compile(r"Error calling tool \\*'(\w+)\\*'[^\n]{0,20}Assunto n", re.I)
CONFERE = re.compile(r"\bisinstance\s*\(|\.startswith\s*\(|Error calling|['\"]Error|validation error", re.I)
EXCECAO = re.compile(r"\b([A-Z]\w*(?:Error|Exception|Timeout))\b")


def aceitos(motivo):
    """Os códigos que a mensagem diz aceitar; vazio se ela não traz a lista."""
    achou = LISTA.search(motivo or "")
    return frozenset(re.findall(r"'([^'\\]+)\\*'", achou.group(1))) if achou else frozenset()


def _constantes(codigos):
    valores = {}
    for arvore in filter(None, map(co.le, codigos)):
        for n in ast.walk(arvore):
            if isinstance(n, ast.Assign) and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str):
                valores.update({a.id: n.value.value for a in n.targets if isinstance(a, ast.Name)})
    return valores


def codigos_passados(ferramenta, codigos):
    """Os textos passados no argumento de assunto das chamadas da ferramenta no último código que a chama."""
    valores = _constantes(codigos)
    for arvore in filter(None, map(co.le, reversed(codigos))):
        chamadas = [n for n in ast.walk(arvore) if isinstance(n, ast.Call) and getattr(n.func, "id", None) == ferramenta]
        if chamadas:
            achados = set()
            for k in (k for c in chamadas for k in c.keywords if k.arg and "assunto" in k.arg):
                v = k.value.value if isinstance(k.value, ast.Constant) else valores.get(getattr(k.value, "id", None))
                if isinstance(v, str):
                    achados.add(v)
            return achados
    return set()


def _pedacos(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return [p for p in re.split(r"[^a-z0-9]+", s) if p and p not in ("de", "do", "da", "para")]


def parecidos(a, b):
    x, y = _pedacos(a), _pedacos(b)
    return bool(x and y) and (set(x) <= set(y) or set(y) <= set(x)
                              or SequenceMatcher(None, " ".join(x), " ".join(y)).ratio() >= 0.75)


def classe_do_codigo(passados, lista, de_outras):
    """O código recusado, comparado com o que a ferramenta aceita e com o que as outras aceitam."""
    recusados = passados - lista
    if not lista or not passados:
        return SEM_LER
    if not recusados:
        return NA_LISTA
    if recusados & de_outras:
        return DE_OUTRA
    return QUASE if any(parecidos(r, c) for r in recusados for c in lista) else OUTRO


def medir_assunto(t):
    """t: um erro por linha (exec_id, role, mes, err_msg, code, anterior, seguinte_code, seguinte_err, seguinte_obs)."""
    linhas, por_ferramenta = [], defaultdict(set)
    for e in t.itertuples():
        falha = cv.ERRO_DA_FERRAMENTA.match(cv.valor(ev.texto(e.err_msg)) or "")
        if falha and re.search(r"assunto n.{1,3}o previsto", falha.group(2), re.I):
            lista = aceitos(falha.group(2))
            por_ferramenta[falha.group(1)] |= lista
            linhas.append((e, falha.group(1), lista))
    saida = []
    for e, ferramenta, lista in linhas:
        codigos = [ev.texto(e.anterior), ev.texto(e.code)]
        de_outras = set().union(*[c for f, c in por_ferramenta.items() if f != ferramenta])
        seguinte = ev.texto(e.seguinte_code)
        depois = SEG_SEM
        if ev.chama(seguinte, [ferramenta]):
            usou = codigos_passados(ferramenta, [*codigos, seguinte])
            depois = SEG_ACEITO if usou and usou <= lista else SEG_OUTRO
        texto_seguinte = f"{ev.texto(e.seguinte_err)}\n{ev.texto(e.seguinte_obs)}"
        saida.append({"exec_id": e.exec_id, "role": str(e.role), "mes": str(e.mes), "ferramenta": ferramenta,
                      "classe": classe_do_codigo(codigos_passados(ferramenta, codigos), lista, de_outras),
                      "seguinte": depois, "recusa_de_novo": ferramenta in RECUSA.findall(texto_seguinte),
                      "seguinte_erra": bool(ev.texto(e.seguinte_err))})
    return pd.DataFrame(saida, columns=["exec_id", "role", "mes", "ferramenta", "classe", "seguinte", "recusa_de_novo",
                                        "seguinte_erra"]), por_ferramenta


def veredito_codigo(A):
    n = len(A)
    if n < MINIMO:
        return "SEM RESPOSTA", f"só {n} casos (mínimo {MINIMO})"
    def faixa(x):
        return "CÓDIGO TROCADO" if x >= 0.70 else ("A FERRAMENTA NÃO ATENDE O CASO" if x < 0.40 else "MISTO")
    trocado, sem = int(A["classe"].isin(TROCADO).sum()), int(A["classe"].isin((SEM_LER, NA_LISTA)).sum())
    piso, teto = trocado / n, (trocado + sem) / n
    return (faixa(piso) if faixa(piso) == faixa(teto) else "SEM RESPOSTA",
            f"{trocado} de {n} são código trocado ({piso:.0%}); com os {sem} sem leitura, até {teto:.0%} (limites 70% e 40%)")


def veredito_troca(A):
    E = A[A["seguinte"] == SEG_ACEITO]
    n = len(E)
    if n < MINIMO:
        return "SEM RESPOSTA", f"só {n} casos usam um código da lista no passo seguinte (mínimo {MINIMO})"
    some = 1 - E["recusa_de_novo"].mean()
    leitura = "TROCAR RESOLVE" if some >= 0.75 else ("NÃO RESOLVE" if some < 0.50 else "PARCIAL")
    return leitura, f"{n} casos usam um código da lista; a recusa some em {some:.0%} (limites 75% e 50%)"


def regra_do_motivo(motivo, grupo, regras):
    s = unicodedata.normalize("NFKD", motivo).encode("ascii", "ignore").decode().lower().strip()
    return next((padrao for g, padrao, _ in regras if g == grupo and re.search(padrao, s)), "—")


def medir_plataforma(t, motivo_da_falha, regras, mascarar):
    linhas = []
    for e in t.itertuples():
        falha = cv.ERRO_DA_FERRAMENTA.match(cv.valor(ev.texto(e.err_msg)) or "")
        grupo = motivo_da_falha(falha.group(2)) if falha else None
        if grupo in ("plataforma", "nao_reconhecido"):
            classe = EXCECAO.search(falha.group(2))
            linhas.append({"exec_id": e.exec_id, "role": str(e.role), "grupo": grupo, "ferramenta": falha.group(1),
                           "regra_ou_excecao": regra_do_motivo(falha.group(2), grupo, regras) if grupo == "plataforma"
                           else (classe.group(1) if classe else "(sem classe no texto)"),
                           "mascarado": mascarar(falha.group(2))})
    return pd.DataFrame(linhas, columns=["exec_id", "role", "grupo", "ferramenta", "regra_ou_excecao", "mascarado"])


def medir_visibilidade(t):
    """Onde está a chamada que falhou, e se o código confere o retorno. Só as frases que nomeiam a ferramenta."""
    onde, confere = Counter(), Counter()
    for e in t.itertuples():
        falha = cv.ERRO_DA_FERRAMENTA.match(cv.valor(ev.texto(e.err_msg)) or "")
        if falha:
            codigo, anterior = ev.texto(e.code), ev.texto(e.anterior)
            onde["no próprio passo do erro" if ev.chama(codigo, [falha.group(1)]) else
                 "no passo anterior" if ev.chama(anterior, [falha.group(1)]) else "mais atrás ou não achei"] += 1
            confere["tem alguma conferência" if CONFERE.search(codigo) else "não confere"] += 1
    return onde, confere


def medir_json(t, grupo):
    """Nos `json.loads` que falham no retorno direto: a frase de erro da ferramenta aparece impressa?"""
    linhas = []
    for e in t.itertuples():
        msg = ev.texto(e.err_msg)
        if "JSONDecodeError" not in msg:
            continue
        achados = dj.falhas([ev.texto(e.anterior)], ev.texto(e.code), msg, set(grupo))
        if not achados or achados[0][1] != "retorno direto":
            continue
        frase = re.compile(rf"Error calling tool \\*'{re.escape(achados[0][0])}|Input validation error")
        depois = f"{ev.texto(e.seguinte_err)}\n{ev.texto(e.seguinte_obs)}"
        linhas.append({"exec_id": e.exec_id, "ferramenta": achados[0][0], "mes": str(e.mes),
                       "frase": "impressa no próprio passo" if frase.search(ev.texto(e.observations)) else
                       "aparece no passo seguinte" if frase.search(depois) else "não aparece",
                       "seguinte_imprime": bool(ev.texto(e.seguinte_obs).strip())})
    return pd.DataFrame(linhas, columns=["exec_id", "ferramenta", "mes", "frase", "seguinte_imprime"])


def cruzar(E, linha, coluna):
    return pd.crosstab(E[linha], E[coluna], margins=True, margins_name="total").to_string()


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--rodada", type=Path, default=P / "resultados" / "observada_dbd40c0f4d3604b1")
    p.add_argument("--fonte", type=Path, help="o parquet da base 3 (padrão: o do pipeline)")
    p.add_argument("--mostrar-motivos", action="store_true", help="o motivo mascarado; para ler no ambiente, sem foto")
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
    passos = carga.steps[["step_ref", "err_msg", "code", "role", "mes", "observations"]].astype({"step_ref": str})
    t = casos[["step_ref", "exec_id"]].merge(passos, on="step_ref", how="left")
    ctx = contexto_local(carga)
    depois = [ctx.get((r, 1), {}) for r in t.step_ref]
    t["anterior"] = [ctx.get((r, -1), {}).get("code") for r in t.step_ref]
    for nome, campo in (("seguinte_code", "code"), ("seguinte_err", "err_msg"), ("seguinte_obs", "observations")):
        t[nome] = [x.get(campo) for x in depois]

    print("FALHA DA FERRAMENTA · versão 1\nerros da unidade:", len(t))
    A, listas = medir_assunto(t)
    print("\nA · assunto não previsto:", len(A), "erros |", A.exec_id.nunique(), "execuções")
    for nome, v in (("o código estava trocado?", veredito_codigo(A)), ("trocar o código resolve?", veredito_troca(A))):
        print(f"\n{nome} {v[0]}\n   {v[1]}")
    if len(A):
        print("\nA1 · o código recusado, por ferramenta\n" + cruzar(A, "classe", "ferramenta"))
        g = A.groupby("seguinte").agg(casos=("exec_id", "size"), recusa_de_novo=("recusa_de_novo", "sum"),
                                      com_erro=("seguinte_erra", "sum"))
        print("\nA2 · o passo seguinte\n" + g.to_string())
        print("\nA3 · quantos códigos cada ferramenta aceita, e quantos são comuns com outra")
        for f, c in sorted(listas.items()):
            fora = set().union(*[x for g_, x in listas.items() if g_ != f])
            print(f"{f}: {len(c)} códigos, {len(c & fora)} aceitos também por outra")
        print("\nA4 · por mês\n" + A["mes"].value_counts().sort_index().to_string())
        print("\nA5 · por papel\n" + A["role"].value_counts().to_string())

    B = medir_plataforma(t, bp.motivo_da_falha, bp.MOTIVO_REGRAS, bp.mascarar_motivo)
    print("\nB · plataforma e não reconhecidos:", len(B))
    if len(B):
        print(B.groupby(["grupo", "ferramenta", "regra_ou_excecao"]).size().sort_values(ascending=False).head(25).to_string())
        if a.mostrar_motivos:
            print("\n(só para ler no ambiente, sem fotografar)\n" + B.groupby(["grupo", "mascarado"]).size().to_string())

    onde, confere = medir_visibilidade(t)
    print("\nC · onde está a chamada que falhou:", dict(onde), "\n    o código confere o retorno?", dict(confere))

    D = medir_json(t, ev.GRUPO)
    print("\nD · json.loads que falha no retorno direto das seis:", len(D))
    if len(D):
        print(cruzar(D, "ferramenta", "frase"))
        nao = D[D["frase"] == "não aparece"]
        print("dos que não aparecem, o passo seguinte imprime algo em", int(nao["seguinte_imprime"].sum()), "de", len(nao))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
