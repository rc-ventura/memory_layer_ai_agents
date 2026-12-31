"""Desempata a leitura dos grupos 1 (JSON sem converter) e 3 (código de assunto) na base 2: o prompt induz, ou é do agente?

Na primeira leitura (30/12/2026), o grupo 1 deu instrução 8 e agente 5; o grupo 3, instrução 7, ferramenta 5, agente 10 e
um sem ver. Aqui, mais dois leitores leem os mesmos casos, sem ver as respostas anteriores.

- `separar`: copia os casos dos dois grupos, já gravados por `separar_casos_para_leitura.py --base2`, para `desempate/`.
- `contar`: junta os três leitores. Cada caso vai para o lado em que dois dos três votaram: **harness** (instrução ou
  ferramenta) ou **agente**; sem dois votos iguais, fica sem lado.

Limites fixados em 30/12/2026, depois da primeira leitura e antes das outras duas: 60% ou mais dos casos num lado → aquele
lado; senão, SEM DECISÃO. Se os dois leitores novos concordarem no lado em menos de 70% dos casos, LEITURA INSTÁVEL. Um
grupo só tem veredito quando todos os casos têm os três votos.

No grupo 3, `contar` também cruza o voto com quem escreveu o código recusado, lido no trace da base 2. A saída só tem
contagens e o nome da parte do prompt que cada leitor apontou. Uso, da raiz:
    uv run python analysis/2026-10-trace-law-flow-third/pipeline/validacao/desempatar_leitura.py separar
    uv run python analysis/2026-10-trace-law-flow-third/pipeline/validacao/desempatar_leitura.py contar
"""
import argparse
from collections import Counter
import csv
from pathlib import Path
import random
import re
import sys
import warnings

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import contar_evidencia_memoria_harness as ev  # noqa: E402
import evidencia_harness_falha_como_texto as eh  # noqa: E402
import separar_casos_para_leitura as sl  # noqa: E402

GRUPOS = {"base2_1": "JSON sem converter", "base2_3": "código de assunto"}
NOVOS = ("leitor2", "leitor3")
HARNESS, AGENTE, SEM_LADO = "harness", "agente", "sem lado"
LADO = {"instrucao": HARNESS, "ferramenta": HARNESS, "agente": AGENTE}


def ler_indice(pasta):
    with open(pasta / "base2" / "indice.csv", newline="", encoding="utf-8") as f:
        return {linha["caso"]: linha for linha in csv.DictReader(f) if linha["grupo"] in GRUPOS}


def separar(pasta):
    indice, textos = ler_indice(pasta), {}
    for arquivo in sorted((pasta / "base2").glob("lote_*.txt")):
        for pedaco in re.split(r"(?m)^(?====== CASO base2-\d{4}$)", arquivo.read_text(encoding="utf-8")):
            achou = re.match(r"===== CASO (base2-\d{4})\n", pedaco)
            if achou and achou.group(1) in indice:
                textos[achou.group(1)] = pedaco
    d = pasta / "desempate"
    if list(d.glob("lote_*.csv")):
        raise SystemExit("desempate: já tem respostas gravadas; não regravo os casos por cima")
    d.mkdir(exist_ok=True)
    ordem = sorted(textos)
    random.Random(sl.SEMENTE).shuffle(ordem)
    for i in range(0, len(ordem), sl.LOTE):
        (d / f"lote_{i // sl.LOTE + 1:03d}.txt").write_text("\n".join(textos[c] for c in ordem[i:i + sl.LOTE]), encoding="utf-8")
    print(f"desempate: {len(ordem)} de {len(indice)} casos, {-(-len(ordem) // sl.LOTE)} lotes")


def ler_votos(arquivos, casos):
    votos, onde = {}, {}
    for arquivo in arquivos:
        lidas, _ = sl.ler_respostas(arquivo, sl.QUEM_LEVOU)
        votos.update({c: v for c, v in lidas.items() if c in casos})
        with open(arquivo, newline="", encoding="utf-8-sig") as f:
            onde.update({l[0].strip(): re.sub(r"\d", "9", l[2].strip())[:45] for l in csv.reader(f)
                         if len(l) > 2 and l[2].strip() and l[0].strip() in casos})
    return votos, onde


def maioria(votos):
    lado, n = Counter(LADO.get(v, SEM_LADO) for v in votos).most_common(1)[0]
    return lado if n >= 2 else SEM_LADO


