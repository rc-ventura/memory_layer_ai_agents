# Fase 1 — passo 1: escolher o que testar

[Checklist](checklist.md) · [Visão geral](visao-geral.md) · [Metodologia](metodologia.md) · [Roadmap](roadmap.md)

**O que se faz neste passo:** criar uma ficha para cada **par** (um agente e uma memória, com o erro que ela descreve) e rodar o teste de viabilidade.

**O que este documento é:** a regra que vale para qualquer unidade de erro. Os nomes de agentes, memórias e números que aparecem aqui são **exemplos**, tirados da unidade sandbox; nenhum deles decide o que entra no experimento. As decisões sobre pares concretos ficam nas fichas e no [roadmap](roadmap.md).

**Pronto quando:** cada par tem a ficha preenchida, o resultado do teste anotado, e outra pessoa, lendo a ficha, sabe dizer se uma execução teve o erro.

## 7. Os conceitos: frequência do erro, custo do erro e `e_min`

As três medidas saem do trace histórico, antes de gastar um token com experimento. De dentro do ambiente da base só saem contagens, nomes de papel e meses: nenhum identificador, nenhum texto de caso. Elas servem para **escolher o que testar**. Os números que julgam a memória são medidos de novo no agente de hoje (no piloto), porque modelo e prompt mudam.

### Frequência do erro (`π`)

A pergunta: *se eu pegar uma execução qualquer deste agente, qual a chance de ela ter o erro?*

```
π = execuções do papel com ao menos um erro daquela memória ÷ todas as execuções do papel, no mesmo período
```

- Conta-se **por execução**: três erros na mesma execução contam uma vez.
- O denominador são as execuções **daquele papel**, não a base inteira.
- Anotam-se o período e o intervalo de confiança, e olha-se mês a mês: uma queda recente pode indicar que o erro já sumiu.

Script: [`volumetria_memorias.py`](../../../analysis/2026-10-trace-law-flow-third/pipeline/execucao/volumetria_memorias.py) ([testes](../../../analysis/tests/test_volumetria_memorias.py)).

*Exemplo (unidade sandbox):* no `JoogleAnalytics`, o erro "usar `pandas` sem importar" apareceu em 35% das execuções em julho e agosto (49% em julho, 13% em agosto).

**Unidade ainda não minerada.** A contagem automática por unidade (o radar) serve para apontar onde vale cavar, mas não é medida de erro confirmado: pode ter muito falso positivo. O par fica como **candidato** até a unidade ser minerada.

### Custo do erro (`s`)

A pergunta: *quando o erro acontece, quantos tokens são desperdiçados?* É o que a memória economiza a cada erro evitado.

```
s = tokens do passo em que o erro aconteceu × passos perdidos por erro
```

- Os **tokens do passo** são medidos: usa-se a **mediana** entre os erros, e o p90 vai ao lado para mostrar a cauda.
- Os **passos perdidos** são hipótese enquanto não forem medidos.
- A medida é por passo, e não por execução, porque cada chamada ao modelo tem o seu custo e a perda acontece no passo que errou.

