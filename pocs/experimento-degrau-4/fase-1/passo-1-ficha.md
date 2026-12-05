# Fase 1 — passo 1: escolher o que testar

[Checklist](checklist.md) · [Visão geral](visao-geral.md) · [Metodologia](metodologia.md) · [Roadmap](roadmap.md)

## 7. Volumetria (feita — NÃO é recalculada)

**O que é:** antes de gastar um token com experimento, duas medidas rodaram na base 3 (o trace histórico, nov/2025–ago/2026, no ambiente de compliance) para responder "onde vale a pena olhar?". Tudo que saiu de lá foram contagens, nomes de papel e meses — nenhum identificador, nenhum texto de caso. Os resultados completos, com fórmulas e tabelas, estão no [relatório de volumetria](../04-relatorio-volumetria.md).

**`volumetria_memorias.py`** ([script](../../../analysis/2026-10-trace-law-flow-third/pipeline/execucao/volumetria_memorias.py) · [testes](../../../analysis/tests/test_volumetria_memorias.py)) — a **frequência** do erro. O cálculo: pega a tabela de erros da mineração de uma unidade (cada linha é um erro ligado à **lição de conserto** que a mineração atribuiu a ele — o `memoria_id` — mais o papel e o mês), conta quantas execuções **distintas** de cada papel tiveram ao menos um erro daquela memória, e divide por **todas as execuções daquele papel no mesmo mês** — o denominador é o recorte do papel, não a base inteira (a tabela de contagens tem 71.894 linhas no total, uma por execução × agente × papel). Na rodada feita, a unidade era o sandbox: 1.100 erros. O resultado é o **`π` histórico** — e o que ele responde é: *"se eu pegar uma execução qualquer desse papel, qual a chance dela conter o erro?"* É a medida que diz onde o erro é comum o bastante para valer experimento — no exemplo da unidade sandbox: JoogleAnalytics em volume (35% e 22% em jul–ago), ContestacaoCivel raro (1,9%) — e quem viu a queda de um dos erros, o "agente usa o `pandas` sem importar", de 49% (julho) para 13% (agosto), o primeiro sinal de que o erro pode já ter sumido hoje.

**`volumetria_custo_passo.py`** ([script](../../../analysis/2026-10-trace-law-flow-third/pipeline/execucao/volumetria_custo_passo.py) · [testes](../../../analysis/tests/test_volumetria_custo_passo.py)) — o **custo** do erro. Três medidas, em ordem de confiança:

- **(a) o `s` — quanto custa um erro** — `s` é o número de tokens que a execução gastou **no passo em que o erro aconteceu**. É o que cada erro evitado vale: se a memória funciona, é esse gasto que ela economiza — por isso entra no `e_min` (§4): o da volumetria, no `e_min` inicial da triagem; o da régua do veredito é medido de novo no piloto (§9, passo 4), com a mesma conta sobre o trace novo. O cálculo: cada erro minerado já diz em que passo aconteceu; o script lê o custo daquele passo e resume, para cada lição em cada papel, duas estatísticas — a **mediana** (o erro típico) e o **p90** (a cauda: um erro caro pesa mais que dez baratos, e a economia pode morar ali). No exemplo da unidade sandbox: "a lição dos imports, no JoogleAnalytics, tem erros cuja mediana custa T tokens" — esse T é o `s` dela. Segundos saem junto, só como descrição (tempo não é régua; dinheiro é tokens × preço);

