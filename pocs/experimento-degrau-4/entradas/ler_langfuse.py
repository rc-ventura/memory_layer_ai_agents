"""Lê os traces do agente espelho exportados do Langfuse e mostra as duas óticas: configuração e comportamento.

Lê todo .json de traces-espelho/, grava o mesmo JSONL que o `extrair` do validar_espelho.py grava para a produção (em
../espelho/espelho.jsonl, fora do repositório: tem a pergunta do usuário) e chama o `comparar`. Na tela saem só
contagens, nomes e códigos (hash).

Como cada passo é remontado: o trace do Langfuse não guarda o passo do agente, só as chamadas ao modelo. Cada chamada
recebe o histórico inteiro, então o que apareceu entre uma chamada e a seguinte (o código executado, a saída, o erro) é
o que aconteceu naquele passo. O último passo não tem chamada seguinte: o código vem da resposta do modelo, e um erro
nele não é visto. Uso, da raiz do repositório:

    uv run pocs/experimento-degrau-4/entradas/ler_langfuse.py
"""
import argparse
import ast
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import resumir_trace as rt  # noqa: E402
import validar_espelho as ve  # noqa: E402

PAPEL = re.compile(r"role=(?:<MessageRole\.\w+: )?'([\w-]+)'")
CODIGO = re.compile(r"<code>(.*?)(?:</code>|\Z)|```(?:python|py)?\n(.*?)(?:```|\Z)", re.S)


def mensagem(m):
    """(papel, texto, lida). A mensagem vem como objeto ou como o texto `ChatMessage(role=…, content=…, tool_calls=…)`."""
    m, _ = rt.abrir(m)
    if isinstance(m, dict):
        return str(m.get("role") or ""), ve.texto(m.get("content")), True
    m = str(m)
    papel, inicio = PAPEL.search(m), m.find("content=")
    if papel and inicio >= 0:
        for fim in re.finditer(r", tool_calls=", m):
            try:
                return papel.group(1), ve.texto(ast.literal_eval(m[inicio + 8:fim.start()])), True
            except (ValueError, SyntaxError):
                continue
    return papel.group(1) if papel else "", m, False


def campo(v, fim):
    """O primeiro valor cujo caminho termina em `fim`, com ou sem ponto dentro do nome da chave."""
    v, _ = rt.abrir(v)
    for k, x in v.items() if isinstance(v, dict) else ():
        if (str(k) == fim or str(k).endswith("." + fim)) and x not in (None, ""):
            return x
        achado = campo(x, fim)
        if achado is not None:
            return achado
    return None


def codigo_da_resposta(t):
    return "\n\n".join((a or b).strip() for a, b in CODIGO.findall(t))


def montar_passo(entrada, novas, saida, modelo, ultimo):
    """Um passo no formato da produção (ActionStep), com só o que o `perfil` lê."""
    codigo, obs, erro = None, [], None
    for papel, t in novas:
        t = re.sub(r"\ACall id: \S+\n", "", t)
        if t.startswith("Calling tools:\n"):
            try:
                codigo = "\n\n".join(str(c["function"]["arguments"]) for c in ast.literal_eval(t.split("\n", 1)[1]))
            except (ValueError, SyntaxError, KeyError, TypeError):
                pass
        elif t.startswith("Observation:"):
            obs.append(t)
        elif t.startswith("Error:\n"):
            erro = t
    if codigo is None:
        codigo = codigo_da_resposta(ve.texto(saida.get("content")))
    return {"code_action": codigo, "observations": "\n".join(obs), "error": {"message": erro} if erro else None,
            "model_input_messages": [{"role": p, "content": t} for p, t in entrada[:1]],
            "model_output_message": {"raw": {"model": modelo}}, "token_usage": saida.get("token_usage"),
            "is_final_answer": ultimo}


