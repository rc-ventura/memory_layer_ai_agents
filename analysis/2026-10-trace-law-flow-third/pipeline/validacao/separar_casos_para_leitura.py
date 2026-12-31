"""Separa os casos de `U_tipo_retorno` para leitura por agentes, um a um, e conta as respostas.

Os destinos decididos (memória, sinal de harness, unidade de harness) vieram de regras. Aqui eles viram hipótese: agentes
leem caso a caso, sem saber a resposta esperada, e o script compara. O LLM lê; quem conta é o script.

- `separar`: grava os casos da base 3 em lotes de 20, com os seis grupos misturados (um caso de cada, em rodízio) e em
  ordem sorteada dentro do grupo (semente fixa). Os primeiros lotes já são uma amostra de cada grupo: dá para parar
  antes do fim. Com `--base2`, grava os casos da base 2, que tem o prompt, para a outra pergunta: quem levou ao erro?
- `contar`: lê as respostas e dá o veredito por grupo. O grupo de cada caso só está no `indice.csv`.

Limites fixados em 30/12/2026, antes de qualquer leitura: 80% ou mais das respostas iguais à esperada → CONFIRMADO; menos
de 50% → DERRUBADO; entre os dois, REVER. Quem respondeu "não dá para ver" entra dos dois jeitos: se mudar a faixa, SEM
RESPOSTA. Menos de 30 casos lidos → POUCOS CASOS (menos de 10, se o grupo foi lido inteiro).
Dois leitores nos dois primeiros lotes: menos de 80% de acordo → a pergunta está mal definida, e os vereditos daquela base não valem.

Os casos têm texto do trace: são gravados só em `pipeline/resultados/`, que o git ignora, e não saem do ambiente. A saída
de `contar` só tem contagens. Uso, da raiz:
    uv run python analysis/2026-10-trace-law-flow-third/pipeline/validacao/separar_casos_para_leitura.py separar
    uv run python analysis/2026-10-trace-law-flow-third/pipeline/validacao/separar_casos_para_leitura.py separar --base2
    uv run python analysis/2026-10-trace-law-flow-third/pipeline/validacao/separar_casos_para_leitura.py contar
"""
import argparse
import csv
import json
from pathlib import Path
import random
import re
import subprocess
import sys
import warnings

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import analisar_cascata_tipo_retorno as ac  # noqa: E402
import classificar_valor_tratado_como_dict as cv  # noqa: E402
import conferir_texto_colado_json as cp  # noqa: E402
import contar_evidencia_memoria_harness as ev  # noqa: E402
import detalhar_falhas_json_tipo_retorno as dj  # noqa: E402
import evidencia_harness_falha_como_texto as eh  # noqa: E402
import validar_hipotese_tipo_retorno as vh  # noqa: E402

P = AQUI.parent
ANALYSIS = P.parents[1]
PASTA = P / "resultados" / "leitura_tipo_retorno"
LOTE, MINIMO, MINIMO_INTEIRO, SEMENTE = 20, 30, 10, 20261230
NAO_VE = "nao_da_para_ver"
O_QUE_HOUVE = ("nao_converteu", "colou_texto", "codigo_recusado", "argumento_errado", "ferramenta_falhou", "sem_dado",
               "outro", NAO_VE)
QUEM_LEVOU = ("instrucao", "agente", "ferramenta", "outro", NAO_VE)
# monte: (o que é, respostas esperadas, quantos casos as contagens de 30/12 davam)
MONTES = {
    "monte_1": ("JSON sem converter", ("nao_converteu",), 1370),
    "monte_2": ("texto colado", ("colou_texto",), 156),
    "monte_3": ("código de assunto", ("codigo_recusado",), 427),
    "monte_4": ("argumento errado", ("argumento_errado",), 399),
    "monte_5": ("falha ou recusa da ferramenta", ("ferramenta_falhou", "sem_dado"), 206),
    "monte_6": ("json.loads no retorno direto", ("ferramenta_falhou", "sem_dado"), 583),
    "base2_1": ("JSON sem converter", ("agente",), None),
    "base2_2": ("texto colado", ("agente",), None),
    "base2_3": ("código de assunto", ("instrucao",), 23),
    "base2_4": ("argumento errado", ("agente",), None),   # 35 da validação, mais os motivos de argumento
    "base2_5": ("falha ou recusa da ferramenta", ("ferramenta",), None),
    "base2_6": ("json.loads no retorno direto", ("ferramenta",), None),
}


