"""Base 3: quando o agente trata um texto como dicionário (`U_tipo_retorno`), de qual ferramenta veio o texto?

Os erros: "string indices must be integers" e `.get`/`.keys`/`.items` num objeto que a mensagem imprime como `{...}`
(um dicionário teria o método, então é texto). Para cada um, acha na linha que falhou a variável indexada e segue as
atribuições do passo anterior e do passo do erro (é a janela de código que a base 3 traz) até a chamada que produziu o
valor. A base 3 não tem prompt: é ferramenta toda função chamada que não é do Python, não foi importada nem escrita pelo
agente. O que cada uma promete devolver se lê no prompt das bases 1 e 2.

Como ler o `como_chegou`: só o "retorno direto" mostra que o retorno inteiro era texto. Num campo ou num item de laço,
o texto é aquele pedaço; o retorno pode ser um dicionário (percorrer um dicionário entrega as chaves, que são texto).

Limites: a leitura é do código (não executa); o que foi atribuído antes do passo anterior não aparece; uma atribuição de
um passo anterior que falhou no meio conta como feita; valor guardado dentro de uma lista ou dicionário do agente não é
seguido.

Não grava nada. Imprime só contagens e nomes de função. Uso, da raiz (os dois argumentos são opcionais: a pasta da
rodada e o parquet):
    uv run python analysis/2026-10-trace-law-flow-third/pipeline/validacao/contar_origem_texto_como_dict.py
"""
import ast
import builtins
import json
from pathlib import Path
import re
import sys
import warnings

import pandas as pd

P = Path(__file__).resolve().parents[1]

INDICE = "string indices must be integers"
METODO = re.compile(r"Object (?=\{)[\s\S]*? has no attribute (get|keys|items)\b")
LINHA = re.compile(r"failed at line '(.*?)' due to", re.S)
SEM_ATRIBUICAO = ("(sem atribuição nos dois passos)", ())


def forma(msg):
    if INDICE in msg:
        return "indexado por chave"
    m = METODO.search(msg)
    return "." + m.group(1) if m else None


def le(codigo):
    try:
        return ast.parse(codigo)
    except (SyntaxError, ValueError):
        return None


def nao_ferramentas(codigos):
    """Nomes chamáveis que não são ferramenta: os do Python, os importados e as funções escritas pelo agente."""
    nomes = set(dir(builtins))
    for arvore in filter(None, map(le, codigos)):
        for no in ast.walk(arvore):
            if isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                nomes.add(no.name)
            elif isinstance(no, (ast.Import, ast.ImportFrom)):
                nomes.update((a.asname or a.name).split(".")[0] for a in no.names)
    return nomes


def origem(no, env, fora):
    """(de onde veio, caminho até aqui) de uma expressão."""
    if isinstance(no, ast.Name):
        return env.get(no.id, SEM_ATRIBUICAO)
    if isinstance(no, ast.Await):
        return origem(no.value, env, fora)
    if isinstance(no, ast.Subscript):
        de, caminho = origem(no.value, env, fora)
        return de, caminho + ("campo ou item",)
    if isinstance(no, ast.Call):
        f = no.func
        if isinstance(f, ast.Name):
            if f.id == "str" and no.args:
                de, caminho = origem(no.args[0], env, fora)
                return de, caminho + ("str()",)
            return ("(outra função)" if f.id in fora else f.id), ()
        if isinstance(f, ast.Attribute):
            if f.attr in ("loads", "literal_eval") and no.args:
                de, caminho = origem(no.args[0], env, fora)
                return de, caminho + ("convertido",)
            de, caminho = origem(f.value, env, fora)
            return de, caminho + ("campo ou item" if f.attr == "get" else "método",)
    if isinstance(no, ast.JoinedStr) or (isinstance(no, ast.Constant) and isinstance(no.value, str)):
        return "(texto escrito pelo agente)", ()
    if isinstance(no, (ast.Dict, ast.List, ast.Tuple, ast.Set, ast.DictComp, ast.ListComp)):
        return "(montado pelo agente)", ()
    if isinstance(no, ast.IfExp):
        return origem(no.body, env, fora)
    if isinstance(no, ast.BoolOp):
        return origem(no.values[0], env, fora)
    return "(outra expressão)", ()


