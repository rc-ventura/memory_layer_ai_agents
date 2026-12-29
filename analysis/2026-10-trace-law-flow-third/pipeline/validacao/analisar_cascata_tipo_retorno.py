"""Base 3: a cascata das ferramentas. Se o agente converte cada retorno, que erro ainda vem no passo seguinte?

Pergunta (Rafael, 09/12/2026): quando o agente trata o retorno como dicionário (o grupo de 1401), a memória "converta cada
retorno com json.loads" resolve? Ou o passo seguinte tropeça em outra ferramenta, em outro erro, sem relação com a
conversão? Para os erros do grupo, lê o passo seguinte (e o depois dele) e mede:

A. o que o agente faz com as ferramentas do grupo no passo seguinte: converte TODAS, ALGUMAS ou NENHUMA; e se, em cada
   caso, o passo seguinte erra. Limites fixados antes de rodar, sobre quem converte todas: sem erro em 75% ou mais →
   converter tudo BASTA; sem erro em menos de 50% → mesmo convertendo tudo sobra outro erro, a lição é INSUFICIENTE;
   entre os dois, PARCIAL.
B. dos erros do passo seguinte, a família: "da conversão" (texto tratado como dicionário, ou `json.loads` falhando, em
   retorno de ferramenta do grupo) ou outra (chave/índice, argumento, nome ou sintaxe, ferramenta ou plataforma, outra).
   70% ou mais da conversão → UMA LIÇÃO GERAL serve; menos de 40% → a maior parte é de outra natureza, pede lições POR
   FERRAMENTA; entre os dois, lição geral MAIS notas por ferramenta.
C. os erros que NÃO são da conversão se concentram? Se duas ferramentas somam 50% ou mais deles → há lição específica
   dessas duas; senão, ESPALHADOS.

Acrescentei uma guarda que não estava nos limites: com menos de 30 casos no grupo medido, a resposta é SEM RESPOSTA (a
mesma guarda do script de recuperação). Fica fora da família "da conversão", e é impressa à parte: o `json` sem import
ou recusado e o texto-como-dicionário de origem fora do grupo ou sem origem.

Versão 2 (22/12/2026), perguntas e limites iguais. Na versão 1, 167 falhas de `json.loads` ficaram sem ligação com as seis
ferramentas. Agora: (1) segue as funções auxiliares escritas pelo agente (a que converte o parâmetro, a que chama a
ferramenta, a que a recebe como parâmetro), definidas nos passos visíveis; (2) a tabela D conta por que a origem se perdeu
nas que sobram. Os vereditos das duas versões saem lado a lado.

Limites: a leitura é do código, sem executar ("converte" é análise estática); só olha o passo seguinte (A e B) e o depois
dele (só a coluna "erra em até 2 passos"); a família é decidida pela mensagem do Python (os nomes de classe da exceção
das que caem em "outra" são impressos para ajustar as regras). Imprime só contagens, nomes de ferramenta, de família e de
classe de exceção; o código e o texto de erro do agente não saem do ambiente. Não grava nada. Uso, da raiz:
    uv run python analysis/2026-10-trace-law-flow-third/pipeline/validacao/analisar_cascata_tipo_retorno.py
"""
import argparse
import ast
from collections import Counter
import json
from pathlib import Path
import re
import sys
import warnings

import pandas as pd

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import analisar_recuperacao_json as ar  # noqa: E402
import contar_evidencia_memoria_harness as ev  # noqa: E402
import contar_origem_texto_como_dict as co  # noqa: E402
import validar_hipotese_tipo_retorno as vh  # noqa: E402

P = AQUI.parent
ANALYSIS = P.parents[1]
MINIMO = 30

TODAS, ALGUMAS, NENHUMA, SEM_GRUPO = ("converte todas", "converte algumas", "não converte",
                                      "sem ferramenta do grupo no passo")
CATEGORIAS = (TODAS, ALGUMAS, NENHUMA, SEM_GRUPO)

F_TEXTO = "texto tratado como dicionário (ferramenta do grupo)"
F_LOADS = "json.loads falha (retorno de ferramenta do grupo)"
DA_CONVERSAO = (F_TEXTO, F_LOADS)
F_TEXTO_FORA = "texto como dicionário, origem fora do grupo ou sem origem"
F_LOADS_FORA = "json.loads falha, origem fora do grupo ou sem origem"
F_JSON = "json sem import ou import recusado"
F_CHAVE = "chave ou índice que não existe"
F_ARGUMENTO = "argumento errado na chamada da ferramenta"
F_NOME = "nome não definido, sintaxe ou ação proibida"
F_FERRAMENTA = "erro da própria ferramenta ou da plataforma"
F_OUTRO = "outro"
FAMILIAS = (F_TEXTO, F_LOADS, F_JSON, F_TEXTO_FORA, F_LOADS_FORA, F_CHAVE, F_ARGUMENTO, F_NOME, F_FERRAMENTA, F_OUTRO)