def chamadas_do_trace(dados):
    """[(linha do JSONL, conferência)], uma por execução de agente que recebeu uma tarefa."""
    obs = rt.observacoes(dados)
    inicio = lambda o: str(o.get("startTime") or o.get("start_time") or "")
    pai = lambda o: o.get("parentObservationId") or o.get("parent_observation_id")
    saida = []
    for agente in sorted((o for o in obs if o["type"] == "AGENT"), key=inicio):
        tarefa = (rt.abrir(agente.get("input"))[0] or {})
        tarefa = tarefa.get("task") if isinstance(tarefa, dict) else None
        geracoes, ilegiveis = [], 0
        # só as chamadas feitas pelo próprio agente: uma ferramenta também pode chamar um modelo
        for g in sorted((o for o in obs if o["type"] == "GENERATION" and pai(o) == agente.get("id")), key=inicio):
            e, s = rt.abrir(g.get("input"))[0], rt.abrir(g.get("output"))[0]
            msgs = [mensagem(m) for m in (e.get("messages") or [])] if isinstance(e, dict) else []
            ilegiveis += sum(not m[2] for m in msgs)
            geracoes.append(([m[:2] for m in msgs], s if isinstance(s, dict) else {"content": s},
                             campo(g, "llm.model_name") or g.get("model")))
        if not tarefa or not geracoes:
            continue
        passos, repetidas = [], 0
        for i, (msgs, s, modelo) in enumerate(geracoes):
            ultimo = i == len(geracoes) - 1
            novas = [] if ultimo else geracoes[i + 1][0][len(msgs):]
            if not ultimo and not novas:        # o mesmo pedido outra vez: a chamada ao modelo foi refeita
                repetidas += 1
                continue
            passos.append(montar_passo(msgs, novas, s, modelo, ultimo and bool(agente.get("output"))))
        nomes = campo(agente, "smolagents.tools_names")
        saida.append(({"exec_id": str(agente.get("traceId") or agente.get("id")), "chamada": len(saida) + 1,
                       "inicio": inicio(agente), "status": None, **ve.perfil(str(tarefa), passos)},
                      {"ilegiveis": ilegiveis, "repetidas": repetidas, "sem_codigo": sum(not p["code_action"] for p in passos),
                       "ferramentas": sorted(map(str, nomes)) if isinstance(nomes, list) else None}))
    return saida


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--traces", type=Path, default=rt.PASTA, help="a pasta com os .json exportados do Langfuse")
    p.add_argument("--producao", type=Path, default=ve.PASTA / "producao.jsonl")
    p.add_argument("--saida", type=Path, default=ve.PASTA / "espelho.jsonl", help="o JSONL do espelho, FORA do repositório")
    a = p.parse_args(argv)
    for fluxo in (sys.stdout, sys.stderr):
        if hasattr(fluxo, "reconfigure"):
            fluxo.reconfigure(encoding="utf-8", errors="replace")
    if a.saida.resolve().is_relative_to(ve.REPO):
        p.error("--saida deve ficar fora do repositório: o arquivo tem a pergunta do usuário")
    arquivos = sorted(a.traces.glob("*.json*"))
    if not arquivos:
        p.error(f"nenhum .json em {a.traces}")
    if not a.producao.exists():
        p.error("falta a produção: rode antes o `validar_espelho.py extrair`")
    todas, vistos = [], set()
    print("LEITURA DOS TRACES DO ESPELHO")
    for i, arq in enumerate(arquivos, start=1):
        achadas = chamadas_do_trace(rt.ler(arq))
        if not achadas:
            print(f"  trace {i}: NENHUMA execução de agente com tarefa")
        for l, c in achadas:
            if (l["exec_id"], l["chamada"]) in vistos:
                print(f"  trace {i}: repetido, não conta de novo")
                continue
            vistos.add((l["exec_id"], l["chamada"]))
            todas.append(l)
            print(f"  trace {i}: pergunta {l['chave'] or 'NÃO LIDA'} | {l['passos']} passos, {l['consultas']} consultas, {l['erros']} erros"
                  f" | {l['fluxo']} | respondeu: {'sim' if l['respondeu'] else 'NÃO'}")
            print(f"    mensagens ilegíveis: {c['ilegiveis']} | passos sem código: {c['sem_codigo']} | chamadas refeitas: {c['repetidas']}")
            if c["ferramentas"] is not None:
                fora = sorted(set(c["ferramentas"]) ^ set(l["declaradas"]))
                print(f"    ferramentas registradas x descritas no prompt: {f'só em um dos lados: {fora}' if fora else 'as mesmas'}")
    if not todas:
        p.error("nenhuma execução lida")
    a.saida.parent.mkdir(parents=True, exist_ok=True)
    with open(a.saida, "w", encoding="utf-8") as fh:
        fh.writelines(json.dumps(l, ensure_ascii=False) + "\n" for l in todas)
    print()
    return ve.main(["comparar", "--producao", str(a.producao), "--espelho", str(a.saida)])


if __name__ == "__main__":
    raise SystemExit(main())