- **(b) a incidência de outra unidade já minerada** — para quê: é a **porta de entrada de um par novo na triagem**. Uma unidade que ganhou **perfil de investigação** (o passo da mineração que gera os casos da unidade — antes de virar lição do degrau 3) passa pelo mesmo teste de viabilidade que o sandbox: "a memória se pagaria?" (`e_min` abaixo de 100%). É a medida confiável para comparar uma segunda unidade com a primeira (hoje, o sandbox). A mecânica (que tabelas lê e como) vai na [metodologia](metodologia.md#L25);

- **(c) o radar — onde mais vale cavar** — para quê: apontar **outras unidades promissoras sem precisar minerar nenhuma**. A rodada já publica, para cada unidade elegível a memória (tipos factual/estratégia — plataforma, harness e resíduo ficam fora por desenho), quantas execuções de cada papel a tiveram; o script divide pelas execuções do papel e dá a incidência no período inteiro — minerada ou não. O aviso: é **triagem, não medida de erro confirmado** — a contagem vem de regra automática, e unidade não minerada pode ser majoritariamente falso positivo (exemplo: na triagem bruta do sandbox, mais da metade dos "erros" era sinal de harness). Foi esse radar que apontou a unidade "retorno que chega como texto" no ContestacaoCivel, com 10,9% de incidência: um **ponteiro de onde cavar** — ela entra na tabela como *candidata*, e só vira par depois de passar pela mineração, que é quem separa erro real de ruído.

*Por que "custo do passo" e não "da execução":* é por passo que a plataforma cobra — cada chamada de LLM tem seus tokens. A memória injetada uma vez fica no contexto e é **recontada como entrada em cada chamada**, então seu custo é `tamanho × passos × execuções` (o `c` do §4); e o erro materializa a perda no passo que errou (o `s`). A execução inteira é só a soma dos passos.

**O teste de viabilidade (o único filtro deste passo; decidido em 05/12/2026):** *a memória se pagaria?* `e_min = c / (π · s)`: o custo da memória por execução dividido pelo máximo que ela pode economizar. Como parte das entradas é hipótese (tamanho da memória e passos perdidos por erro), a conta é feita em faixa: **sai** o par em que até o cenário otimista passa de 100% (os 360% do RoteadorCivel, faixa 180% a 810%); **entra** o que fica abaixo; se a faixa cruzar 100%, entra e o piloto decide. `π` é o histórico de julho e agosto e `s` é a mediana medida do passo com erro; o piloto mede os dois de novo. **Orçamento e custo do experimento não são filtro deste passo:** dependem da taxa de reprodução e do número de execuções, que ainda não existem. "Entra" quer dizer que o par segue para a sonda; os passos seguintes continuam valendo.

| Par | `π` histórico (jul–ago) | `e_min` (faixa) | Passo 1 | Anotado, sem reprovar: tokens por execução¹ · execuções com o erro, total (jul–ago) |
|---|---:|---:|---|---|
| JoogleAnalytics · `pandas` | 35,0% | 6% (6 a 22%) | **entra** | 88 mil · 231 (64) |
| JoogleAnalytics · imports (`json`) | 22,4% | 9% (9 a 30%)² | **entra** | 88 mil · 107 (41) |
| ContestacaoCivel · funções proibidas | 1,9% | 33% (16 a 43%) | **entra** | 35 mil · 254 (251) |
| ContestacaoCivel · retorno como texto | 10,9% (período inteiro) | a medir (unidade não minerada) | **candidata** | a medir |
| RoteadorCivel · imports | 0,48% | 360% (180 a 810%) | **fora**: nem a memória perfeita se paga | 10 mil · 241 (167) |
| CalculoTrabalhista · imports | 2,9% | 20% (10 a 45%) | **entra**³ | 549 mil · 41 (12) |
| RespostaBacen | sem erro | não se calcula | só verificação de **dano** | 40 mil · 5 (0) |

*¹ mediana das medianas mensais de `tokens_total` do papel, em todas as execuções com passos lidos, **com e sem erro** ([script](../../../analysis/2026-10-trace-law-flow-third/pipeline/execucao/volumetria_memorias.py)). Tende a subestimar o custo de rodar entradas que erraram. ² calculado em 05/12 pela regra do relatório (`c` ≈ 360 do par; `s` = 9.223 do passo, medido; base com dois passos perdidos; pessimista com um passo e o invólucro). O "~22%" que aparecia aqui não tinha fonte e coincide com o pessimista do `pandas`. A conferir.*

*³ **revê a decisão de 13/11**, que o deixava fora do confirmatório por custo (135 a 201 milhões de tokens, conta que supunha reprodução do erro de 40%, hipótese sem justificativa registrada) e escassez. Passa no teste, então entra. A sonda dele é a mais cara. A memória a confirmar na ficha é a dos imports com `degrau` 3 (o `c` ≈ 245 corresponde a ela); a do `pandas` específica do papel está em `degrau` 1 e não entra.*

*`e_min` = eficácia mínima para a memória se pagar: quanto mais **baixo**, **melhor** (a memória se paga funcionando pouco); quanto mais alto, mais ela precisa funcionar; **acima de 100% é inviável** — nem a memória perfeita compensa.*

**Por que não se recalcula:** a base termina em agosto de 2026 — os dados são de outra época e o agente pode ter mudado. O que a volumetria entrega ao desenho: a **triagem inicial dos pares** (com o `e_min` inicial, calculado com `π` e `s` históricos) e um **`s` de referência**, que vira conferência do `s` de hoje. O que ela não entrega — e ninguém deve ler dela: o `π` **de hoje**, o **`s` de hoje** (o custo do passo com erro no agente atual), o `p` (a taxa de reprodução — a chance de um input que já errou voltar a errar, medida na sonda e refinada no piloto) e o `ρ` (o quanto a resposta depende do input — quanto mais diferença entre inputs, menos cada repetição extra do mesmo input informa), que o piloto mede de novo (P1).

## 15. Como preencher a ficha do par

A ficha em branco está no [checklist](checklist.md#a-ficha). Aqui fica a explicação de cada campo, com o exemplo do agente de analytics (`JoogleAnalytics`).

### Agente, modelo e versão do prompt

O agente não sai do catálogo de memórias: uma memória global não tem agente (`scope.role` vazio). Escolhe-se quando valem os [três critérios](../02-fase-1-mitiga-erro.md#L154): a memória existe e foi revisada; o erro é daquele agente; e o erro é frequente e caro o bastante para o teste enxergar efeito. Os candidatos já escolhidos estão [aqui](../02-fase-1-mitiga-erro.md#L162). O modelo e a versão do prompt são anotados no ambiente. Desde 05/12/2026, o terceiro (frequente e caro o bastante) é o teste de viabilidade do §7: `e_min` abaixo de 100%.

*Exemplo:* `JoogleAnalytics`; modelo no histórico `gpt-4.1`; o modelo e o prompt de hoje se anotam antes de rodar.

### Memória (texto literal)

No [catálogo `memorias.json`](../../../analysis/registros/memorias.json), procurar o `id`. Usar só memória com `degrau` 3 e copiar o texto de `correction_guidance` sem reescrever, porque a revisão vale para aquele texto. Conferir `vale_junto_com` (precisa ir junto com outra) e `nao_vale_em` (agentes onde não entra).

*Exemplo:* `U_sandbox.C.JoogleAnalytics`, "Importe antes de usar: import pandas as pd.", junto com `U_sandbox.C`, "Importe antes de usar: import json, import re, import datetime."

### Erro-alvo

O catálogo diz **qual** é o erro: campos `description` e `nomes`.

*Exemplo:* usar `pandas` sem importar; usar `json` sem importar.

### Como a regra reconhece o erro

O catálogo não diz **como** detectar; isso é uma [regra em código](../../../analysis/2026-10-trace-law-flow-third/pipeline/especificas/mineracao_U_sandbox.py#L29). Ela lê a mensagem de erro de cada passo e procura um padrão. Se algum passo da execução casa, a resposta é "sim"; senão, "não". Uma resposta por execução, sem modelo julgando. No experimento, a regra é reimplementada sobre o trace novo.

*Exemplo:* algum passo tem erro que termina em ``The variable `pd` is not defined`` (ou `json`).

### Taxa histórica

Execuções do agente com o erro ÷ todas as execuções do agente, no período ([fórmula](../04-relatorio-volumetria.md#L43)). Não se define: copia-se da [volumetria, Tabela 1](../04-relatorio-volumetria.md#L54). Serve só para escolher o alvo; a taxa de hoje é medida no piloto.

*Exemplo, julho e agosto:* `pandas` 35,0%; `json` 22,4%. Só em agosto: 13% e 1,4%.

### Eficácia mínima inicial para compensar

A redução do erro a partir da qual a memória se paga: `e_min = c / (π · s)`.

- `c`: tokens que a memória custa por execução (tamanho × passos);
- `π`: taxa do erro;
- `s`: tokens que cada erro desperdiça.

O valor inicial vem da [volumetria, Tabela 3](../04-relatorio-volumetria.md#L100) e é recalculado no piloto.

*Exemplo, `pandas`:* `c` ≈ 360 (estimativa), `π` = 35%, `s` = 8.065 tokens do passo (medido) × 2 passos perdidos (hipótese). Dá cerca de 6% (17% com a taxa de agosto). Para o `json` a volumetria não publica o valor; pela mesma regra dá cerca de 9% (faixa de 9% a 30%), calculado em 05/12 e a conferir.

### Onde roda e no que difere da produção

Decisão do pesquisador: produção, homologação ou agente espelho. Se não for o de produção, anotar no que difere (prompt, modelo, ferramentas, dados), porque a conclusão vale só para o que foi rodado.