SEM_FERRAMENTA, SEM_LINHA = "(sem ferramenta na linha)", "(mensagem sem a linha)"
ARGUMENTO = re.compile(r"unexpected keyword argument|required (positional )?arguments?|positional arguments? but|"
                       r"Field required|Input should be|validation error|got multiple values")
NOME = re.compile(r"is not defined|SyntaxError|Code parsing failed|is not allowed|Forbidden|InterpreterError: Import|"
                  r"Authorized imports")
FERRAMENTA = re.compile(r"Error (?:calling|when executing) tool|RecoverableToolError|Invalid structured content|"
                        r"timed? ?out|rate limit|\b429\b|\b50[0-4]\b|ConnectionError|ToolError|tempo esgotado", re.I)
CHAVE = re.compile(r"\bKeyError\b|\bIndexError\b|list index out of range")
NOME_NA_MENSAGEM = re.compile(r"(?:Error calling tool|Error when executing tool)\s+'?(\w+)'?")
CLASSE = re.compile(r"due to:\s*(\w+)")
CONVERSAO = re.compile(r"json\.loads|literal_eval|\bloads\(")


def _efeito(funcao, grupo):
    """O que a função auxiliar devolve: (converte?, "parametro" | "chama_parametro" | "ferramenta", nome); None se nada."""
    params = [a.arg for a in funcao.args.posonlyargs + funcao.args.args + funcao.args.kwonlyargs]
    env = {p: ("@" + p, ()) for p in params}
    corpo = "\n".join(ast.unparse(x) for x in funcao.body if not isinstance(x, ast.Return))
    co.atribuir(corpo, env, set())
    nos = [n for x in funcao.body for n in ast.walk(x)]
    lidos = [n.args[0] for n in nos if isinstance(n, ast.Call) and n.args and (
        getattr(n.func, "attr", None) in ("loads", "literal_eval") or getattr(n.func, "id", None) == "loads")]
    devolvidos = [n.value for n in nos if isinstance(n, ast.Return) and n.value is not None]
    for converte, valores in ((True, lidos), (False, devolvidos)):
        for v in valores:
            de = co.origem(v, env, set())[0]
            if de in grupo:
                return converte, "ferramenta", de
            if de in params:
                return converte, "chama_parametro", de
            if de.startswith("@"):
                return converte, "parametro", de[1:]
    return None


class _Auxiliares(ast.NodeTransformer):
    """Troca a chamada de uma função auxiliar pelo que ela faz: `ler(r)` vira `json.loads(r)`."""

    def __init__(self, funcoes, grupo):
        self.grupo = set(grupo)
        self.params = {n: [a.arg for a in f.args.posonlyargs + f.args.args + f.args.kwonlyargs] for n, f in funcoes.items()}
        self.efeitos = {n: e for n, f in funcoes.items() if n not in self.grupo and (e := _efeito(f, self.grupo))}

    def visit_Call(self, no):
        self.generic_visit(no)
        nome = getattr(no.func, "id", None)
        if nome not in self.efeitos:
            return no
        converte, como, alvo = self.efeitos[nome]
        if como == "ferramenta":
            valor = ast.Call(ast.Name(alvo, ast.Load()), [], [])
        else:
            i = self.params[nome].index(alvo)
            valor = no.args[i] if i < len(no.args) else next((k.value for k in no.keywords if k.arg == alvo), None)
            if valor is None or isinstance(valor, ast.Starred):
                return no
            if como == "chama_parametro":
                if getattr(valor, "id", None) not in self.grupo:
                    return no
                valor = ast.Call(valor, [], [])
        if converte:
            valor = ast.Call(ast.Attribute(ast.Name("json", ast.Load()), "loads", ast.Load()), [valor], [])
        return valor


def seguir_auxiliares(codigos, msg, grupo):
    """(códigos, mensagem) com as chamadas das funções auxiliares trocadas; iguais aos de entrada se não houver nenhuma."""
    arvores = [co.le(c) for c in codigos]
    funcoes = {n.name: n for a in arvores if a for n in ast.walk(a) if isinstance(n, ast.FunctionDef)}
    troca = _Auxiliares(funcoes, grupo)
    if not troca.efeitos:
        return codigos, msg
    novos = [ast.unparse(troca.visit(a)) if a else c for a, c in zip(arvores, codigos)]
    achou = co.LINHA.search(msg)
    linha = co.le(achou.group(1).strip()) if achou else None
    if linha is not None:
        msg = msg[:achou.start(1)] + ast.unparse(troca.visit(linha)) + msg[achou.end(1):]
    return novos, msg


