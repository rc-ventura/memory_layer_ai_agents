"""Base 2 (trace completo): o que uma versão do prompt tem de diferente das versões em que o erro não apareceu?

Compara a versão alvo (a que concentra o erro do grupo "promete texto JSON") com todas as versões sem esse erro:
as linhas que só a alvo tem e as que todas as outras têm e ela não. Na tela sai só **onde** estão (a declaração de qual
ferramenta, a etapa de qual ferramenta) e quantas são. O **texto** das linhas vai para um arquivo na sua pasta pessoal,
fora do repositório: é system prompt, **não sai do ambiente** (nem por foto).

Uso, da raiz:
    uv run python analysis/2026-10-trace-law-flow-third/pipeline/validacao/comparar_versao_prompt.py
"""
import argparse
from collections import Counter
import difflib
import hashlib
from pathlib import Path
import re
import sys
import warnings

import pandas as pd

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import contar_evidencia_memoria_harness as ev  # noqa: E402

ALVO = "4a46d431"


def curto(prompt):
    return hashlib.sha256(prompt.encode("utf-8")).hexdigest()[:8]


def linhas_com_lugar(prompt):
    """[(lugar, linha)] das linhas não vazias. O lugar só tem número e nome de ferramenta declarada."""
    ferramentas = set(re.findall(r"^\s*def\s+(\w+)\s*\(", prompt, re.M))
    lugar, saida = "começo do prompt", []
    for bruta in prompt.splitlines():
        linha = " ".join(bruta.split())
        if not linha:
            continue
        declara = re.match(r"def (\w+) ?\(", linha)
        numero = re.match(r"(\d{1,2})\. +(\w+)?", linha)
        if declara:
            lugar = "declaração de " + declara.group(1)
        elif numero:
            nome = numero.group(2)
            lugar = f"etapa {numero.group(1)}: {nome}" if nome in ferramentas else f"item numerado {numero.group(1)}"
        saida.append((lugar, linha))
    return saida


def comparar(alvo, outras):
    """(só na alvo, em todas as outras e não na alvo): listas de (lugar, linha)."""
    da_alvo = linhas_com_lugar(alvo)
    delas = [linhas_com_lugar(p) for p in outras]
    textos = [{l for _, l in d} for d in delas]
    em_alguma, em_todas = set().union(*textos), set.intersection(*textos)
    meus = {l for _, l in da_alvo}
    return ([x for x in da_alvo if x[1] not in em_alguma],
            [x for x in delas[0] if x[1] in em_todas and x[1] not in meus])


def por_lugar(itens, n=15):
    c = Counter(lugar for lugar, _ in itens)
    return "\n".join(f"{q:5}  {lugar}" for lugar, q in c.most_common(n)) + f"\nlugares mostrados: {min(n, len(c))} de {len(c)}"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--versao", default=ALVO, help="o hash curto da versão alvo")
    p.add_argument("--trace", type=Path, help="outro trace completo, no lugar do da base 2")
    p.add_argument("--saida", type=Path, help="o arquivo com o texto das diferenças (padrão: na pasta pessoal)")
    a = p.parse_args(argv)
    for fluxo in (sys.stdout, sys.stderr):
        if hasattr(fluxo, "reconfigure"):
            fluxo.reconfigure(encoding="utf-8", errors="replace")
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    saida = (a.saida or Path.home() / f"diff_prompt_{a.versao}.txt").resolve()
    if ev.ANALYSIS.parent in saida.parents:
        print("o texto do prompt não pode ser gravado dentro do repositório")
        return 1
    pasta = "2026-09-trace-law-flow" if a.trace else "2026-09-trace-law-flow-second"
    sys.path.insert(0, str(ev.ANALYSIS / pasta / "pipeline"))
    import base_pipeline as bp
    if a.trace:
        bp.TRACE = str(a.trace)
    S = pd.DataFrame(bp.explodir_memoria(bp.carregar_trace())[1])
    T = ev.por_versao(S, ev.GRUPO, ev.PAPEL)
    prompts = {curto(t): t for t in map(ev.texto, S[S.role.astype(str).str.contains(ev.PAPEL)].sysprompt) if t}
    R = ev.resumo_versoes(T)
    if a.versao not in R.index:
        print("versão não encontrada. Versões:", ", ".join(R.index))
        return 1
    sem_erro = [v for v in R.index if v != a.versao and R.com_erro[v] == 0 and R.chamaram[v] > 0]
    if not sem_erro:
        print("não há versão sem o erro para comparar")
        return 1
    so_alvo, falta = comparar(prompts[a.versao], [prompts[v] for v in sem_erro])
    parecida = max(sem_erro, key=lambda v: difflib.SequenceMatcher(
        None, prompts[a.versao].splitlines(), prompts[v].splitlines(), autojunk=False).ratio())

    print(f"alvo {a.versao}: {int(R.chamaram[a.versao])} chamaram, {int(R.com_erro[a.versao])} com erro |",
          f"versões sem erro: {len(sem_erro)} ({int(R.chamaram[sem_erro].sum())} execuções)")
    print(f"\nA · linhas que só a alvo tem: {len(so_alvo)}")
    print(por_lugar(so_alvo))
    print(f"\nB · linhas que todas as sem erro têm e a alvo não: {len(falta)}")
    print(por_lugar(falta))

    diff = difflib.unified_diff(prompts[parecida].splitlines(), prompts[a.versao].splitlines(),
                                f"sem erro {parecida}", f"alvo {a.versao}", lineterm="", n=2)
    bloco = lambda itens: [f"[{lugar}] {linha}" for lugar, linha in itens]
    saida.write_text("\n".join(
        ["TEXTO DE SYSTEM PROMPT: não sai do ambiente.", "", "== só na alvo ==", *bloco(so_alvo), "",
         "== em todas as sem erro e não na alvo ==", *bloco(falta), "",
         f"== diff contra a versão sem erro mais parecida ({parecida}) ==", *diff]), encoding="utf-8")
    print(f"\nversão sem erro mais parecida: {parecida}")
    print(f"texto das diferenças (NÃO sai do ambiente): {saida}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