def veredito(leitores, casos):
    """leitores: três {caso: voto}. Devolve (leitura, números)."""
    completos = [c for c in casos if all(c in l for l in leitores)]
    if not casos or len(completos) < len(casos):
        return "FALTA LER", f"{len(completos)} de {len(casos)} casos com os três votos"
    n = len(completos)
    acordo = sum(LADO.get(leitores[1][c], SEM_LADO) == LADO.get(leitores[2][c], SEM_LADO) for c in completos)
    lados = Counter(maioria([l[c] for l in leitores]) for c in completos)
    numeros = (f"harness {lados[HARNESS]}, agente {lados[AGENTE]}, sem lado {lados[SEM_LADO]}, de {n} (limite 60%) | "
               f"os dois leitores novos concordam em {acordo} de {n}")
    if acordo / n < 0.70:
        return "LEITURA INSTÁVEL", numeros
    return next((nome for lado, nome in ((HARNESS, "SINAL DE HARNESS"), (AGENTE, "DO AGENTE")) if lados[lado] / n >= 0.60),
                "SEM DECISÃO"), numeros


def quem_escreveu(sequencias, indice):
    """{caso: origem do código recusado}, para os casos do grupo 3."""
    procura = {(l["exec_id"], l["passo"]): c for c, l in indice.items() if l["grupo"] == "base2_3"}
    achados = {}
    for exec_id, papel, _, prompt, usuario, passos in sequencias:
        codigos = [""]
        for i, (codigo, msg, obs) in enumerate(passos):
            codigos.append(ev.texto(codigo))
            caso = procura.get((str(exec_id), f"{papel}:{i}"))
            f = eh.falha(msg, obs) if caso else None
            if f:
                achados[caso] = eh.de_onde_veio(f[0], f[1], f[2], codigos[-2:], prompt, usuario)
    return achados


def contar(pasta, sequencias):
    indice = ler_indice(pasta)
    primeiro = ler_votos([a for a in sorted((pasta / "base2").glob("lote_*.csv")) if "leitor" not in a.stem], indice)
    leitores = [primeiro] + [ler_votos(sorted((pasta / "desempate").glob(f"lote_*_{n}.csv")), indice) for n in NOVOS]
    origem = quem_escreveu(sequencias, indice)
    print("DESEMPATE · versão 1")
    for grupo, nome in GRUPOS.items():
        casos = [c for c, l in indice.items() if l["grupo"] == grupo]
        leitura, numeros = veredito([v for v, _ in leitores], casos)
        print(f"\n{grupo} · {nome}: {leitura}\n   {numeros}")
        for quem, (votos, _) in zip(("leitor 1", "leitor 2", "leitor 3"), leitores):
            print(f"   {quem}: " + (" | ".join(f"{v} {n}" for v, n in Counter(votos[c] for c in casos if c in votos).most_common())
                                   or "(sem respostas)"))
        completos = [c for c in casos if all(c in v for v, _ in leitores)]
        if grupo == "base2_3" and completos:
            print("   a maioria, por quem escreveu o código recusado:")
            for (o, lado), n in Counter((origem.get(c, "(não achei)"), maioria([v[c] for v, _ in leitores])) for c in completos).most_common():
                print(f"      {o} → {lado}: {n}")
        apontado = Counter((v[c], o[c]) for v, o in leitores for c in casos if c in v and c in o)
        if apontado:
            print("   a parte que os leitores apontaram (as 12 mais citadas):")
            for (voto, parte), n in apontado.most_common(12):
                print(f"      {voto} · {parte}: {n}")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("acao", choices=("separar", "contar"))
    p.add_argument("--ensaio-base1", action="store_true", help="lê o trace da base 1 (ensaio)")
    p.add_argument("--pasta", type=Path, default=sl.PASTA)
    a = p.parse_args(argv)
    for fluxo in (sys.stdout, sys.stderr):
        if hasattr(fluxo, "reconfigure"):
            fluxo.reconfigure(encoding="utf-8", errors="replace")
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    if not (a.pasta / "base2" / "indice.csv").exists():
        print("falta a leitura da base 2: rode antes separar_casos_para_leitura.py separar --base2")
        return 1
    if a.acao == "separar":
        separar(a.pasta)
        return 0
    sys.path[:0] = [str(sl.ANALYSIS / ("2026-09-trace-law-flow" if a.ensaio_base1 else "2026-09-trace-law-flow-second") / "pipeline"),
                    str(sl.ANALYSIS)]
    import base_pipeline as bp
    contar(a.pasta, eh.ler(bp))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
