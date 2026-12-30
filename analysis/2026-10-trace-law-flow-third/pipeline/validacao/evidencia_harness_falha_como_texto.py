"""A falha da ferramenta entregue como texto é sinal de harness? O que o prompt e a tarefa mandam o agente fazer.

"Sinal de harness" (glossário): erro recorrente, mas quem corrige é o prompt ou a ferramenta. A base 3 não tem o prompt,
então a prova é lida num trace completo (base 1, o padrão; base 2, com `--base2`), em três perguntas:

A. **O prompt avisa?** Por papel que teve a falha, em cada versão do prompt: lista os códigos de assunto que a ferramenta
   aceita? Diz que a falha volta como texto? O contrato se contradiz (declara um tipo e descreve outro)?
B. **O agente seguiu o que lhe deram?** Em cada recusa, o valor recusado veio de onde: o texto do usuário, uma
   contradição do contrato, ou o próprio agente.
C. **Dava para ver a falha?** Em quantos passos o código quebrou ao abrir a frase, e em quantos ela só foi impressa? Nos que
   quebraram, a chamada e o uso estão no mesmo passo?

Leitura da B, fixada em 30/12/2026, DEPOIS de ler à mão os casos da base 1 e ANTES de rodar na base 2: 70% ou mais das
recusas vindas do usuário ou do contrato → INDUZIDO; menos de 40% → DO AGENTE; entre os dois, MISTO; menos de 10 recusas
→ POUCOS CASOS (o número sai, sem veredito). Na base 1 a leitura é descrição, não teste.

Limites: a contradição é ligada à recusa pelo par de tipos (esperado, recebido) e pela ferramenta chamada no passo, sem
provar que foi aquele argumento; o código só é lido quando é texto fixo no argumento com "assunto" no nome.

Não grava nada. Imprime só contagens, meses e nomes (de papel e ferramenta). Uso, da raiz:
    uv run python analysis/2026-10-trace-law-flow-third/pipeline/validacao/evidencia_harness_falha_como_texto.py
    uv run python analysis/2026-10-trace-law-flow-third/pipeline/validacao/evidencia_harness_falha_como_texto.py --base2
"""
import argparse
import json
from pathlib import Path
import re
import sys
import warnings

import pandas as pd

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import classificar_valor_tratado_como_dict as cv  # noqa: E402
import contar_evidencia_memoria_harness as ev  # noqa: E402
import investigar_falha_da_ferramenta as fx  # noqa: E402

ANALYSIS = AQUI.parents[2]
MINIMO = 10
USUARIO, CONTRATO = "o usuário escreveu assim", "o contrato se contradiz"
AGENTE, SEM_LER = "o agente escreveu por conta própria", "não deu para ler"
INDUZIDO = (USUARIO, CONTRATO)
ASSUNTO, VALIDACAO, OUTRA = "assunto não previsto", "argumento recusado na validação", "outro motivo"

FRASE = re.compile(r"Error calling tool \\*'(\w+)\\*'\s*:?\s*([^\n]*)|(Input validation error:[^\n]*)")
AVISA = re.compile(r"Error calling|Input validation|(?:em caso de|se houver|quando houver) (?:erro|falha)[^.\n]{0,60}"
                   r"(?:texto|string|mensagem)|(?:erro|falha)[^.\n]{0,40}(?:volta|retorna)[^.\n]{0,20}(?:texto|string)", re.I)


def assinatura(prompt, ferramenta):
    """({argumento: tipo declarado}, o texto da docstring) da ferramenta no prompt; None se ela não está lá."""
    m = re.search(rf"def {re.escape(ferramenta)}\((.*?)\)\s*->[^\n]*\n(.*?\"\"\".*?\"\"\")", prompt or "", re.S)
    return (dict(re.findall(r"(\w+)\s*:\s*(\w+)", m.group(1))), m.group(2)) if m else None


def contradicoes(prompt, ferramenta):
    """Pares (tipo esperado, tipo recebido) que o próprio contrato provoca: declara um tipo e descreve outro."""
    a = assinatura(prompt, ferramenta)
    if not a:
        return set()
    tipos, doc = a
    descritos = {}
    for nome, texto in re.findall(r"^[ \t]*(\w+):[ \t]*(\S.*)$", doc, re.M):
        if "see tool description" not in texto:
            descritos.setdefault(nome, texto)
    pares = set()
    for nome, texto in descritos.items():
        # um nome descrito que a assinatura não tem vale para o argumento cujo nome o contém (evidencias → informacoes_evidencias)
        alvo = nome if nome in tipos else next((t for t in tipos if nome in t and t not in descritos), None)
        tipo = tipos.get(alvo)
        lista, dicionario = bool(re.match(r"lista\b", texto, re.I)), bool(re.search(r"(?<!\[)\{\s*\"", texto))
        if tipo == "string" and re.search(r"\bmand[ea]r?\b[^.\n]{0,12}\bNone\b", texto):
            pares.add(("string", "None"))
        if tipo == "string" and dicionario and not lista:
            pares.add(("string", "dicionário"))
        if tipo in ("string", "object") and lista:
            pares.add((tipo, "lista"))
    return pares