def motivo_sem_origem(msg, anteriores, codigo):
    """Por que a falha de `json.loads` não foi ligada a uma ferramenta do grupo."""
    a = vh.ambiente(anteriores, codigo, msg)
    if not a:
        return "a mensagem não traz a linha"
    if co.le(a[0]) is None:
        return "a linha não se lê"
    o = sorted(vh.origens_do_loads(anteriores, codigo, msg))
    if not o:
        return "a linha não tem json.loads"
    # o nome não é impresso: pode ser de função escrita pelo agente
    return " + ".join(sorted({x if x.startswith("(") else "chamada de fora do grupo" for x in o}))


def convertidas(anteriores, codigo, grupo):
    """As ferramentas do grupo cujo valor o código passa por `json.loads` ou `literal_eval`."""
    arvore = co.le(codigo)
    if arvore is None:
        return set()
    fora = co.nao_ferramentas([*anteriores, codigo])
    env = {}
    for c in anteriores:
        co.atribuir(c, env, fora)
    co.atribuir(codigo, env, fora)
    achadas = set()
    for n in ast.walk(arvore):
        if isinstance(n, ast.Call) and n.args and (getattr(n.func, "attr", None) in ("loads", "literal_eval")
                                                   or getattr(n.func, "id", None) == "loads"):
            achadas.add(co.origem(n.args[0], env, fora)[0])
    return achadas & set(grupo)


def categoria(anteriores, codigo, grupo):
    """O que o passo faz com as ferramentas do grupo: as que chama (ou cujo retorno converte) e as que converte."""
    chamadas = set(ar.chamadas(codigo, set(grupo)))
    convertidas_ = convertidas(anteriores, codigo, grupo)
    alvo = chamadas | convertidas_
    if not alvo:
        return SEM_GRUPO
    if alvo <= convertidas_:
        return TODAS
    return ALGUMAS if convertidas_ else NENHUMA


def familia(msg, anteriores, codigo_erro, codigo, grupo):
    """A família do erro do passo seguinte (msg não vazia)."""
    contexto = [*anteriores, codigo_erro]
    if co.forma(msg):
        o = vh.origens_do_acesso(contexto, codigo, msg)
        return F_TEXTO if o and o <= set(grupo) else F_TEXTO_FORA
    if "JSONDecodeError" in msg:
        return F_LOADS if vh.origens_do_loads(contexto, codigo, msg) & set(grupo) else F_LOADS_FORA
    if ev.tipo_do_seguinte(msg, lambda m: "") in ("json usado sem import", "import do json recusado"):
        return F_JSON
    if ARGUMENTO.search(msg):
        return F_ARGUMENTO
    if NOME.search(msg):
        return F_NOME
    if FERRAMENTA.search(msg):
        return F_FERRAMENTA
    if CHAVE.search(msg):
        return F_CHAVE
    return F_OUTRO


def ferramenta_do_erro(msg, anteriores, codigo_erro, codigo):
    """Em que ferramenta o erro aconteceu: a da mensagem, senão a chamada (ou o valor) na linha que falhou."""
    achou = NOME_NA_MENSAGEM.search(msg)
    if achou:
        return achou.group(1)
    a = vh.ambiente([*anteriores, codigo_erro], codigo, msg)
    if not a:
        return SEM_LINHA
    trecho, env, fora = a
    arvore = co.le(trecho)
    if arvore is None:
        return SEM_FERRAMENTA
    for n in ast.walk(arvore):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id not in fora:
            return n.func.id
    for n in ast.walk(arvore):
        if isinstance(n, ast.Name) and not env.get(n.id, ("(",))[0].startswith("("):
            return env[n.id][0]
    return SEM_FERRAMENTA


def na_linha_da_conversao(msg):
    achou = co.LINHA.search(msg)
    return bool(achou and CONVERSAO.search(achou.group(1)))