def monte(anterior, codigo, msg, motivo_da_falha):
    """Em qual monte cai um erro da unidade; None se ele ainda não tem destino."""
    if "JSONDecodeError" in msg:
        achados = dj.falhas([anterior], codigo, msg, set(ev.GRUPO))
        if achados and achados[0][1] == "retorno direto":
            return "monte_6"
        (a, c), m = ac.seguir_auxiliares([anterior, codigo], msg, ev.GRUPO)
        return "monte_2" if cp.origem(a, c, m, ev.GRUPO) == cp.TEXTO else None
    v = cv.valor(msg)
    classe = cv.classe(v)
    if classe == cv.RECUSADO:
        return "monte_4"
    if classe == cv.FALHOU:
        falha = cv.ERRO_DA_FERRAMENTA.match(v)
        texto = falha.group(2) if falha else v
        if re.search(r"assunto n.{1,3}o previsto", texto, re.I):
            return "monte_3"
        return "monte_4" if motivo_da_falha(texto) in ("argumento_do_agente", "json_invalido") else "monte_5"
    if v is not None and cv.fatia(msg, vh.origens_do_acesso([anterior], codigo, msg), v) == cv.F_SEIS:
        return "monte_1"
    return None


def corta(texto, n):
    t = ev.texto(texto).strip()
    return t if len(t) <= n else f"{t[:n * 2 // 3]}\n[... cortado: {len(t) - n} caracteres ...]\n{t[-(n // 3):]}"


def bloco(nome, partes):
    return f"===== CASO {nome}\n" + "\n".join(f"--- {t}\n{corta(x, n) or '(vazio)'}" for t, x, n in partes) + "\n"


def misturar(casos):
    """[(grupo, caso)]: cada grupo em ordem sorteada, e um caso de cada grupo por vez."""
    filas = {}
    for nome, lista in casos.items():
        filas[nome] = sorted(lista, key=lambda c: (str(c[0]), str(c[1])))
        random.Random(SEMENTE).shuffle(filas[nome])
    return [(nome, fila[i]) for i in range(max(map(len, filas.values()), default=0))
            for nome, fila in filas.items() if i < len(fila)]