def texto_do_usuario(mensagens):
    """O que veio do usuário na 1ª entrada do modelo: sem o prompt de sistema e sem o plano, que é do próprio agente."""
    partes = []
    for m in mensagens or []:
        if isinstance(m, dict) and m.get("role") == "user":
            c = m.get("content")
            partes.append(c if isinstance(c, str) else "\n".join(str(x.get("text") or "") for x in c or [] if isinstance(x, dict)))
    return "\n".join(partes)


def falha(mensagem, observacao):
    """(ferramenta, motivo, frase, o step quebrou nela?) da frase de erro que o passo recebeu; None se não houver."""
    for texto, quebrou in ((str(mensagem or "").split("due to:", 1)[-1] if "due to:" in str(mensagem or "") else "", True),
                           (str(observacao or ""), False)):
        m = FRASE.search(texto)
        if m:
            frase = m.group(3) or m.group(2)
            motivo = VALIDACAO if m.group(3) else ASSUNTO if re.search(r"assunto n.{1,3}o previsto", frase, re.I) else OUTRA
            return m.group(1), motivo, frase, quebrou
    return None


def de_onde_veio(ferramenta, motivo, frase, codigos, prompt, usuario):
    if motivo == ASSUNTO:
        recusados = fx.codigos_passados(ferramenta, codigos) - fx.aceitos(frase)
        if not recusados:
            return SEM_LER
        return USUARIO if any(re.search(rf"(?<![\w-]){re.escape(r)}(?![\w-])", usuario) for r in recusados) else AGENTE
    par = re.match(r"esperava (\w+), veio (.+)", cv.motivo_do_recusado(frase))
    if not par:
        return SEM_LER
    chamadas = set(re.findall(r"\b(\w+)\s*\(", codigos[-1]))
    return CONTRATO if any(par.groups() in contradicoes(prompt, f) for f in chamadas) else AGENTE


def medir(sequencias):
    """sequencias: (exec_id, papel, mes, prompt, usuário, [(código, mensagem de erro, observação)]) por chamada do papel."""
    linhas = []
    for exec_id, papel, mes, prompt, usuario, passos in sequencias:
        codigos = [""]
        for codigo, mensagem, observacao in passos:
            codigos.append(ev.texto(codigo))
            f = falha(mensagem, observacao)
            if f:
                ferramenta, motivo, frase, quebrou = f
                linhas.append({
                    "exec_id": exec_id, "role": papel, "mes": mes, "motivo": motivo, "abriu_a_frase": quebrou,
                    "no_mesmo_passo": ev.chama(codigos[-1], [ferramenta]) if ferramenta else None,
                    "origem": None if motivo == OUTRA else
                    de_onde_veio(ferramenta, motivo, frase, codigos[-2:], prompt, usuario)})
    return pd.DataFrame(linhas, columns=["exec_id", "role", "mes", "motivo", "abriu_a_frase", "no_mesmo_passo", "origem"])


def prompts(sequencias, papeis, codigos_aceitos):
    """Por papel e versão do prompt: o que ele diz."""
    versoes = {}
    for exec_id, papel, mes, prompt, _, _ in sequencias:
        if papel in papeis and prompt:
            v = versoes.setdefault((papel, prompt), {"execs": set(), "meses": set()})
            v["execs"].add(exec_id)
            v["meses"].add(mes)
    linhas = []
    for (papel, prompt), v in versoes.items():
        nomes = re.findall(r"^\s*def (\w+)\(", prompt, re.M)
        linhas.append({"papel": papel, "de": min(v["meses"]), "ate": max(v["meses"]), "execs": len(v["execs"]),
                       "ferramentas": len(set(nomes)), "com_contradicao": sum(bool(contradicoes(prompt, n)) for n in set(nomes)),
                       "codigos_listados": sum(bool(re.search(rf"(?<![\w-]){re.escape(c)}(?![\w-])", prompt)) for c in codigos_aceitos)
                       if any("assunto" in t for n in set(nomes) for t in (assinatura(prompt, n) or ({}, ""))[0]) else "—",
                       "avisa_falha_em_texto": "sim" if AVISA.search(prompt) else "não"})
    return pd.DataFrame(linhas).sort_values(["papel", "de", "ate"]) if linhas else pd.DataFrame()


