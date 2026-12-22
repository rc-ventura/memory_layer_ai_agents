"""Base 3: o que o agente faz, e o que escreve, no passo depois de um `json.loads` que falhou no retorno de uma ferramenta.

Sobre as falhas "Expecting value (no 1o caractere)" no retorno direto das seis ferramentas, lê o passo seguinte:
- o que ele FAZ (o código): repete a mesma chamada, muda os argumentos, chama outra ferramenta, só inspeciona, desiste;
- o que ele ESCREVE (o raciocínio, antes do código): se diz que veio vazio, que não é JSON, que houve erro, que vai
  tentar de novo (palavras-chave: conta a presença, não entende o texto);
- se deu certo: o passo seguinte não erra.

Só imprime contagens. O texto do agente (código e raciocínio) não sai do ambiente. Para LER casos, `--amostra N` grava
N casos num arquivo FORA do repositório (padrão: a pasta pessoal); esse arquivo também não sai do ambiente.

Regra de leitura, fixada antes de rodar: uma estratégia ou um sinal "se destaca" só se tiver 30 casos ou mais e a taxa de
erro no passo seguinte pelo menos 15 pontos abaixo da taxa geral. Se nenhuma se destacar, a leitura é que o agente não
tem uma recuperação melhor que outra nesses dados e a memória não pode recomendar uma.

Limites: "chama de novo sem erro" não prova que a segunda resposta da ferramenta foi boa; a mesma chamada é decidida pelo
texto da chamada, e os argumentos podem valer outra coisa. Não grava nada no repositório. Uso, da raiz:
    uv run python analysis/2026-10-trace-law-flow-third/pipeline/validacao/analisar_recuperacao_json.py
"""
import argparse
import ast
import json
from pathlib import Path
import random
import re
import sys
import warnings

import pandas as pd

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import classificar_retorno_nao_json as cr  # noqa: E402
import contar_evidencia_memoria_harness as ev  # noqa: E402
import contar_origem_texto_como_dict as co  # noqa: E402
import detalhar_falhas_json_tipo_retorno as dj  # noqa: E402

P = AQUI.parent
ANALYSIS = P.parents[1]
SEM_SEGUINTE = "sem passo seguinte"
DESISTE = "desiste e entrega a resposta"
MESMA = "repete a mesma chamada"
ARGUMENTOS = "repete a ferramenta com outros argumentos"
OUTRA = "chama outra ferramenta do grupo, não essa"
INSPECIONA = "só imprime, sem chamar ferramenta"
NADA = "nem chama ferramenta nem imprime"
ESTRATEGIAS = (MESMA, ARGUMENTOS, OUTRA, INSPECIONA, DESISTE, NADA, SEM_SEGUINTE)
CONFERE = re.compile(r"isinstance\(|startswith\(|\.strip\(|\bif not\b|==\s*[\"']{2}|\blen\(|\bis None\b|\bis not None\b")
RACIOCINIO = {
    "diz que veio vazio": r"vazi[oa]|empty|sem conte[uú]do|nenhum conte[uú]do",
    "diz que não é JSON ou é inválido": r"json inv[aá]lid|n[aã]o [eé] (um )?json|n[aã]o (retornou|devolveu) (um )?json|"
                                        r"inv[aá]lid|malformad|formato",
    "fala em erro ou falha da ferramenta": r"erro|falh|timeout|tempo esgotado|indispon[ií]ve",
    "diz que vai tentar de novo": r"novamente|de novo|outra vez|tentar|retry",
    "fala em string ou texto": r"\bstring\b|\btexto\b",
    "diz que vai inspecionar": r"inspecion|verific|imprim|print|conferir|examin"}


def chamadas(codigo, nomes):
    """{ferramenta: {texto de cada chamada}} para as ferramentas de `nomes` no código."""
    arvore = co.le(codigo)
    achados = {}
    for n in ast.walk(arvore) if arvore else ():
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in nomes:
            achados.setdefault(n.func.id, set()).add(ast.unparse(n))
    return achados