def gravar(casos, d):
    """casos: {grupo: [(exec_id, passo, partes)]}; d: a pasta da base. Lotes de LOTE e um índice com o grupo."""
    if list(d.glob("lote_*.csv")):
        raise SystemExit(f"{d.name}: já tem respostas gravadas; não regravo os casos por cima")
    d.mkdir(parents=True, exist_ok=True)
    lista = [(f"{d.name}-{i:04d}", nome, c) for i, (nome, c) in enumerate(misturar(casos), 1)]
    for i in range(0, len(lista), LOTE):
        (d / f"lote_{i // LOTE + 1:03d}.txt").write_text("\n".join(bloco(n, c[2]) for n, _, c in lista[i:i + LOTE]),
                                                        encoding="utf-8")
    with open(d / "indice.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([("caso", "grupo", "exec_id", "passo"), *((n, g, c[0], c[1]) for n, g, c in lista)])
    for nome, grupo in casos.items():
        previsto = MONTES[nome][2]
        print(f"{nome} · {MONTES[nome][0]}: {len(grupo)} casos" + (f" (contagem de 30/12: {previsto})" if previsto else ""))
    print(f"{d.name}: {len(lista)} casos misturados, {-(-len(lista) // LOTE)} lotes")


def separar_base3(a):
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
    montes = {m: [] for m in MONTES if m.startswith("monte")}
    for e in t.itertuples():
        antes, depois = ctx.get((e.step_ref, -1), {}), ctx.get((e.step_ref, 1), {})
        codigo, msg = ev.texto(e.code), ev.texto(e.err_msg)
        m = monte(ev.texto(antes.get("code")), codigo, msg, bp.motivo_da_falha)
        if m:
            montes[m].append((e.exec_id, e.step_ref, [
                ("código do passo anterior", antes.get("code"), 1500),
                ("o que o passo anterior imprimiu", antes.get("observations"), 1500),
                ("código do passo que falhou", codigo, 4000), ("o que ele imprimiu antes de falhar", e.observations, 1500),
                ("mensagem de erro", msg, 2500), ("raciocínio do passo seguinte", depois.get("thought"), 1000),
                ("código do passo seguinte", depois.get("code"), 1500), ("erro do passo seguinte", depois.get("err_msg"), 1200)]))
    print("erros da unidade:", len(t), "| nos montes:", sum(map(len, montes.values())))
    gravar(montes, a.pasta / "base3")


def casos_base2(sequencias, prompts, motivo_da_falha):
    """Os mesmos seis grupos. Aqui a frase de erro conta mesmo quando só foi impressa, sem quebrar o código (são poucos
    casos). `prompts` recebe {texto: nome do arquivo}."""
    montes = {m: [] for m in MONTES if m.startswith("base2")}
    for exec_id, papel, _, prompt, usuario, passos in sequencias:
        codigos = [""]
        for i, (codigo, msg, obs) in enumerate(passos):
            codigos.append(ev.texto(codigo))
            f, texto = eh.falha(msg, obs), ev.texto(msg)
            m = monte(codigos[-2], codigos[-1], texto, motivo_da_falha)
            if m is None and f:
                m = {eh.ASSUNTO: "monte_3", eh.VALIDACAO: "monte_4"}.get(f[1]) or (
                    "monte_4" if motivo_da_falha(f[2]) in ("argumento_do_agente", "json_invalido") else "monte_5")
            if m:
                m = m.replace("monte", "base2")
                arquivo = prompts.setdefault(prompt, f"prompt_{len(prompts) + 1:03d}.txt")
                montes[m].append((exec_id, f"{papel}:{i}", [
                    ("prompt de sistema: leia o arquivo", f"prompts/{arquivo}", 100), ("tarefa e pedido do usuário", usuario, 5000),
                    ("código do passo anterior", codigos[-2], 1500), ("código do passo que falhou", codigos[-1], 4000),
                    ("mensagem de erro", texto, 2500), ("o que o passo imprimiu", obs, 2500)]))
    return montes


def separar_base2(a):
    sys.path[:0] = [str(ANALYSIS / ("2026-09-trace-law-flow" if a.ensaio_base1 else "2026-09-trace-law-flow-second") / "pipeline"),
                    str(ANALYSIS)]
    import base_pipeline as bp
    prompts = {}
    montes = casos_base2(eh.ler(bp), prompts, bp.motivo_da_falha)
    gravar(montes, a.pasta / "base2")
    (a.pasta / "prompts").mkdir(exist_ok=True)
    for texto, arquivo in prompts.items():
        (a.pasta / "prompts" / arquivo).write_text(texto or "(a base não traz o prompt deste caso)", encoding="utf-8")


def ler_respostas(arquivo, validas):
    """({caso: resposta}, quantas linhas não valem) de um CSV caso,resposta."""
    respostas, ruins = {}, 0
    with open(arquivo, newline="", encoding="utf-8-sig") as f:
        for linha in csv.reader(f):
            if not linha or linha[0].strip().lower() == "caso":
                continue
            resposta = linha[1].strip().lower() if len(linha) > 1 else ""
            if resposta in validas:
                respostas[linha[0].strip()] = resposta
            else:
                ruins += 1
    return respostas, ruins


def veredito(respostas, esperadas, total):
    n = len(respostas)
    if n < (MINIMO_INTEIRO if n == total else MINIMO):
        return "POUCOS CASOS"
    def faixa(x):
        return "CONFIRMADO" if x >= 0.80 else ("DERRUBADO" if x < 0.50 else "REVER")
    certo, nao_ve = sum(r in esperadas for r in respostas), sum(r == NAO_VE for r in respostas)
    piso, teto = certo / n, (certo + nao_ve) / n
    return faixa(piso) if faixa(piso) == faixa(teto) else "SEM RESPOSTA"


def contar(pasta):
    print("LEITURA DOS CASOS · versão 1")
    for base, validas in (("base3", O_QUE_HOUVE), ("base2", QUEM_LEVOU)):
        d = pasta / base
        if not (d / "indice.csv").exists():
            continue
        with open(d / "indice.csv", newline="", encoding="utf-8") as f:
            grupo = {linha["caso"]: linha["grupo"] for linha in csv.DictReader(f)}
        um, ruins, dois = {}, 0, {}
        for arquivo in sorted(d.glob("lote_*.csv")):
            lidas, r = ler_respostas(arquivo, validas)
            ruins += r + len(set(lidas) - set(grupo))
            (dois if arquivo.stem.endswith("_leitor2") else um).update({c: x for c, x in lidas.items() if c in grupo})
        print(f"\n{base.upper()} · lidos {len(um)} de {len(grupo)} | respostas inválidas: {ruins}")
        comuns = set(um) & set(dois)
        if comuns:
            iguais = sum(um[c] == dois[c] for c in comuns)
            aviso = "" if iguais / len(comuns) >= 0.80 else " → ABAIXO DE 80%: os vereditos desta base não valem"
            print(f"dois leitores: {iguais} de {len(comuns)} iguais{aviso}")
        for nome, (que, esperadas, _) in MONTES.items():
            total = sum(g == nome for g in grupo.values())
            if not total:
                continue
            respostas = [x for c, x in um.items() if grupo[c] == nome]
            contagem = {v: respostas.count(v) for v in validas}
            certo = sum(contagem[v] for v in esperadas)
            print(f"{nome} · {que}: {veredito(respostas, esperadas, total)}")
            print(f"   lidos {len(respostas)} de {total} | como o esperado: {certo}"
                  + (f" ({certo / len(respostas):.0%})" if respostas else ""))
            if respostas:
                print("   " + " | ".join(f"{v} {n}" for v, n in contagem.items() if n))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("acao", choices=("separar", "contar"))
    p.add_argument("--base2", action="store_true", help="separar os casos da base 2, que tem o prompt")
    p.add_argument("--ensaio-base1", action="store_true", help="com --base2, lê o trace da base 1 (ensaio)")
    p.add_argument("--rodada", type=Path, default=P / "resultados" / "observada_dbd40c0f4d3604b1")
    p.add_argument("--fonte", type=Path, help="o parquet da base 3 (padrão: o do pipeline)")
    p.add_argument("--pasta", type=Path, default=PASTA)
    a = p.parse_args(argv)
    for fluxo in (sys.stdout, sys.stderr):
        if hasattr(fluxo, "reconfigure"):
            fluxo.reconfigure(encoding="utf-8", errors="replace")
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    a.pasta = a.pasta.resolve()
    if a.acao == "contar":
        contar(a.pasta)
        return 0
    raiz = ANALYSIS.parent
    if raiz in a.pasta.parents and subprocess.run(["git", "check-ignore", "-q", str(a.pasta / "x.txt")], cwd=raiz).returncode:
        print("a pasta não é ignorada pelo git: os casos têm texto do trace e não podem ficar aqui")
        return 1
    (separar_base2 if a.base2 else separar_base3)(a)
    print("casos em:", a.pasta, "(não sai do ambiente)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