Script: [`volumetria_custo_passo.py`](../../../analysis/2026-10-trace-law-flow-third/pipeline/execucao/volumetria_custo_passo.py) ([testes](../../../analysis/tests/test_volumetria_custo_passo.py); mecânica na [metodologia](metodologia.md#L25)).

### Custo da memória (`c`)

A pergunta: *quanto a memória cobra em cada execução, errando ou não o agente?*

```
c = tamanho da memória em tokens × passos por execução
```

A memória fica no contexto e é contada de novo como entrada em cada chamada. O tamanho é **estimado** pelo texto até ser medido; os passos são a mediana do papel.

### Antes: o que é eficácia

Eficácia é a fração dos erros que a memória evita:

```
eficácia = 1 − (taxa de erro com memória ÷ taxa de erro sem memória)
```

A taxa de erro é a fração das execuções em que o erro apareceu ao menos uma vez.

*Exemplo (números inventados):* erro em 35% das execuções sem memória e em 20% com ela: eficácia de 43%.

A eficácia **não se calcula aqui**: ela é medida no experimento ([passo 8](passo-8-medir.md)). O que se calcula no passo 1 é o `e_min`, a eficácia que a memória **precisaria** ter para se pagar.

### Eficácia mínima (`e_min`): o teste de viabilidade

A pergunta: *a memória se pagaria?*

```
e_min = c / (π · s)
```

`e_min` é a fração dos erros que a memória precisa evitar para empatar. Ela economiza `e · π · s` por execução (`e` é a fração de erros que evita) e custa `c` sempre. Quanto **menor** o `e_min`, melhor. Acima de 100%, nem uma memória perfeita se paga.

Como parte das entradas é hipótese, a conta é feita em **faixa**, do cenário otimista ao pessimista:

| Situação | Resultado |
|---|---|
| até o cenário otimista passa de 100% | **sai** |
| fica abaixo de 100% | **entra**: segue para o piloto |
| a faixa cruza 100% | **entra**, e o piloto decide |
| o erro não aparece no período (`π` = 0) | não se calcula; o agente só pode servir para verificar dano |
| unidade ainda não minerada | **candidato**: falta minerar |

É o **único filtro deste passo** (decisão de 05/12/2026). "Entra" não encerra nada: os passos seguintes ainda verificam se o erro existe hoje e recalculam o `e_min`.

*Dois exemplos (unidade sandbox, só para ilustrar):*

| Par de exemplo | Conta | `e_min` | Leitura |
|---|---|---:|---|
| `JoogleAnalytics`, memória do `pandas` | 360 / (0,35 × 8.065 × 2) | cerca de 6% | basta evitar poucos erros |
| `RoteadorCivel`, memória dos imports | 60 / (0,0048 × 3.477 × 1) | cerca de 360% | não se paga |

Os valores medidos para a unidade sandbox estão no [relatório de volumetria](../04-relatorio-volumetria.md#L100).

## 15. Como preencher a ficha do par

A ficha em branco está no [checklist](checklist.md#a-ficha). Aqui fica a explicação de cada campo, com um par de exemplo da unidade sandbox (`JoogleAnalytics`), só para ilustrar.

### Agente, modelo e versão do prompt

O agente não sai do catálogo de memórias: uma memória global não tem agente (`scope.role` vazio). Escolhe-se o agente em que o erro aparece. O par precisa de três coisas: a memória existe e foi revisada; o erro é daquele agente; e passa no [teste de viabilidade](#eficácia-mínima-e_min-o-teste-de-viabilidade). Anotam-se o modelo e a versão do prompt, no histórico e no dia de rodar.

*Exemplo:* `JoogleAnalytics`; modelo no histórico `gpt-4.1`.

### Memória (texto literal)

No [catálogo `memorias.json`](../../../analysis/registros/memorias.json), procurar o `id`. Usar só memória com `degrau` 3 e copiar o texto de `correction_guidance` sem reescrever, porque a revisão vale para aquele texto. Conferir `vale_junto_com` (precisa ir junto com outra) e `nao_vale_em` (agentes onde não entra).

*Exemplo:* `U_sandbox.C.JoogleAnalytics`, "Importe antes de usar: import pandas as pd.", junto com `U_sandbox.C`, "Importe antes de usar: import json, import re, import datetime."

**No JoogleAnalytics, o experimento de agora (decidido em 21/12/2026):** as duas memórias entram **juntas** no braço com memória, como manda o `vale_junto_com` (decisão de 30/10: a linha que falha usa `pandas` e `json` sem importar nenhum dos dois). O **erro principal é o do `pandas`**: é dele que sai o veredito, num teste só. O erro do `json` é contado nas mesmas execuções, só como informação (ele caiu para 1,4% em agosto e pode ser raro demais hoje para um veredito com entradas sorteadas).

### Erro-alvo

O catálogo diz **qual** é o erro: campos `description` e `nomes`.

*Exemplo:* usar `pandas` sem importar.

### Como a regra reconhece o erro

O catálogo não diz **como** detectar; isso é uma regra em código, a mesma da mineração da unidade. Ela lê a mensagem de erro de cada passo e procura um padrão. Se algum passo da execução casa, a resposta é "sim"; senão, "não". Uma resposta por execução, sem modelo julgando. No experimento, a **mesma** regra é aplicada ao trace novo ([passo 3](passo-3-classificador.md)).

*Exemplo ([regra da unidade sandbox](../../../analysis/2026-10-trace-law-flow-third/pipeline/especificas/mineracao_U_sandbox.py#L29)):* algum passo tem erro que termina em ``The variable `pd` is not defined``.

### Taxa histórica

É o [`π`](#frequência-do-erro-π) do par. Anotam-se o valor, o período e de onde veio. Serve só para escolher o alvo; a taxa de hoje é medida no piloto.

*Exemplo:* 35,0% em julho e agosto.

### Eficácia mínima inicial para compensar

O [`e_min`](#eficácia-mínima-e_min-o-teste-de-viabilidade) calculado com o histórico. Anotam-se `c`, `π`, `s`, a faixa, o resultado (entra, sai ou candidato) e quais entradas são hipótese. É recalculado no piloto.

*Exemplo:* `c` ≈ 360 (estimativa), `π` = 35%, `s` = 8.065 tokens do passo (medido) × 2 passos perdidos (hipótese): cerca de 6%, com faixa de 6% a 22%. Entra.

### Onde roda e no que difere da produção

Decisão do pesquisador: produção, homologação ou agente espelho. Se não for o de produção, anotar no que difere (prompt, modelo, ferramentas, dados), porque a conclusão vale só para o que foi rodado.
