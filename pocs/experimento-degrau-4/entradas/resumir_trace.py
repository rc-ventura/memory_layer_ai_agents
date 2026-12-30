"""O formato de um trace do Langfuse, sem o conteúdo: cabe numa foto e basta para escrever o adaptador.

Mostra (1) a sequência das observações, (2) se há no trace o que a validação do espelho precisa, para a configuração e
para o comportamento, e (3) cada campo: o tipo, quantas vezes aparece, o maior tamanho e o que há nele
(tarefa, prompt de sistema, código, SQL, erro…), reconhecido por marcas fixas. Nunca imprime um valor de texto: só nomes
de campo, tipos e nomes de observação que parecem identificador (sem espaço). Texto que é JSON por dentro é aberto.

Uso, da raiz (sem argumento, lê os .json de traces-espelho/, ao lado deste arquivo):
    uv run pocs/experimento-degrau-4/entradas/resumir_trace.py [arquivo.json]
"""
import argparse
import json
from pathlib import Path
import re
import sys

PASTA = Path(__file__).resolve().parent / "traces-espelho"
MARCAS = (("tarefa", re.compile(r"\*\*User request:\*\*")), ("prompt de sistema", re.compile(r"def run_query\(")),
          ("código", re.compile(r"<code>|```py|(?<!def )run_query\(query|final_answer\(")),
          ("SQL", re.compile(r"\bselect\b.+\bfrom\b", re.I | re.S)),
          ("saída do passo", re.compile(r"Execution logs:|Last output from code snippet")),
          ("erro do passo", re.compile(r"Code execution failed|is not defined|InterpreterError|Error:")),
          ("falha da consulta", re.compile(r"Query falhou|Error calling tool")))
OTICAS = (("CONFIGURAÇÃO", ("modelo", "tarefa", "prompt de sistema")),
          ("COMPORTAMENTO", ("código", "SQL", "saída do passo", "erro do passo")))
IDENT = re.compile(r"[A-Za-z_][\w.\-]{0,39}")
TIPO = re.compile(r"[A-Z_]{3,20}")
MAX_CHAVES, FUNDO = 30, 9


def abrir(v):
    """O texto que é um objeto ou uma lista JSON vira o próprio objeto."""
    if isinstance(v, str) and v.lstrip()[:1] in ("{", "["):
        try:
            return json.loads(v), True
        except ValueError:
            pass
    return v, False


def identificador(v):
    return v if isinstance(v, str) and IDENT.fullmatch(v) else "(outro nome)"


def percorrer(v, caminho, campos, fundo=0):
    v, era_texto = abrir(v)
    c = campos.setdefault(caminho, {"tipos": set(), "n": 0, "max": 0, "marcas": set()})
    c["n"] += 1
    c["tipos"].add(("texto com JSON: " if era_texto else "") + {dict: "objeto", list: "lista", str: "texto",
                   type(None): "vazio", bool: "sim/não"}.get(type(v), "número"))
    if isinstance(v, (dict, list, str)):
        c["max"] = max(c["max"], len(v))
    if isinstance(v, str) and caminho.rsplit(".", 1)[-1].lower() in ("model", "model_name", "modelname") and IDENT.fullmatch(v):
        c["marcas"].add("modelo")
        c.setdefault("modelos", set()).add(v)
    if isinstance(v, str):
        c["marcas"] |= {nome for nome, rx in MARCAS if rx.search(v)}
    if fundo >= FUNDO:
        return
    if isinstance(v, dict):
        muitas = len(v) > MAX_CHAVES      # muitas chaves: são dados (colunas, variáveis), e não campos
        for k, x in v.items():
            nome = "<chave>" if muitas or not IDENT.fullmatch(str(k)) else k
            percorrer(x, f"{caminho}.{nome}" if caminho else nome, campos, fundo + 1)
    elif isinstance(v, list):
        for x in v:
            t = x.get("type") if isinstance(x, dict) else None
            percorrer(x, f"{caminho}[{t if isinstance(t, str) and TIPO.fullmatch(t) else ''}]", campos, fundo + 1)


def observacoes(v):
    """A maior lista de objetos com `type` e `name`, em qualquer lugar do arquivo."""
    v, _ = abrir(v)
    filhos = list(v.values()) if isinstance(v, dict) else v if isinstance(v, list) else []
    achadas = [observacoes(x) for x in filhos if isinstance(x, (dict, list, str))]
    if isinstance(v, list) and v and all(isinstance(x, dict) and "type" in x and "name" in x for x in v):
        achadas.append(v)
    return max(achadas, key=len, default=[])


def ler(caminho):
    texto = caminho.read_text(encoding="utf-8-sig")
    try:
        return json.loads(texto)
    except ValueError:
        return [json.loads(l) for l in texto.splitlines() if l.strip()]     # um objeto por linha


def resumir(dados, max_obs=30, max_campos=70):
    obs, linhas = observacoes(dados), []
    ordem = sorted(obs, key=lambda o: str(o.get("startTime") or o.get("start_time") or ""))
    pai = {o.get("id"): o.get("parentObservationId") or o.get("parent_observation_id") for o in obs}

    def nivel(o):
        n, i = 0, pai.get(o.get("id"))
        while i in pai and n < 10:
            n, i = n + 1, pai[i]
        return n
    linhas.append(f"observações: {len(obs)}")
    for o in ordem[:max_obs]:
        t = o["type"] if isinstance(o["type"], str) and TIPO.fullmatch(o["type"]) else "?"
        linhas.append(f"  {'  ' * nivel(o)}{t} · {identificador(o['name'])}")
    if len(ordem) > max_obs:
        linhas.append(f"  … mais {len(ordem) - max_obs}")
    campos = {}
    percorrer(dados, "", campos)
    linhas.append("")
    for otica, marcas in OTICAS:
        linhas.append(otica)
        for m in marcas:
            n = sum(m in c["marcas"] for c in campos.values())
            linhas.append(f"  {m}: " + (f"achado em {n} campo(s)" if n else "NÃO ACHADO"))
    linhas.append(f"  nomes de modelo: {sorted({x for c in campos.values() for x in c.get('modelos', ())})}")
    linhas.append(f"\ncampos: {len(campos)} (tipo · vezes · maior tamanho · o que há)")
    # os campos com conteúdo reconhecido vêm primeiro: são os que o adaptador precisa
    itens = sorted(campos.items(), key=lambda i: not i[1]["marcas"])
    for caminho, c in itens[:max_campos]:
        linhas.append(f"  {caminho or '(raiz)'}: {'/'.join(sorted(c['tipos']))} · {c['n']}x · {c['max']}"
                      + (f" · {', '.join(sorted(c['marcas']))}" if c["marcas"] else ""))
    if len(itens) > max_campos:
        linhas.append(f"  … mais {len(itens) - max_campos}")
    return linhas


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("arquivo", nargs="*", type=Path)
    a = p.parse_args(argv)
    for fluxo in (sys.stdout, sys.stderr):
        if hasattr(fluxo, "reconfigure"):
            fluxo.reconfigure(encoding="utf-8", errors="replace")
    arquivos = a.arquivo or sorted(PASTA.glob("*.json*"))
    if not arquivos:
        p.error(f"nenhum .json em {PASTA}")
    print(f"arquivo 1 de {len(arquivos)} · {arquivos[0].stat().st_size // 1024} KB")   # um basta: o formato é o mesmo
    print("\n".join(resumir(ler(arquivos[0]))))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
