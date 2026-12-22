# Fase 1 — passo 3: preparar o classificador

[Checklist](checklist.md) · [Visão geral](visao-geral.md) · [Metodologia](metodologia.md) · [Roadmap](roadmap.md)

**O que se faz neste passo:** pegar o classificador que **já existe** na análise do trace, dizer qual é o alvo de cada par e conferir que ele rotula as execuções novas. Não se constrói um classificador.

**O que este documento é:** a regra que vale para qualquer par. Memórias, agentes e números citados são **exemplos**, da unidade sandbox.

**Pronto quando:** o script que rotula roda num teste, com execuções gravadas como as do experimento (com e sem o erro), e dá o rótulo certo; o que aparecer de errado é corrigido **antes** do experimento; a versão do código está anotada.

## Resumo

O classificador é um **script novo que usa a taxonomia existente**, sem copiá-la nem alterá-la. Ele lê o trace, classifica cada erro e consulta o catálogo `memorias.json`. A execução é **"sim"** se algum passo errou, o erro é da unidade da memória, o nome do erro está nos nomes dela e o agente está no escopo. Conta também os **outros erros**, da mesma unidade e de outras, para não confundir erro evitado com erro trocado. Junta cada execução ao seu **braço** e avisa as que ficaram **sem trace**. Antes do experimento, roda num **teste** com execuções com e sem o erro, e o que aparecer é corrigido.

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

**Decidido em 07/12/2026:** o alvo sai do catálogo.