def medir(t, grupo, seguir=True):
    """t: um erro da unidade por linha (exec_id, role, err_msg, code, anterior, seguinte_code, seguinte_err,
    seguinte2_err, tem_seguinte). Uma linha por erro do grupo."""
    linhas = []
    for e in t.itertuples():
        msg, codigo, anterior = ev.texto(e.err_msg), ev.texto(e.code), ev.texto(e.anterior)
        if not ev.do_grupo([anterior], codigo, msg, grupo):
            continue
        seguinte, erro, erro2 = ev.texto(e.seguinte_code), ev.texto(e.seguinte_err), ev.texto(e.seguinte2_err)
        tem = bool(e.tem_seguinte)
        linha = {"exec_id": e.exec_id, "role": str(e.role), "tem_seguinte": tem, "categoria": None,
                 "erra": bool(erro), "erra_em_2": bool(erro or erro2), "familia": None, "ferramenta": None,
                 "na_linha_da_conversao": False, "classe": None, "motivo": None}
        if seguir:
            (anterior, codigo, seguinte), erro = seguir_auxiliares([anterior, codigo, seguinte], erro, grupo)
        if tem:
            linha["categoria"] = categoria([anterior], seguinte, grupo) if seguinte else SEM_GRUPO
        if tem and erro:
            linha["familia"] = familia(erro, [anterior], codigo, seguinte, grupo)
            linha["ferramenta"] = ferramenta_do_erro(erro, [anterior], codigo, seguinte)
            linha["na_linha_da_conversao"] = na_linha_da_conversao(erro)
            if linha["familia"] == F_LOADS_FORA:
                linha["motivo"] = motivo_sem_origem(erro, [anterior, codigo], seguinte)
            achou = CLASSE.search(erro)
            linha["classe"] = achou.group(1) if achou else "(sem classe na mensagem)"
        linhas.append(linha)
    return pd.DataFrame(linhas, columns=["exec_id", "role", "tem_seguinte", "categoria", "erra", "erra_em_2", "familia",
                                         "ferramenta", "na_linha_da_conversao", "classe", "motivo"])


def veredito_a(F):
    todas = F[F["categoria"] == TODAS]
    n = len(todas)
    if n < MINIMO:
        return "SEM RESPOSTA", f"só {n} casos convertem todas (mínimo {MINIMO})"
    sem_erro = 1 - todas["erra"].mean()
    leitura = "BASTA" if sem_erro >= 0.75 else ("INSUFICIENTE" if sem_erro < 0.50 else "PARCIAL")
    return leitura, f"{n} casos convertem todas; {sem_erro:.0%} passam sem erro no seguinte (limites 75% e 50%)"


def veredito_b(F):
    E = F[F["familia"].notna()]
    n = len(E)
    if n < MINIMO:
        return "SEM RESPOSTA", f"só {n} erros no passo seguinte (mínimo {MINIMO})"
    parte = E["familia"].isin(DA_CONVERSAO).mean()
    leitura = ("UMA LIÇÃO GERAL SERVE" if parte >= 0.70 else
               "OUTRA NATUREZA: LIÇÕES POR FERRAMENTA" if parte < 0.40 else "LIÇÃO GERAL MAIS NOTAS POR FERRAMENTA")
    return leitura, f"{parte:.0%} dos {n} erros do passo seguinte são da conversão (limites 70% e 40%)"


def veredito_c(F):
    E = F[F["familia"].notna() & ~F["familia"].isin(DA_CONVERSAO)]
    n = len(E)
    if n < MINIMO:
        return "SEM RESPOSTA", f"só {n} erros que não são da conversão (mínimo {MINIMO})"
    nomes = E[~E["ferramenta"].isin([SEM_FERRAMENTA, SEM_LINHA])]["ferramenta"].value_counts()
    dois = nomes.head(2)
    parte = dois.sum() / n
    if parte >= 0.50:
        return "CONCENTRAM", f"{' e '.join(dois.index)} somam {parte:.0%} dos {n} erros que não são da conversão (limite 50%)"
    return "ESPALHADOS", f"as duas ferramentas mais frequentes somam {parte:.0%} dos {n} erros (limite 50%)"


def tabela_a(F):
    com = F[F["tem_seguinte"]]
    linhas = []
    for c in CATEGORIAS:
        g = com[com["categoria"] == c]
        if len(g):
            linhas.append((c, len(g), f"{1 - g['erra'].mean():.0%}", f"{1 - g['erra_em_2'].mean():.0%}"))
    return pd.DataFrame(linhas, columns=["no passo seguinte o agente", "casos", "sem erro no seguinte",
                                         "sem erro em até 2 passos"]).to_string(index=False)


def tabela_b(F):
    def conta(E):
        c = E["familia"].value_counts()
        return [int(c.get(f, 0)) for f in FAMILIAS]
    E = F[F["familia"].notna()]
    todas = E[E["categoria"] == TODAS]
    t = pd.DataFrame({"família do erro": FAMILIAS, "todos": conta(E), "só quem converte todas": conta(todas)})
    t["% de todos"] = [f"{q / len(E):.0%}" if len(E) else "—" for q in t["todos"]]
    t["% dos que convertem todas"] = [f"{q / len(todas):.0%}" if len(todas) else "—" for q in t["só quem converte todas"]]
    return t[t["todos"] > 0].to_string(index=False)