def veredito(F):
    E = F[F["origem"].notna()]
    n = len(E)
    if n < MINIMO:
        return "POUCOS CASOS", f"{int(E['origem'].isin(INDUZIDO).sum())} de {n} recusas vieram do usuário ou do contrato"
    parte = E["origem"].isin(INDUZIDO).mean()
    return ("INDUZIDO" if parte >= 0.70 else "DO AGENTE" if parte < 0.40 else "MISTO",
            f"{int(E['origem'].isin(INDUZIDO).sum())} de {n} recusas vieram do usuário ou do contrato ({parte:.0%}; limites 70% e 40%)")


def ler(bp):
    """As sequências de passos de cada chamada de papel, do trace completo."""
    for r in bp.carregar_trace().itertuples():
        memoria = r.txt_etap_memo
        try:
            memoria = json.loads(memoria) if isinstance(memoria, str) else memoria
        except ValueError:
            continue
        for papel, passos in (memoria or {}).items() if isinstance(memoria, dict) else ():
            passos = [p for p in passos or [] if isinstance(p, dict)] if isinstance(passos, list) else []
            prompt = next((str(p["system_prompt"]) for p in passos if p.get("system_prompt")), "")
            acoes = [p for p in passos if p.get("step_number") is not None and ("code_action" in p or "error" in p)]
            entrada = next((p["model_input_messages"] for p in acoes if p.get("model_input_messages")), None)
            if not prompt and isinstance(entrada, list):
                prompt = "\n".join(str(x.get("text") or "") for m in entrada if isinstance(m, dict) and m.get("role") == "system"
                                   for x in (m.get("content") if isinstance(m.get("content"), list) else [{"text": m.get("content")}])
                                   if isinstance(x, dict))
            yield (r.cod_idef_exeo, papel, str(r.dat_hor_inio_exeo)[:7], prompt, texto_do_usuario(entrada),
                   [(p.get("code_action"), (p.get("error") or {}).get("message") if isinstance(p.get("error"), dict)
                     else p.get("error"), p.get("observations")) for p in acoes])


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--base2", action="store_true", help="o trace completo da base 2 (o TRACE do pipeline dela)")
    a = p.parse_args(argv)
    for fluxo in (sys.stdout, sys.stderr):
        if hasattr(fluxo, "reconfigure"):
            fluxo.reconfigure(encoding="utf-8", errors="replace")
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    sys.path[:0] = [str(ANALYSIS / ("2026-09-trace-law-flow-second" if a.base2 else "2026-09-trace-law-flow") / "pipeline"),
                    str(ANALYSIS)]
    import base_pipeline as bp
    S = list(ler(bp))
    F = medir(S)
    aceitos = set()
    for *_, passos in S:
        for _, mensagem, observacao in passos:
            f = falha(mensagem, observacao)
            if f and f[1] == ASSUNTO:
                aceitos |= fx.aceitos(f[2])

    print("FALHA ENTREGUE COMO TEXTO · versão 1 ·", "base 2" if a.base2 else "base 1")
    print("passos com a frase de erro:", len(F), "| execuções:", F.exec_id.nunique(), "| papéis:", F.role.nunique())
    if not len(F):
        return 0
    pd.set_option("display.width", 200)
    T = prompts(S, set(F.role), aceitos)
    print(f"\nA · o que o prompt diz, nos papéis que tiveram a falha ({len(aceitos)} códigos de assunto aceitos, lidos nas recusas)")
    sem = int((T["avisa_falha_em_texto"] == "não").sum()) if len(T) else 0
    print(f"versões do prompt que NÃO avisam que a falha volta como texto: {sem} de {len(T)}")
    alvo = T[T["codigos_listados"] != "—"] if len(T) else T
    print(alvo.to_string(index=False) if len(alvo) else "(nenhum papel com argumento de assunto)")
    leitura, numeros = veredito(F)
    print(f"\nB · o agente seguiu o que lhe deram? {leitura}\n   {numeros}")
    E = F[F["origem"].notna()]
    if len(E):
        print(pd.crosstab([E["role"], E["motivo"]], E["origem"]).to_string())
    print("\nC · dava para ver a falha?")
    print("quebrou ao abrir a frase:", int(F["abriu_a_frase"].sum()), "| só a imprimiu, sem quebrar nela:", int((~F["abriu_a_frase"].astype(bool)).sum()))
    N = F[F["abriu_a_frase"] & F["no_mesmo_passo"].notna()]
    print("dos que quebraram e nomeiam a ferramenta, chamada e uso no mesmo passo:", int(N["no_mesmo_passo"].astype(bool).sum()), "de", len(N))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