def atribuir(codigo, env, fora, ate_linha=None):
    """Atualiza env com as atribuições e laços do código, na ordem em que aparecem."""
    arvore = le(codigo)
    if arvore is None:
        return
    eventos = []
    for no in ast.walk(arvore):
        if isinstance(no, ast.Assign):
            eventos += [(no.lineno, no.col_offset, alvo, no.value, False) for alvo in no.targets]
        elif isinstance(no, ast.AnnAssign) and no.value is not None:
            eventos.append((no.lineno, no.col_offset, no.target, no.value, False))
        elif isinstance(no, (ast.For, ast.AsyncFor)):
            eventos.append((no.lineno, no.col_offset, no.target, no.iter, True))
        elif isinstance(no, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
            eventos += [(no.lineno, no.col_offset, g.target, g.iter, True) for g in no.generators]
    for linha, _, alvo, valor, e_laco in sorted(eventos, key=lambda e: e[:2]):
        if ate_linha is not None and linha > ate_linha:
            break
        de, caminho = origem(valor, env, fora)
        em_partes = isinstance(alvo, (ast.Tuple, ast.List))
        if e_laco or em_partes:
            caminho = caminho + ("campo ou item",)
        for nome in (alvo.elts if em_partes else [alvo]):
            if isinstance(nome, ast.Name):
                env[nome.id] = (de, caminho)


def candidatos(trecho, f, env, fora):
    """As origens do que a linha que falhou indexa (ou de quem ela chama o método)."""
    arvore = le(trecho)
    if arvore is None:
        return None
    if f == "indexado por chave":
        indices = [n for n in ast.walk(arvore) if isinstance(n, ast.Subscript)]
        por_texto = [n for n in indices if isinstance(n.slice, ast.Constant) and isinstance(n.slice.value, str)]
        alvos = [n.value for n in (por_texto or indices)]
    else:
        alvos = [n.func.value for n in ast.walk(arvore) if isinstance(n, ast.Call)
                 and isinstance(n.func, ast.Attribute) and n.func.attr == f[1:]]
    return {origem(a, env, fora) for a in alvos}


def rastrear(anterior, codigo, msg, f):
    """(de onde veio, como chegou) do valor que a linha que falhou tratou como dicionário."""
    fora = nao_ferramentas([anterior, codigo])
    env = {}
    atribuir(anterior, env, fora)
    achou = LINHA.search(msg)
    if not achou:
        return "(mensagem sem a linha)", "—"
    trecho = achou.group(1).strip()
    primeira = trecho.splitlines()[0].strip() if trecho else ""
    numero = next((i for i, l in enumerate(codigo.splitlines(), 1) if primeira and primeira in l), None)
    atribuir(codigo, env, fora, numero + len(trecho.splitlines()) - 1 if numero else None)
    origens = candidatos(trecho, f, env, fora)
    if origens is None:
        return "(linha que não se lê)", "—"
    if not origens:
        return "(não achei a expressão na linha)", "—"
    de = {o[0] for o in origens}
    if len(de) > 1:
        return "mais de uma: " + " + ".join(sorted(de)), "—"
    de = de.pop()
    if de == SEM_ATRIBUICAO[0] and not anterior:
        return "(o passo anterior não veio)", "—"
    caminhos = {o[1] for o in origens}
    return de, "mais de um nível" if len(caminhos) > 1 else (" > ".join(next(iter(caminhos))) or "retorno direto")


def medir(erros):
    """erros: uma linha por erro (exec_id, role, err_msg, code, anterior). Só os de texto tratado como dicionário."""
    linhas = []
    for e in erros.itertuples():
        msg, code, anterior = ("" if pd.isna(v) else str(v) for v in (e.err_msg, e.code, e.anterior))
        f = forma(msg)
        if f:
            de, como = rastrear(anterior, code, msg, f)
            linhas.append({"exec_id": e.exec_id, "role": e.role, "forma": f, "origem": de, "como_chegou": como,
                           "tem_anterior": bool(anterior)})
    return pd.DataFrame(linhas, columns=["exec_id", "role", "forma", "origem", "como_chegou", "tem_anterior"])


def tabela(E, chaves, n):
    t = E.groupby(chaves).agg(erros=("exec_id", "size"), execucoes=("exec_id", "nunique"), papeis=("role", "nunique"))
    t = t.sort_values("erros", ascending=False)
    return f"{t.head(n).to_string()}\nlinhas mostradas: {min(n, len(t))} de {len(t)}"


def main(argv):
    sys.path[:0] = [str(P), str(P.parents[1])]
    import base_pipeline as bp
    import mineracao_observada as mo
    from episodios_trace import contexto_local
    for fluxo in (sys.stdout, sys.stderr):
        if hasattr(fluxo, "reconfigure"):
            fluxo.reconfigure(encoding="utf-8", errors="replace")
    warnings.filterwarnings("ignore", category=SyntaxWarning)   # do código do agente, que só é lido

    R = mo.caminho_io((Path(argv[0]) if argv else P / "resultados" / "observada_dbd40c0f4d3604b1").resolve())
    man = json.loads((R / "manifesto.json").read_text(encoding="utf-8"))
    ext = man.get("extracao") or "v2"
    carga = bp.carregar_carga(Path(argv[1] if len(argv) > 1 else bp.EXTRACOES[ext]), ext)
    casos = mo.ler_artefato(R, "perfis/U_tipo_retorno/casos.csv", rodada_id=man["rodada_id"], fonte_id=man["fonte_id"])
    passos = carga.steps[["step_ref", "err_msg", "code"]].astype({"step_ref": str})
    t = casos.merge(passos, on="step_ref", how="left")
    ctx = contexto_local(carga)
    t["anterior"] = [ctx.get((ref, -1), {}).get("code") for ref in t.step_ref]

    E = medir(t)
    print(len(E), "erros de texto tratado como dicionário |", E.exec_id.nunique(), "execuções | com o passo anterior:",
          int(E.tem_anterior.sum()), "| erros da unidade:", len(t))
    if len(E):
        print("\nA · de onde veio o texto")
        print(tabela(E, ["origem"], 20))
        print("\nB · como o texto chegou à linha que falhou (só o retorno direto prova que o retorno era texto)")
        print(tabela(E, ["origem", "como_chegou"], 25))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