def tabela_c(F, n=10):
    E = F[F["familia"].notna() & ~F["familia"].isin(DA_CONVERSAO)]
    if not len(E):
        return "(nenhum)"
    m = pd.crosstab(E["ferramenta"], E["familia"])
    m["total"] = m.sum(axis=1)
    m["na linha da conversão"] = E.groupby("ferramenta")["na_linha_da_conversao"].sum()
    m = m.sort_values("total", ascending=False)
    return f"{m.head(n).to_string()}\nlinhas mostradas: {min(n, len(m))} de {len(m)}"


def tabela_d(F):
    E = F[F["familia"] == F_LOADS_FORA]
    return pd.crosstab(E["motivo"], E["categoria"], margins=True, margins_name="total").to_string() if len(E) else "(nenhum)"


def classes_do_outro(F, n=12):
    c = Counter(F[F["familia"] == F_OUTRO]["classe"])
    return ", ".join(f"{k}: {q}" for k, q in c.most_common(n)) or "(nenhuma)"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--rodada", type=Path, default=P / "resultados" / "observada_dbd40c0f4d3604b1")
    p.add_argument("--fonte", type=Path, help="o parquet da base 3 (padrão: o do pipeline)")
    p.add_argument("--ferramentas", help="outras ferramentas no lugar do grupo, separadas por vírgula")
    a = p.parse_args(argv)
    for fluxo in (sys.stdout, sys.stderr):
        if hasattr(fluxo, "reconfigure"):
            fluxo.reconfigure(encoding="utf-8", errors="replace")
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    grupo = tuple(a.ferramentas.split(",")) if a.ferramentas else ev.GRUPO

    sys.path[:0] = [str(P), str(ANALYSIS)]
    import base_pipeline as bp
    import mineracao_observada as mo
    from episodios_trace import contexto_local
    R = mo.caminho_io(a.rodada.resolve())
    man = json.loads((R / "manifesto.json").read_text(encoding="utf-8"))
    ext = man.get("extracao") or "v2"
    carga = bp.carregar_carga(a.fonte or Path(bp.EXTRACOES[ext]), ext)
    casos = mo.ler_artefato(R, "perfis/U_tipo_retorno/casos.csv", rodada_id=man["rodada_id"], fonte_id=man["fonte_id"])
    passos = carga.steps[["step_ref", "err_msg", "code", "role"]].astype({"step_ref": str})
    t = casos[["step_ref", "exec_id"]].merge(passos, on="step_ref", how="left")
    ctx = contexto_local(carga)
    antes = [ctx.get((r, -1), {}) for r in t.step_ref]
    depois = [ctx.get((r, 1), {}) for r in t.step_ref]
    depois2 = [ctx.get((r, 2), {}) for r in t.step_ref]
    t["anterior"] = [x.get("code") for x in antes]
    t["seguinte_code"] = [x.get("code") for x in depois]
    t["seguinte_err"] = [x.get("err_msg") for x in depois]
    t["seguinte2_err"] = [x.get("err_msg") for x in depois2]
    t["tem_seguinte"] = [bool(ev.texto(x.get("code")) or ev.texto(x.get("err_msg"))) for x in depois]

    F = medir(t, grupo)
    print("erros do grupo:", len(F), "| com passo seguinte:", int(F.tem_seguinte.sum()), "| execuções:",
          F.exec_id.nunique() if len(F) else 0)
    if not len(F):
        return 0
    V1 = medir(t, grupo, seguir=False)
    for nome, veredito in (("A · converter tudo basta?", veredito_a), ("B · uma lição geral serve?", veredito_b),
                           ("C · os outros erros se concentram?", veredito_c)):
        print(f"\n{nome}")
        for versao, dados in (("versão 1", V1), ("versão 2", F)):
            leitura, numeros = veredito(dados)
            print(f"   {versao}: {leitura} | {numeros}")
    print("\nA · o que o passo seguinte faz com as ferramentas do grupo\n" + tabela_a(F))
    print("\nB · a família do erro no passo seguinte\n" + tabela_b(F))
    print("\nC · ferramenta × família, só os erros que não são da conversão\n" + tabela_c(F))
    print("\nD · json.loads sem ligação com o grupo: por que a origem se perdeu\n" + tabela_d(F))
    print("\nclasses de exceção dentro de 'outro':", classes_do_outro(F))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