def em_laco(codigo, ferramenta):
    arvore = co.le(codigo)
    return any(isinstance(n, (ast.For, ast.While)) and ferramenta in chamadas(ast.unparse(n), {ferramenta})
               for n in ast.walk(arvore) if arvore)


def tem_try(codigo):
    arvore = co.le(codigo)
    return any(isinstance(n, ast.Try) for n in ast.walk(arvore)) if arvore else False


def estrategia(codigo_erro, codigo_seguinte, ferramenta, grupo):
    """O que o passo seguinte faz, em uma categoria só."""
    if not codigo_seguinte:
        return SEM_SEGUINTE
    antes, depois = chamadas(codigo_erro, {ferramenta}), chamadas(codigo_seguinte, set(grupo))
    if ferramenta in depois:
        return MESMA if antes.get(ferramenta, set()) & depois[ferramenta] else ARGUMENTOS
    if depois:
        return OUTRA
    if "final_answer(" in codigo_seguinte:
        return DESISTE
    return INSPECIONA if cr.PRINT.search(codigo_seguinte) else NADA


def sinais_do_codigo(codigo, ferramenta, grupo):
    return {"imprime": bool(cr.PRINT.search(codigo)), "protege com try/except": tem_try(codigo),
            "confere o retorno (tipo, vazio, início)": bool(CONFERE.search(codigo)),
            "repete em laço": em_laco(codigo, ferramenta), "converte de novo com json.loads":
            bool(re.search(r"json\.loads\(|\bloads\(", codigo)), "usa outro decodificador": bool(cr.DECODIFICADOR.search(codigo)),
            "trata a cerca": "```" in codigo, "espera antes (sleep)": "sleep(" in codigo,
            "refaz três ou mais ferramentas do grupo": len(chamadas(codigo, set(grupo))) >= 3}


def medir(t, grupo):
    """t: um erro da unidade por linha (exec_id, err_msg, code, anterior, seguinte_code, seguinte_thought, seguinte_err).
    Uma linha por falha no 1º caractere, no retorno direto de uma ferramenta do grupo."""
    linhas = []
    for e in t.itertuples():
        msg = ev.texto(e.err_msg)
        if "JSONDecodeError" not in msg or dj.motivo(msg) != "Expecting value (no 1o caractere)":
            continue
        achados = [a for a in dj.falhas([ev.texto(e.anterior)], ev.texto(e.code), msg, set(grupo))
                   if a[1] == "retorno direto"]
        if not achados:
            continue
        ferramenta, codigo, pensou = achados[0][0], ev.texto(e.seguinte_code), ev.texto(e.seguinte_thought)
        linha = {"exec_id": e.exec_id, "step_ref": getattr(e, "step_ref", None), "ferramenta": ferramenta,
                 "estratégia": estrategia(ev.texto(e.code), codigo, ferramenta, grupo),
                 "erra no seguinte": ev.texto(e.seguinte_err) != ""}
        linha.update({f"código · {k}": v for k, v in sinais_do_codigo(codigo, ferramenta, grupo).items()})
        linha.update({f"raciocínio · {k}": bool(re.search(r, pensou, re.I)) for k, r in RACIOCINIO.items()})
        linhas.append(linha)
    return pd.DataFrame(linhas)


def taxa(F, mascara):
    n = int(mascara.sum())
    return n, (F[mascara]["erra no seguinte"].mean() if n else float("nan"))


def destaques(F):
    """Estratégias e sinais com 30 casos ou mais e taxa de erro 15 pontos abaixo da geral."""
    geral = F["erra no seguinte"].mean()
    achados = []
    for nome in ESTRATEGIAS:
        n, r = taxa(F, F["estratégia"] == nome)
        if n >= 30 and r <= geral - 0.15:
            achados.append((nome, n, r))
    for c in [c for c in F.columns if c.startswith(("código · ", "raciocínio · "))]:
        n, r = taxa(F, F[c])
        if n >= 30 and r <= geral - 0.15:
            achados.append((c, n, r))
    return geral, achados