⚠️ **Falta escrever:** a comparação entre o erro classificado e o catálogo ainda não existe no repositório (só foi testada à parte). Ela faz parte do [script que rotula](#o-script-que-rotula-a-escrever).

## Os outros erros (regra ampla)

É a **segunda contagem**: além do alvo, contam-se os **outros erros da mesma unidade** e **qualquer outro erro**.

| Contagem | Pergunta |
|---|---|
| alvo | o erro que a memória descreve aconteceu? |
| regra ampla | apareceu **algum outro** erro no lugar? |

*Exemplo (números inventados), em 100 execuções, cada uma com no máximo um erro:*

| | Sem memória | Com memória |
|---|---:|---:|
| erro-alvo | 40 | 10 |
| outros erros | 5 | 33 |
| **total com erro** | **45** | **43** |

Contando só o alvo, parece ótimo: caiu de 40 para 10. Contando os outros, quase nada melhorou: o agente **trocou um erro por outro**. O alvo mede a eficácia; a regra ampla confere se a melhora é real.

Ela serve principalmente contra a terceira das quatro formas de o rótulo enganar:

| Falha | Efeito |
|---|---|
| deixa passar um erro que existe | conta de menos |
| marca o que não é o erro | conta de mais |
| a memória muda a forma do erro | **queda falsa**: o erro migrou |
| a execução quebra antes do ponto onde o erro aconteceria | parece que a memória funcionou |

## O script que rotula (a escrever)

O comando do pipeline (`executar.py analisar`) **não serve**: foi feito para minerar a extração da base 3 e recusa o trace completo. Usa-se um **script próprio do experimento**, que importa as funções existentes, sem copiá-las nem alterá-las.

**O que entra**

| Entrada | Conteúdo |
|---|---|
| trace das execuções | `cod_idef_exeo`, `cod_idef_aget`, `cod_idef_stat_exeo_aget`, `dat_hor_inio_exeo`, `anomesdia`, `txt_etap_memo` |
| tabela das execuções, gravada na hora de rodar | id da execução, par, braço, entrada, repetição |
| catálogo de memórias | nomes e escopo de cada memória |

**O que faz**

1. Lê o trace e classifica os passos com erro, com as funções que já existem.
2. Marca em cada execução o **alvo** (pelo catálogo) e a **regra ampla**.
3. Junta com a tabela das execuções.
4. Confere que **toda execução da tabela tem trace**. A função que separa os passos pula em silêncio uma linha sem memória ou ilegível; por isso o total de execuções vem da tabela, não do trace, e as que faltarem são listadas.

**O que sai:** uma linha por execução (par, braço, entrada, repetição, status, alvo, outro erro da unidade, outro erro) e as contagens por braço. **Eficácia e estatística não são dele**: ficam no [passo 8](passo-8-medir.md).

**Onde fica**

```
pocs/experimento-degrau-4/
  medir/        script e testes (versionados)
  execucoes/    traces e tabelas das execuções (fora do git, no ambiente)
```

As pastas ainda não existem; a `execucoes/` entra no `.gitignore` quando for criada.

**Testado (08/12/2026) com trace sintético de 3 execuções:** com as seis colunas acima, a classificação e o alvo pelo catálogo responderam como esperado. Falta conferir com um trace real do experimento.

### Um exemplo (inventado)

Em uma frase: o script recebe o que o agente fez e devolve uma planilha de "errou ou não", separada por braço.

**O que o experimento grava ao rodar** (o trace traz os passos e os erros, mas não sabe qual braço é qual):

| execução | braço | entrada | repetição |
|---|---|---|---:|
| e1 | sem memória | pedido 7 | 1 |
| e2 | com memória | pedido 7 | 1 |
| e3 | sem memória | pedido 7 | 2 |

**O que o script faz**

| Passo | Ação | Código |
|---|---|---|
| 1 | lê o trace e acha os passos com erro | já existe |
| 2 | diz a unidade de cada erro | já existe |
| 3 | compara com o catálogo: é o alvo? | **novo** |
| 4 | cola o braço em cada execução | **novo** |
| 5 | confere se alguma execução sumiu | **novo** |

**O que sai**

| execução | braço | alvo | outro erro da unidade | outro erro |
|---|---|---|---|---|
| e1 | sem memória | **sim** | não | não |
| e2 | com memória | não | não | não |
| e3 | sem memória | sem trace | – | – |

| braço | execuções | com o alvo | sem trace |
|---|---:|---:|---:|
| sem memória | 2 | 1 | 1 |
| com memória | 1 | 0 | 0 |

**Por que conferir se alguma execução sumiu:** se uma execução não gravou os passos, ou gravou ilegível, ela é pulada sem aviso. Contando só pelo trace, a `e3` desapareceria, e o braço sem memória pareceria ter 1 execução, com 100% de erro.

**O que o script não faz:** não calcula eficácia, não diz se a diferença é sorte e não julga a memória (passos 8 e 9).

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

## O que fazer

**Uma vez, para o experimento:**

1. **Escrever o script** que rotula, com testes.
2. Confirmar em que **formato** as execuções do experimento serão gravadas.

**Para cada par:**

3. Escrever o **alvo** (memória, nomes, escopo) e a **regra ampla**.
4. Para unidade sem conferência independente, fazê-la antes (*a unidade sandbox já tem a [sua](../../../analysis/2026-10-trace-law-flow-third/propostas/U_sandbox/conferencia_independente.py)*).
5. **Rodar o script num teste**, com execuções com e sem o erro, e **corrigir** o que aparecer.
6. Anotar a **versão do código** (hash). Os arquivos do pipeline **não são alterados**, só usados.

## O que não é deste passo

| Atividade | Quando |
|---|---|
| comparar a regra com a leitura de dois agentes de leitura (o pesquisador nas discordâncias), e corrigi-la | [piloto](passo-5-piloto.md#o-que-o-piloto-mede) |
| congelar a regra por hash | fim do piloto |
| ver se o erro migrou entre os braços | [medição](passo-8-medir.md) |

## Em aberto ⚠️

([roadmap](roadmap.md#passo-3--classificador))

- o formato das execuções novas (depende do passo 0);
- escrever o script que rotula, com testes.

A conferência do classificador no piloto (quantas execuções, quem lê, acerto mínimo de 90%) foi decidida em 21/12/2026 ([passo 5](passo-5-piloto.md#o-que-o-piloto-mede)).
