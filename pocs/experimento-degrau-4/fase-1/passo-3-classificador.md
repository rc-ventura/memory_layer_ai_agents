# Fase 1 — passo 3: preparar o classificador

[Checklist](checklist.md) · [Visão geral](visao-geral.md) · [Metodologia](metodologia.md) · [Roadmap](roadmap.md)

**O que se faz neste passo:** pegar o classificador que **já existe** na análise do trace, dizer qual é o alvo de cada par e conferir que ele rotula as execuções novas. Não se constrói um classificador.

**O que este documento é:** a regra que vale para qualquer par. Memórias, agentes e números citados são **exemplos**, da unidade sandbox.

**Pronto quando:** uma execução de teste, gravada como as do experimento, recebe o rótulo certo, e a versão do código está anotada.

## A pergunta: quem diz "errou" ou "não errou"?

Um programa de regras, **sem modelo julgando**: lê os passos da execução e responde sim ou não para o erro-alvo ([erro-alvo por execução](visao-geral.md#L59)). Todas as taxas do experimento saem dessa resposta.

## O que já existe

| Etapa | O que faz | Onde |
|---|---|---|
| ler o trace | reconhece o formato; nos formatos de extração, passa pelo adaptador | [`adaptador_trace.py`](../../../analysis/adaptador_trace.py), [`base_pipeline.py`](../../../analysis/2026-10-trace-law-flow-third/pipeline/base_pipeline.py) |
| classificar | de cada passo com erro, tira a família, a assinatura e a **unidade** | [`base_pipeline.py`](../../../analysis/2026-10-trace-law-flow-third/pipeline/base_pipeline.py) (`classificar_erros`, `montar_unidades`) |
| detalhar a unidade | tira o tipo e o nome envolvido no erro | script específico da unidade (*exemplo:* [`mineracao_U_sandbox.py`](../../../analysis/2026-10-trace-law-flow-third/pipeline/especificas/mineracao_U_sandbox.py#L29)) |

Há dois caminhos de entrada:

| Formato do trace | Caminho | Quem usa |
|---|---|---|
| trace completo (coluna `txt_etap_memo`) | direto no `base_pipeline.py` | base 1 |
| extração de passos | pelo **adaptador**, depois a análise observada | base 3 |

Execuções gravadas em outro formato exigem um adaptador novo.

## Qual é o alvo de cada par: o catálogo de memórias

Cada memória do [catálogo `memorias.json`](../../../analysis/registros/memorias.json) diz que **nomes** ela cobre (`nomes`) e **onde vale** (`scope.role`, `nao_vale_em`). O alvo do par é:

```
o passo errou
  E o erro é da unidade da memória
  E o nome do erro está nos nomes da memória
  E o agente está no escopo da memória
a execução é "sim" se algum passo atende
```

| *Exemplo* | Nomes no catálogo | Onde vale |
|---|---|---|
| `U_sandbox.C` | `json`, `re`, `datetime` | todos os agentes, menos os de `nao_vale_em` |
| `U_sandbox.C.JoogleAnalytics` | `pandas` | só `JoogleAnalytics` |
| `U_sandbox.E` | funções e atributos proibidos listados | todos os agentes |

Quando o par injeta mais de uma memória (`vale_junto_com`), cada uma tem o seu alvo.

**Por que pelo catálogo:** o script de mineração decide se um erro é da memória global ou da memória do agente olhando os dados **da amostra inteira**. Numa amostra pequena, o rótulo muda (ver o teste abaixo). O catálogo é fixo.

⚠️ Esta junção do catálogo com o classificador **ainda não é código do repositório**; foi só testada.

## A regra ampla

Além do alvo, contam-se os **outros erros da mesma unidade** e **qualquer outro erro**. O motivo são as quatro formas de o rótulo enganar:

| Falha | Efeito |
|---|---|
| deixa passar um erro que existe | conta de menos |
| marca o que não é o erro | conta de mais |
| a memória muda a forma do erro | **queda falsa**: o erro migrou |
| a execução quebra antes do ponto onde o erro aconteceria | parece que a memória funcionou |

## O que se conferiu (07/12/2026, base 1, nesta máquina)

Base 1: 999 execuções, 5.781 passos, 498 com erro. Só contagens.

| Conferência | Resultado |
|---|---|
| testes do adaptador e da análise observada | 93 passam |
| trace completo × porta de extração e adaptador | 16 erros da unidade sandbox nos dois |
| rodar duas vezes o trace completo | mesmos rótulos de unidade |
| execução sozinha × dentro da base inteira (as 16 com erro da unidade) | mesma unidade em todas |
| erro de `json` sem import, memória global ou do agente (3 casos) | **muda**: "do agente" na base inteira, "global" com a execução sozinha |
| alvo pelo catálogo (`U_sandbox.C`: 6 erros; `U_sandbox.E`: 5) | igual na base inteira e execução por execução |

A base 1 não tem o erro do `JoogleAnalytics`, então esse alvo não foi testado. Nada foi testado em execuções novas, que ainda não existem.

## O que fazer, para cada par

1. Confirmar em que **formato** as execuções do experimento serão gravadas.
2. Escrever o **alvo** (memória, nomes, escopo) e a **regra ampla**.
3. Rodar numa **execução de teste** e conferir o rótulo.
4. Anotar a **versão do código** (hash). Os arquivos do pipeline **não são alterados**, só usados.
5. Para unidade sem conferência independente, fazê-la antes (*a unidade sandbox já tem a [sua](../../../analysis/2026-10-trace-law-flow-third/propostas/U_sandbox/conferencia_independente.py)*).

## O que não é deste passo

| Atividade | Quando |
|---|---|
| comparar a regra com a leitura de pessoas, e corrigi-la | [piloto](passo-5-piloto.md#L58) |
| congelar a regra por hash | fim do piloto |
| ver se o erro migrou entre os braços | [medição](passo-8-medir.md) |

## Em aberto ⚠️

([roadmap](roadmap.md#passo-3--classificador))

- o formato das execuções novas (depende do passo 0);
- onde fica o código que junta o catálogo ao classificador;
- quem lê as execuções no piloto, quantas, e qual acerto mínimo.