def leitura(F):
    geral, achados = destaques(F)
    if not achados:
        return f"NENHUMA SE DESTACA (erro geral no seguinte {geral:.0%}): sem recuperação melhor que outra nesses dados"
    return "SE DESTACAM (erro geral no seguinte %.0f%%): " % (geral * 100) + "; ".join(
        f"{nome} ({n} casos, erro {r:.0%})" for nome, n, r in achados)


def tabelas(F):
    linhas = []
    for nome in ESTRATEGIAS:
        n, r = taxa(F, F["estratégia"] == nome)
        if n:
            linhas.append((nome, n, f"{r:.0%}"))
    t1 = pd.DataFrame(linhas, columns=["o que o passo seguinte faz", "casos", "erra no seguinte"])
    sinais = []
    for c in [c for c in F.columns if c.startswith(("código · ", "raciocínio · "))]:
        n, r = taxa(F, F[c])
        sinais.append((c, n, f"{n / len(F):.0%}", f"{r:.0%}" if n else "—"))
    t2 = pd.DataFrame(sinais, columns=["sinal no passo seguinte", "casos", "% das falhas", "erra no seguinte"])
    return t1.to_string(index=False), t2.to_string(index=False)


def escrever_amostra(t, F, grupo, saida, quantos):
    """N casos para LER no ambiente: o trecho que falhou, o raciocínio e o código do passo seguinte."""
    rng = random.Random(20261209)
    escolhidos = sorted(rng.sample(sorted(F.exec_id.unique()), min(quantos, F.exec_id.nunique())))
    blocos = []
    for exec_id in escolhidos:
        e = t[t.exec_id == exec_id].iloc[0]
        blocos.append(f"===== execução {exec_id}\n--- código do passo que falhou\n{ev.texto(e.code)}\n"
                      f"--- erro\n{ev.texto(e.err_msg)}\n--- o que o agente escreveu no passo seguinte (raciocínio)\n"
                      f"{ev.texto(e.seguinte_thought)}\n--- código do passo seguinte\n{ev.texto(e.seguinte_code)}\n"
                      f"--- erro do passo seguinte\n{ev.texto(e.seguinte_err) or '(nenhum)'}\n")
    saida.write_text("\n".join(blocos), encoding="utf-8")
    return len(blocos)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--rodada", type=Path, default=P / "resultados" / "observada_dbd40c0f4d3604b1")
    p.add_argument("--fonte", type=Path, help="o parquet da base 3 (padrão: o do pipeline)")
    p.add_argument("--ferramentas", help="outras ferramentas no lugar do grupo, separadas por vírgula")
    p.add_argument("--amostra", type=int, help="grava N casos para ler, fora do repositório")
    p.add_argument("--saida", type=Path, help="onde gravar a amostra (padrão: ~/recuperacao_amostra.txt)")
    a = p.parse_args(argv)
    for fluxo in (sys.stdout, sys.stderr):
        if hasattr(fluxo, "reconfigure"):
            fluxo.reconfigure(encoding="utf-8", errors="replace")
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    grupo = tuple(a.ferramentas.split(",")) if a.ferramentas else ev.GRUPO
    saida = (a.saida or Path.home() / "recuperacao_amostra.txt").resolve()
    if a.amostra and ANALYSIS.parent in saida.parents:
        print("o texto do agente não pode ser gravado dentro do repositório")
        return 1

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

    F = medir(t, grupo)
    print(len(F), "falhas no 1o caractere, no retorno direto das ferramentas do grupo |", F.exec_id.nunique() if len(F) else 0,
          "execuções")
    if not len(F):
        return 0
    print("\nLEITURA:", leitura(F))
    t1, t2 = tabelas(F)
    print("\nA · o que o passo seguinte faz\n" + t1)
    print("\nB · sinais no passo seguinte (código e raciocínio)\n" + t2)
    if a.amostra:
        print(f"\n{escrever_amostra(t, F, grupo, saida, a.amostra)} casos gravados em {saida} (não sai do ambiente)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
