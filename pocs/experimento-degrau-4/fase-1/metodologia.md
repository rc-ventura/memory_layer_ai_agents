# Rascunho — Metodologia da fase 1 (o "como se calcula")

> Companheiro do [desenho](visao-geral.md) (o texto legível); a porta de entrada é o [checklist](checklist.md).
> Aqui vive o que o desenho só menciona: fórmulas, estimadores, incerteza, correções e a mecânica dos scripts.
> Destino final: `pocs/experimento-degrau-4/05-metodologia-fase-1.md` na branch `2026-11-11-pocs-experimentos-design`
> (o arquivo vazio será criado na migração — a pasta não existe em `main`).
> Itens prometidos pelo desenho: §12 do rascunho.

## O que este documento deve conter (lista do §12)

1. **intervalo de Wilson** — como se calcula o intervalo de uma proporção e por que não o "de livro";
2. **confiança de desenho × intervalo de estimativa** — os dois "95%" (a fórmula `1−(1−p)ⁿ` vs Wilson);
3. **`ρ` e a fórmula `N = n·(1+(K−1)ρ)/K`** — decomposição de variância entre/dentro de inputs, Miller (2024), e por que `K` repetições rendem `K/(1+(K−1)ρ)` observações;
4. **poder e o `n` por braço** — a conta com redução de 50%, 80% de poder e α repartido;
5. **interseção-união e Holm** — por que o `p` do par é o maior dos dois e por que o α se reparte 1,7%/2,5%/5% (Berger 1982, Holm 1979; **leitura pendente: Berger & Hsu 1996**);
6. **bootstrap** — como sai o intervalo da média/mediana/p90 sem assumir distribuição;
7. **kappa** — a concordância entre leitores e o que ela não vê;
8. **replay de passo** — a mecânica completa (congelar mensagens, bifurcar no passo `t`), os quatro tipos de "refazer", por que só o replay e a execução inteira servem, o dimensionamento das 20 repetições por leva (escolha para triagem, não conta de poder — o que 10 e 20 leem e não leem), e o catálogo de discordâncias replay × execução (o que investigar quando os dois contam histórias diferentes). **Mecânica, tipos de refazer e as 20 repetições já escritas na seção abaixo; falta o catálogo de discordâncias;**
9. **taxa por oportunidade** — denominador "chegou ao ponto do erro" e o caso "falhou antes";
10. **a mecânica dos scripts de volumetria** — que tabelas cada um lê, como cruzam e o que cada saída significa;
11. **o número fixo da sonda** — como o `n = 3/p_mín` é escolhido, por que parar no primeiro erro infla a estimativa do `p`, e o teto `3/n` quando nenhum erro aparece (derivação e simulação já escritas na seção abaixo, e o uso no [passo 4](passo-4-sonda.md#quantas-execuções)).

## Conteúdo já coletado (a expandir/repassar)

### 10. Mecânica dos scripts de volumetria

**`volumetria_memorias.py`** — entradas: `resultados/mineracao/<unidade>/erros_lidos.csv` (o padrão do script é a primeira unidade medida, `U_sandbox`; outra entra por `--erros-lidos`) (uma linha por erro, com `memoria_id`, `role`, mês) × `data/base_contagens.parquet` (uma linha por execução × agente × papel, com `qtd_actionsteps`, `tokens_total`, `mes_execucao`). Numerador: `exec_id` distintos com erro da memória. Denominador: `execucoes_do_papel` no mesmo papel × mês (só linhas com `qtd_actionsteps` não-nulo). Saída: `volumetria_memorias_por_mes.csv` + `resumo` com IC de Wilson e `execucoes_para_ver_1_vez_95 = ln(0,05)/ln(1−p) ≈ 3/p`. Papéis casados por nome, com tolerância a nome cortado. A coluna `mediana_tokens_papel` é a **mediana das medianas mensais** de `tokens_total` do papel, com e sem erro — não a mediana de todas as execuções juntas.

**`volumetria_custo_passo.py`** — três modos:
- `--erros-lidos` + `--casos-sandbox`: join por `step_ref` entre `erros_lidos` e `perfis/<unidade>/casos.csv` (o nome do modo vem da primeira unidade, a sandbox) (`tok_tot`, `dur_s` do passo) → mediana/p90 de tokens e segundos por `memoria_id` × `role`, com contagens de erros sem valor;
- `--casos-unidade` + `--nome`: incidência por papel e mês (mesma fórmula do `π`) + custo do passo, para unidade com perfil `perfis/<unidade>/casos.csv` — exige unidade já minerada;
- `--rodada` (+`--unidade`): lê `triagem_por_papel.csv` da rodada (`erros_observaveis`, `execucoes`, somas de tokens/segundos) → incidência do período inteiro + **média** (não mediana) de tokens/segundos do passo com erro. Cobertura: só unidades elegíveis a memória — tipos factual/estratégia; plataforma, `H_*` (harness), `X_*` (resíduo) e unidades com `destino_mineracao == "harness"` ficam fora por desenho (`base_pipeline.py:triagem_por_papel`, e o filtro em `mineracao_observada.py:135`).

**Ressalva registrada (relatório §10.2):** a média e a mediana não se comparam — Tabela 3 usa mediana, o radar usa média (é o que a tabela da rodada tem).

### Equivalência das duas formas de break-even

- Plano geral §8.2 (resolve para incidência): `(1−π)·c − π·s` → compensa quando `π > c/(c+s)`;
- Fase 1 (resolve para eficácia): economia `e·π·s` ≥ custo `c` → `e_min = c/(π·s)`.
- Mesma ponte de equilíbrio; a fase 1 é o §8.2 reescrito perguntando "quanto de e basta", dado o π medido.
- Detalhe do modelo do plano: `c` = tokens da memória × passos da execução (a injeção é recontada como entrada em cada chamada — por isso a unidade de custo é o passo); `s` = tokens do passo que errou (× passos perdidos por erro — parte ainda hipótese, medido só o passo do erro).

### O teste de viabilidade (a triagem dos pares)

É o **único filtro da triagem** (05/12/2026). A pergunta: *se a memória evitasse **todos** os erros, ela se pagaria?* A melhor eficácia possível é `e = 100%`; substituindo no break-even (`e·π·s ≥ c`), o par só é viável se **`π·s > c`**, isto é, `e_min = c/(π·s)` **abaixo de 100%**. `π` (histórico, no período mais recente) e o custo do passo são medidos; o tamanho da memória e os passos perdidos são hipótese, então a conta vai em **faixa**: sai quem passa de 100% até no otimista; faixa que cruza 100% entra e o piloto decide; sem erro no período, não se calcula; unidade não minerada fica como candidata. O descarte vale sob essas entradas, e o `π` de hoje pode ser outro. *Exemplo (unidade sandbox, só para ilustrar):* num agente a conta dá cerca de 6% e o par entra; em outro dá cerca de 360% e sai. **Custo do experimento e orçamento não filtram aqui** (dependem de `p` e `n`, ainda não medidos).

### Tamanho de amostra da sonda (confiança de desenho)

Texto explicativo; o uso está no [passo 4](passo-4-sonda.md#quantas-execuções).

**A fórmula, em passos.** `p` é a taxa de reprodução: a chance de uma entrada que já errou errar de novo.

1. A chance de ver o erro **ao menos uma vez** em `n` execuções é `1 − (1 − p)ⁿ`. (`(1 − p)ⁿ` é a chance de as `n` saírem todas limpas.)
2. Quer-se que essa chance seja de pelo menos **95%**, ou seja, que `(1 − p)ⁿ` seja de no máximo 5%.
3. Resolvendo: `n ≥ ln(0,05) ÷ ln(1 − p)`.
4. `ln(0,05)` vale cerca de −3, e, para `p` pequeno, `ln(1 − p)` é quase `−p`. Sobra **`n ≈ 3 ÷ p`**.

É uma aproximação, boa para `p` pequeno: com `p` de 10% a conta exata dá 29 e o atalho dá 30; com 30% a exata dá 9 e o atalho dá 10. Os números da tabela do passo 4 são os exatos.

**O teto** é a mesma conta ao contrário: com `n` execuções limpas, `p` é menor que `3 ÷ n` (com 95% de confiança). É um limite de cima, não uma medida do `p`.

**Usa `p`, não `π`.** Os números 7/12/159 do relatório de volumetria usavam `π` porque assumiam sorteio da população; no gatilho a taxa relevante é a de a entrada voltar a errar.

**Por que o `n` é fixo.** Parar no primeiro erro faz a estimativa (erros ÷ execuções) sair alta, porque se para justamente na sorte. Simulação de 16/12/2026, 60 mil experimentos de até 30 execuções, com `p` verdadeiro de 10%: número fixo de 30 → média das estimativas 10%; parar no primeiro erro → 26% (com `p` de 30%: 52%).

**De onde vem o `n`.** Do **`p_mín`**, a menor taxa que o experimento final ainda consegue medir: `n = 3 ÷ p_mín`. Escolheu-se **10% (provisório, 16/12/2026)**, o que dá 30 execuções. A sonda custa pouco para qualquer valor; o que muda é o experimento final. Ordem de grandeza por braço, para uma memória que corta o erro pela metade (poder de 80%, 5% de erro tipo I, comparação de duas taxas independentes, sem pareamento, repetições nem `ρ`): `p_mín` de 30% → ~120; 20% → ~200; 10% → ~430; 5% → ~900. O `p_mín` é revisto quando o [tamanho do piloto](passo-5-piloto.md#tamanho-do-piloto-a-definir) for definido.

#### Por que "qualquer erro, segue"

Texto explicativo; o uso está no [passo 4](passo-4-sonda.md#a-regra-qualquer-erro-segue). Decidido em 16/12/2026.

A sonda roda 30 execuções e, a partir do número de erros, decide se o par segue. Duas regras foram comparadas:

- **Adotada:** segue com **1 erro ou mais**.
- **Alternativa:** segue com **3 erros ou mais** (3 em 30 é 10%, o `p_mín`).

**O que cada uma faz.** Para cada taxa real do erro, em quantos pares de 100 a sonda de 30 deixa seguir (conta exata, distribuição binomial; para 3 erros ou mais, `1 − P(0, 1 ou 2 erros)`):

| Taxa real do erro | Segue com 1 erro ou mais (adotada) | Segue com 3 erros ou mais (alternativa) |
|---:|---:|---:|
| 3% | 60 de 100 | 6 de 100 |
| 5% | 79 de 100 | 19 de 100 |
| 10% | 96 de 100 | 59 de 100 |
| 15% | 99 de 100 | 85 de 100 |
| 30% | 100 de 100 | 100 de 100 |

**O custo de cada erro da sonda.** A sonda pode errar para os dois lados:

| Erro da sonda | O que acontece | Quem corrige |
|---|---|---|
| **Barrar um par bom** (taxa de 10% ou mais) | o par é perdido e fica "não testável hoje" | ninguém: a sonda é a última palavra sobre ele |
| **Deixar passar um par fraco** (taxa abaixo de 10%) | gasta-se o piloto naquele par | o próprio piloto, que mede a taxa direito |

**Leitura.** Na linha de 10% (um par que deveria seguir), a regra de 3 erros barra **41 de 100** por azar, contra **4 de 100** da regra adotada; na de 15%, barra 15 de 100. Em troca, a regra adotada deixa passar pares fracos: **79 de 100** dos de 5% seguem. Como o erro de barrar um par bom é irrecuperável e o outro só custa o piloto, escolheu-se a regra frouxa.

*Reprodução:* `sum(comb(30,k)*p**k*(1-p)**(30-k) for k in range(1,31))` e o mesmo de `k=3` a `30`, para cada `p`.

#### Entradas repetidas na sonda

Texto explicativo; o uso está no [passo 4](passo-4-sonda.md#quando-o-gatilho-tem-poucas-entradas-distintas). Decidido em 16/12/2026.

**A situação.** A sonda roda 30 execuções do gatilho. Se o gatilho tem menos de 30 entradas distintas, algumas rodam mais de uma vez. O modelo ser estocástico não decide a questão (a mesma entrada pode dar resultados diferentes). O que importa é se as entradas **diferem entre si na chance de errar**:

- **Se todas se comportam parecido** (mesma chance por execução), as repetições são independentes e repetir vale tanto quanto rodar entradas diferentes.
- **Se o erro se concentra em certas entradas**, as repetições da mesma entrada se parecem entre si, e valem menos. O desenho parte dessa hipótese (é o que justifica o gatilho), mas é **hipótese**: o piloto a mede (o `ρ`, [adiante](#3-ρ-entre-e-dentro-de-inputs)).

**Só importa com zero erros.** Se aparece erro, ele existe. Com zero erros, a pergunta é se a sonda mandou embora por engano um par testável.

**Chance de a sonda dar zero erros por engano, com taxa de reprodução real de 15% (acima do `p_mín`, o par é testável).** Mundo 1: toda entrada erra 15% das vezes. Mundo 2 (extremo, para ilustrar): 20% das entradas erram em 75% das execuções e 80% nunca erram (média também de 15%); as entradas da sonda são sorteadas do gatilho:

| Entradas distintas (repetições de cada) | Mundo 1 (todas parecidas) | Mundo 2 (entradas diferentes) |
|---|---:|---:|
| 30 (1) | 0,8% | 0,8% |
| 15 (2) | 0,8% | 4% |
| 10 (3) | 0,8% | 11% |
| 6 (5) | 0,8% | 26% |

No mundo 2, com poucas entradas, é provável que todas caiam entre as que nunca erram. Daí a referência de **15 entradas distintas**: abaixo disso o risco passa de uns 5%, o que o resto do desenho aceita. É referência, não corte.

**O que zero erros prova com entradas repetidas.** Usando a fórmula do [passo 5](passo-5-piloto.md) (`K` repetições de uma entrada valem `K ÷ (1 + (K−1)ρ)` observações), as 30 execuções valem `N_ef` observações independentes, e o teto vira `3 ÷ N_ef`. O `ρ` não se conhece na sonda, por isso a tabela dá a faixa:

| Entradas distintas (repetições) | `ρ` = 0 | `ρ` = 0,3 | `ρ` = 0,5 | `ρ` = 0,8 |
|---|---:|---:|---:|---:|
| 30 (1) | 10% | 10% | 10% | 10% |
| 15 (2) | 10% | 13% | 15% | 18% |
| 10 (3) | 10% | 16% | 20% | 26% |
| 6 (5) | 10% | 22% | 30% | 42% |

Com 10 entradas e `ρ` de 0,5, zero erros prova só que a taxa está abaixo de **20%**, e não de 10%: o resultado não se descarta (diz que o erro é raro), mas não fecha o "não testável hoje". Por isso a ressalva, e a decisão do pesquisador.

### 3. `ρ` entre e dentro de inputs

`ρ` é a parcela da variância do desfecho que vem **das diferenças entre inputs** (a correlação intraclasse do erro; Miller 2024). `K` repetições de um input rendem `K/(1+(K−1)ρ)` observações independentes; invertendo, `N = n·(1+(K−1)ρ)/K` inputs distintos entregam o `n` por braço que a estatística pede.

**Mede-se onde se usa.** `ρ` é propriedade do par agente × conjunto, não só do agente: no erro raro a eficácia roda no gatilho e é o `ρ` do gatilho que reparte `K`/`N`; no frequente, no sorteado. Mede-se nos dois porque nada garante que coincidam.

**Seleção sobre o desfecho infla `ρ` (hipótese direcional, a conferir no piloto).** O gatilho é definido por ter errado — um conjunto escolhido sobre o desfecho fica enriquecido de inputs em que o erro é decidido pelo input, então se espera `ρ` do gatilho **maior** que o do sorteado. Consequência prática: usar o `ρ` do gatilho para dimensionar um confirmatório que roda no sorteado inflaria o `N` à toa; o inverso (usar o do sorteado num desenho que roda no gatilho) subestimaria. É a mesma razão pela qual o desenho mede `ρ` nos dois conjuntos em vez de transportar o número de um para o outro. (A direção "infla" é heurística — o piloto mede os dois e confere; se sair ao contrário, o `K`/`N` de cada conjunto usa o seu próprio `ρ` de qualquer forma, então o desenho não depende do sinal da diferença.)

### Múltiplos testes (estrutura do veredito)

- α por par repartido por Holm entre os pares que chegarem ao confirmatório (o menor p-valor enfrenta 5% ÷ número de pares; *por exemplo*, com três pares: 1,7% / 2,5% / 5%, conforme o posto dos p-valores);
- dentro de cada par, o veredito exige vencer **os dois** contrastes (memória > sem; memória > placebo) → interseção-união: o p-valor do par é o **maior** dos dois (Berger 1982; a opção A' depende de Berger & Hsu 1996 — pendente de leitura antes do pré-registro);
- braço autogerada: **exploratório**, fora do Holm e do veredito;
- placebo × sem memória: só descritivo (sanity check), fora da correção.

### Custo medido × custo previsto

`e_min` usa `c`, `π`, `s` previstos (álgebra). O custo líquido medido é conferência empírica: `média(com_memória) − média(sem_memória)` (custo real), `com − placebo` (economia dos passos evitados), `placebo − sem` (≈ `c`, cheque do placebo). Intervalos por bootstrap agrupado por input (re-sorteio de inputs, não de execuções soltas — as `K` repetições de um input não são independentes).

### Literatura técnica (onde cada peça se ancora)

Cada peça do desenho descansa em maquinário metodológico estabelecido; a contribuição é a **montagem contextual** (avaliar memória de agentes), não uma técnica estatística nova:

| Peça do desenho | Ancoragem |
|---|---|
| **gatilho × sorteado** — eficácia medida nos "casos" (inputs que já erraram), incidência `π` e custo na população | desenho **caso-controle**: Cornfield (1951); *choice-based sampling* em econometria: Manski & Lerman (1977); viés de eventos raros: King & Zeng (2001) |
| **`ρ` (correlação intraclasse) e `N = n·(1+(K−1)ρ)/K`** | **efeito de desenho de Kish (1965)** — `1+(K−1)ρ` é a fórmula clássica da amostragem por conglomerados; no contexto de LLM-evals, a decomposição `sᵢ = xᵢ + εᵢ` de Miller (2024). **Ressalva de honestidade:** a forma `N = n(1+(K−1)ρ)/K` **não está escrita no Miller** — é derivação nossa a partir da decomposição dele (fichamento `pocs/literature/miller-2411.00640.md`, seção do núcleo) |
| SE agrupado, pareamento input a input, análise de poder | Miller (2024), arXiv:2411.00640 (fichamento feito, falta o ✅ do Rafael) |
| **bootstrap agrupado por input** (re-sorteio de clusters, não de execuções soltas) | *cluster bootstrap*: Cameron & Miller (2015), *A Practitioner's Guide to Cluster-Robust Inference*, J. of Human Resources |
| **Holm + interseção-união** (α repartido, o `p` do par = maior dos dois) | Holm (1979) — fichamento `pocs/literature/holm-1979.md`; Berger & Hsu (1996) — **pendente de leitura antes do pré-registro** |
| **reexecução de agente / estabilidade** (`pass^k`, métrica secundária) | Yao et al. (2024) — τ-bench |
| **Wilson** (intervalo de proporção) | justificativa vs aproximação normal em amostra pequena: Bowyer et al. (2025), arXiv:2503.01747 |
| **custo estocástico** | Cost-of-Pass: Erol et al. (2025), arXiv:2504.13359; TCA (arXiv:2609.23790); Token Reduction Is Not Cost Reduction (arXiv:2607.12161); Measuring the Wrong Number (ACM, DOI 10.1145/3843282.3844423) |
| **precedente do pacote** — bootstrap + pareamento + Holm num protocolo de memória | MERIT: Mishra & Mishra (2026), arXiv:2609.05441 — **fichamento em texto completo pendente** (o desenho exige antes de fixar o §5 do plano) |

### Mecânica do replay de passo

Texto explicativo; o uso está no [passo 4](passo-4-sonda.md#o-replay-de-passo). Os quatro tipos de "refazer" estão em [`03-conceitos.md`](../03-conceitos.md) (§4).

**Não se para nenhum agente.** A execução original já terminou e o trace é a gravação dela. O replay lê as mensagens gravadas de um passo e chama **só o modelo**, direto. O laço do agente, as ferramentas e o passo seguinte não rodam.

**As etapas**, com um exemplo inventado: na sonda, a execução 12 teve o erro no 4º passo, em que o agente escreveu código usando `pd` sem importar.

| # | Etapa | No exemplo |
|---|---|---|
| 1 | achar o passo que errou, com o classificador do [passo 3](passo-3-classificador.md) | execução 12, passo 4 |
| 2 | pegar as mensagens que o modelo recebeu naquele passo (campo `model_input_messages` do trace; o pipeline já o lê). Tudo o que veio antes está dentro delas | o pacote do passo 4, não o trace inteiro |
| 3 | montar as duas versões: **sem memória** (o pacote como está) e **com memória** (o mesmo pacote com o texto da memória no lugar em que o injetor vai pô-lo) | duas versões do pacote |
| 4 | chamar o modelo 20 vezes com cada versão, com o mesmo modelo e os mesmos parâmetros do agente, **sem ferramentas** | 40 chamadas |
| 5 | tirar o código de cada resposta, do mesmo modo que o agente o faz | 40 trechos de código |
| 6 | ver, sem executar, se o código tem o erro | o código usa `pd` e não tem `import pandas as pd`? |
| 7 | contar por versão | sem memória: 16 de 20; com memória: 2 de 20 |
| 8 | gravar uma linha por resposta: par, execução, passo, versão, repetição, tem erro | tabela do replay |

**O detector da etapa 6 é a parte nova.** O classificador existente lê a **mensagem de erro** que uma execução produziu; no replay nada é executado e não há mensagem. A leitura é estática, com um leitor de código (no Python, o módulo `ast`), e não por expressão regular, porque o leitor sabe o que é um `import` e não se confunde com comentários e textos. Para o erro de "usar sem importar", o teste é: o nome é usado no código sem ter sido importado nem definido? Ele só serve para erros que se **enxergam no código**; um erro que depende do que a ferramenta devolveu não aparece assim. Um esboço dele, testado em três trechos (sem `import`, com `import`, sem uso), respondeu como esperado; falta o detector de cada unidade, com testes.

**O que o smolagents oferece** (conferido na documentação em 16/12/2026):

| Recurso | O que faz | Ajuda? |
|---|---|---|
| `agent.replay()` | mostra os passos da última execução, para inspeção | não: não reenvia nada ao modelo |
| `agent.memory.steps` | lista editável dos passos da memória | indiretamente |
| `agent.write_memory_to_messages()` | converte a memória nas mensagens enviadas ao modelo | reconstrói o pacote do passo |
| o objeto de modelo (`LiteLLMModel` e outros) | recebe uma lista de mensagens e devolve a resposta; aceita `stop_sequences` | **sim**: criado com a configuração do agente, a chamada do replay sai pelo mesmo caminho |
| `agent.run(..., reset=False)` | continua uma conversa com a memória atual | é para retomar a execução, outro teste |

Não há função pronta de replay de passo. Reconstruir o pacote pelo smolagents (carregar os passos até o `t` na memória e chamar `write_memory_to_messages()`) é uma **inferência**, não um caminho documentado; como o trace já guarda o pacote enviado, usar o campo gravado é mais simples e mais fiel. A assinatura exata deve ser conferida na versão instalada no ambiente.

**Retomar a partir do passo (fork).** É outra coisa: bifurca a execução no passo `t` e **segue executando dali**, com ferramentas e passos seguintes. Existem ferramentas externas que fazem isso (por exemplo o *time travel* do LangGraph, que re-executa os nós depois do ponto de retomada); não foram avaliadas, e exigem o trace no formato delas.

| | Replay de passo | Retomar a partir do passo |
|---|---|---|
| o que roda | só o modelo, uma chamada | o agente dali em diante |
| custo | baixo | perto de uma execução |
| o que mede | a resposta naquele passo | também a cascata, os tokens e o resultado |

**Por que 20 repetições por versão (decidido em 16/12/2026).** É escolha, não conta de poder: 40 chamadas por passo são baratas. A ideia inicial era 10; o que **10 contra 10** distinguem de sorte (teste exato de Fisher, duas caudas):

| Sem memória | Com memória | Distingue de sorte? |
|---:|---:|---|
| 8 | 2 | sim (~2%) |
| 8 | 1 | sim (~0,5%) |
| 7 | 1 | sim (~2%) |
| 7 | 2 | não (~7%) |
| 6 | 2 | não (~17%) |
| 5 | 1 | não (~14%) |

Com 10 só um efeito **grande** é visto. Com 20 contra 20 se enxerga mais (tabela abaixo), pelo mesmo custo de uma ou duas execuções inteiras.

#### A regra de referência do "sem sinal"

Texto explicativo; o uso está no [passo 4](passo-4-sonda.md#quando-há-sinal-uma-regra-de-referência).

**O que se quer decidir.** O replay devolve duas contagens do mesmo passo: quantas respostas **sem** memória tiveram o erro e quantas **com** memória. Precisa-se de uma regra, escrita antes de rodar, que diga se a diferença é grande o bastante para o par seguir (**sinal**) ou ser adiado (**sem sinal**).

**A medida.** `D` = erros sem memória − erros com memória. Quanto maior, mais a memória fez o erro cair. *Exemplo (20 respostas de cada lado):*

| Sem memória | Com memória | `D` | Leitura |
|---:|---:|---:|---|
| 16 | 4 | 12 | caiu muito: **sinal** |
| 16 | 10 | 6 | caiu um pouco: **sinal** |
| 16 | 13 | 3 | no limite: **sinal** (a menor diferença que ainda passa) |
| 16 | 15 | 1 | quase igual: sem sinal |
| 16 | 16 | 0 | igual: sem sinal |

**A regra de referência (16/12/2026):** há sinal se **`D ≥ 3` em 20 contra 20** (um passo); com vários passos somados, a queda de **3 a cada 20 respostas** (6 em 40, 9 em 60; ver abaixo). Ela **não é fechada**: o pesquisador decide e anota o motivo. Qualquer queda com a memória é um indício a favor, mas o corte de referência continua em 3.

**Por que um corte.** Com poucas respostas, a contagem varia por sorte: mesmo que a memória não faça nada, "sem" pode sair 8 e "com" 6. Por isso se exige uma diferença mínima. A pergunta que se faz a um corte é: *se a verdade sobre a memória fosse X, em que fração das vezes o replay mostraria `D` igual ou maior que o corte?*

**A conta, em um mundo pequeno.** Para ver o que a conta faz, usa-se um mundo em que ela cabe à mão: **2 respostas de cada lado**, cada uma com 50% de chance de ter o erro (como uma moeda), memória que **não faz nada**, e corte de **2** (no lugar de 3).

*Passo 1: o que pode sair em um lado.* São 4 resultados, igualmente prováveis (E é erro, L é limpa):

| Resultado | L L | E L | L E | E E |
|---|---:|---:|---:|---:|
| Erros | 0 | 1 | 1 | 2 |

*Passo 2: as 16 combinações.* Com 4 resultados no "sem" e 4 no "com", há 4 × 4 = 16 combinações igualmente prováveis, que são as rodadas possíveis do replay. Em cada quadradinho está a diferença (erros do "sem" menos erros do "com"):

| | **Com: L L** (0) | **Com: E L** (1) | **Com: L E** (1) | **Com: E E** (2) |
|---|---:|---:|---:|---:|
| **Sem: L L** (0) | 0 | −1 | −1 | −2 |
| **Sem: E L** (1) | 1 | 0 | 0 | −1 |
| **Sem: L E** (1) | 1 | 0 | 0 | −1 |
| **Sem: E E** (2) | **2** | 1 | 1 | 0 |

*Passo 3: contar.* Só **um** quadradinho tem diferença de 2 ou mais (sem = E E, com = L L). Então a chance de sinal à toa é **1 em 16, ou 6,25%**.

*Agrupando por número de erros* (E L e L E têm 1 erro cada), as chances de cada lado são 25% (0 erros), 50% (1 erro) e 25% (2 erros), e a chance de um quadradinho é a da linha vezes a da coluna: 25% × 25% = 6,25%. É só a forma curta de dizer "1 de 4 vezes 1 de 4".

*A mesma grade com a memória funcionando.* O "sem" continua a 50% por resposta e o "com" cai para **25%** por resposta (hipótese, ver abaixo). As 4 combinações do "com" deixam de ser igualmente prováveis:

| Combinação do "com" | Conta | Chance | Erros |
|---|---|---:|---:|
| L L | 75% × 75% | 56,25% | 0 |
| E L | 25% × 75% | 18,75% | 1 |
| L E | 75% × 25% | 18,75% | 1 |
| E E | 25% × 25% | 6,25% | 2 |

Agrupando: 0 erros 56,25%, 1 erro 37,5%, 2 erros 6,25%. O quadradinho do sinal (sem = 2, com = 0) vale agora 25% × 56,25% = **14%**, contra 6,25% quando a memória não fazia nada.

**Com 20 respostas, é a mesma conta, maior.** Supõe-se que cada resposta tem uma chance fixa `p` de ter o erro e que as respostas são independentes (hipótese; vale melhor num passo congelado).

1. **Uma ordem específica.** Em 3 respostas com `p = 0,8`, "erro, erro, limpa" tem chance 0,8 × 0,8 × 0,2 = 0,128.
2. **Quantas ordens dão o mesmo número de erros.** Dois erros em 3 respostas podem sair de 3 ordens (EEL, ELE, LEE), todas com 0,128. A chance de exatamente 2 erros é 3 × 0,128 = 0,384. Em fórmula: chance de `k` erros em `n` = `C(n,k) · p^k · (1−p)^(n−k)`, onde `C(n,k)` conta as ordens possíveis.
3. **O mesmo com 20 respostas.** A chance de exatamente 16 erros, com `p = 0,8`, é `C(20,16) · 0,8^16 · 0,2^4` = 4845 × 0,0281 × 0,0016 ≈ 0,218.
4. **Os dois lados são independentes.** Cada lado pode ter de 0 a 20 erros, e cada par (`x` erros sem, `y` erros com) é um quadradinho de uma grade de 21 × 21. Soma-se a chance do quadradinho (a de `x` vezes a de `y`) apenas onde `x − y ≥` corte.

**O exemplo da soma, com "sem" a 50% e "com" a 25%, `D ≥ 3`.** Para cada `x`, o "com" precisa ter no máximo `x − 3` erros. A linha é: chance de `x` no "sem" vezes chance de "com ≤ x − 3":

| `x` (erros sem) | Chance de `x` | "Com" precisa ter no máximo | Chance disso | Produto |
|---:|---:|---:|---:|---:|
| 6 | 0,037 | 3 | 0,225 | 0,008 |
| 7 | 0,074 | 4 | 0,415 | 0,031 |
| 8 | 0,120 | 5 | 0,617 | 0,074 |
| 9 | 0,160 | 6 | 0,786 | 0,126 |
| 10 | 0,176 | 7 | 0,898 | **0,158** |
| 11 | 0,160 | 8 | 0,959 | 0,154 |
| 12 | 0,120 | 9 | 0,986 | 0,119 |
| 13 | 0,074 | 10 | 0,996 | 0,074 |
| 14 | 0,037 | 11 | 0,999 | 0,037 |
| 15 | 0,015 | 12 | 1,000 | 0,015 |
| 16 | 0,005 | 13 | 1,000 | 0,005 |

Os `x` de 3 a 5 e de 17 a 20 somam menos de 0,003. **O total é 0,802, ou 80%**: é a chance de o replay dar sinal quando o erro cai de 50% para 25%.

**Os dois "25%" que aparecem.** No mundo pequeno, "25%" é a chance de o "com" ter 25% de erro **por resposta**: uma **hipótese** escolhida para simular uma memória que corta o erro pela metade. Na tabela abaixo (queda mínima para 80%), o 25% **não foi escolhido**: foi o resultado de uma busca, fixando o "sem" em 50% e baixando o "com" até a chance de sinal chegar a 80%. Também há um "25%" que é só a chance de 2 erros em 2 respostas (50% × 50%).

**Por que não dá 100%.** Mesmo com a memória funcionando de verdade (50% para 25%), a diferença esperada é de 5 erros (10 sem, 5 com), mas cada contagem oscila e a diferença oscila em torno de 5 com um desvio de uns ±3 (raiz de 5 + 3,75). Em uns 20% das rodadas a sorte faz a diferença sair menor que 3 e o replay **perde** um efeito real. É o mesmo mecanismo do sinal à toa, no sentido contrário: a sorte cria uma diferença que não existe, ou apaga uma que existe. Só com efeitos bem maiores (queda de 40 pontos: 98%) ou com mais respostas a chance chega perto de 100%.

*Código (reprodução de todas as tabelas desta seção):*

```python
from math import comb

def chance_de_sinal(p_sem, p_com, n=20, corte=3):
    P = lambda k, p: comb(n, k) * p**k * (1 - p)**(n - k)
    return sum(P(x, p_sem) * sum(P(y, p_com) for y in range(0, x - corte + 1))
               for x in range(corte, n + 1))

chance_de_sinal(0.5, 0.25)           # 0.802  (verdadeiro positivo: efeito de 25 pontos)
chance_de_sinal(0.5, 0.5)            # 0.215  (falso positivo, pior caso)
max(chance_de_sinal(p, p) for p in [i / 100 for i in range(1, 100)])   # 0.215
```

### O que a conta garante e o que não

**Os dois erros do replay, com os nomes técnicos.** "Positivo" quer dizer "o replay deu sinal"; "falso" ou "verdadeiro" diz se a memória de fato funciona. Os nomes são do **replay**, e não do classificador do [passo 3](passo-3-classificador.md) (que tem a sua própria sensibilidade e precisão).

| Em palavras | Nome técnico | Definição |
|---|---|---|
| **sinal à toa** | **falso positivo** (erro tipo I) | o replay dá sinal, mas a memória **não faz nada** |
| **o que o replay enxerga com confiança** | **verdadeiro positivo** (sensibilidade, poder) | o replay dá sinal, e a memória **funciona** |

A taxa de falso positivo se calcula com a memória que não faz nada. A de verdadeiro positivo **muda com o tamanho do efeito** (para uma queda de 10 pontos é 44%, para 25 pontos 80%, para 40 pontos 98%, com 20 respostas, `D ≥ 3`, `sem` a 50%); por isso a segunda tabela abaixo dá a **menor queda para a qual a taxa de verdadeiro positivo chega a 80%**. O 80% é a convenção usual de poder estatístico, e não uma lei.

**Garante, sem hipótese sobre a taxa real: o pior caso do sinal à toa (falso positivo).** Se a memória não faz nada, a chance de o replay mostrar sinal é a mais alta quando a taxa de erro está perto de 50% (é onde as respostas mais oscilam) e menor nos extremos. Então vale, para **qualquer** taxa real (e respostas independentes), esta chance **máxima**:

| Corte | Pior caso do sinal à toa (falso positivo; taxa de 50%) |
|---|---:|
| 10 respostas, `D ≥ 3` | 13% |
| 20 respostas, `D ≥ 3` | **21,5%** |
| 20 respostas, `D ≥ 4` | 13,4% |
| 20 respostas, `D ≥ 5` | 7,7% |
| 40 respostas (2 passos somados), `D ≥ 6` | 10,9% |
| 60 respostas (3 passos somados), `D ≥ 9` | 6,0% |

Com taxas de 10% ou 90% o `D ≥ 3` em 20 passa só 9%; com 20% ou 80%, 16%; com 30% ou 70%, 19%.

**Não garante: quanto o replay pega de um efeito real (verdadeiro positivo).** Isso depende da taxa sem memória e do tamanho do efeito, que se desconhecem. O que se pode dizer é a **menor queda que o corte enxerga em 80% das vezes**, e ela varia pouco com a taxa sem memória (de 30%, 50% e 80%):

| Corte | Queda mínima para 80% de verdadeiro positivo (enxergada em 80% das vezes) |
|---|---|
| 10 respostas, `D ≥ 3` | uns 41 a 42 pontos percentuais |
| 20 respostas, `D ≥ 3` | uns 23 a 25 pontos |
| 20 respostas, `D ≥ 4` | uns 27 a 30 pontos |
| 20 respostas, `D ≥ 5` | uns 35 pontos |
| 40 respostas, `D ≥ 6` | uns 21 a 23 pontos |
| 60 respostas, `D ≥ 9` | uns 21 a 22 pontos |

Ou seja, o replay com 20 respostas e `D ≥ 3` tem **80% de verdadeiro positivo** para quedas de uns 25 pontos percentuais; uma queda menor passa só às vezes (a taxa de verdadeiro positivo é menor). Os números de 40 e 60 supõem a mesma taxa nos passos somados, o que é uma hipótese a mais.

### As tabelas com taxas inventadas (ilustração)

As duas tabelas abaixo usam taxas **escolhidas por mim para ilustrar** (80% e 50% sem memória; quedas para 60%, 40%, 20% e 5%). Elas **não são evidência** de que o corte "detecta bem": mostram só o que o corte produz **nesses mundos**. Como ler: as duas primeiras linhas (a memória não faz nada) mostram o sinal à toa; as demais, quanto de um efeito inventado se mantém.

**Com 10 respostas de cada lado** (a ideia inicial):

| Situação verdadeira | `D ≥ 3` | `D ≥ 4` | `D ≥ 5` |
|---|---:|---:|---:|
| a memória não faz nada (80% sem, 80% com) | 8% | 2% | 1% |
| a memória não faz nada (50% sem, 50% com) | 13% | 6% | 2% |
| reduz de 80% para 60% | 40% | 23% | 10% |
| reduz de 80% para 40% | 78% | 61% | 41% |
| reduz de 80% para 20% | 97% | 91% | 80% |
| reduz de 80% para 5% | 100% | 99% | 97% |

**Com 20 respostas de cada lado** (a adotada):

| Situação verdadeira | `D ≥ 3` | `D ≥ 4` | `D ≥ 5` |
|---|---:|---:|---:|
| a memória não faz nada (80% sem, 80% com) | **16%** | 8% | 4% |
| a memória não faz nada (50% sem, 50% com) | **21%** | 13% | 8% |
| reduz de 80% para 60% | 70% | 57% | 43% |
| reduz de 80% para 40% | 97% | 94% | 89% |
| reduz de 80% para 20% | 100% | 100% | 100% |
| reduz de 80% para 5% | 100% | 100% | 100% |

**O que as tabelas mostram (e o que não):**

- Quanto mais exigente o corte (`D ≥ 5`), menos memórias inúteis passam e mais pares bons se perdem. Isso vale em qualquer taxa.
- Com 20 respostas, o mesmo corte pega mais efeitos reais que com 10, mas aprova mais memórias inúteis. O número exato depende das taxas inventadas.
- `D ≥ 4` com 20 respostas tem um pior caso de sinal à toa (13,4%) praticamente igual ao da regra de 10 com `D ≥ 3` (13,2%), e enxerga quedas menores (27 a 30 pontos contra 41 a 42).

**Por que `D ≥ 3` em 20.** O 3 é uma **escolha de quanto risco aceitar**, e não sai de um dado. "Sem sinal" **adia** o par: errar para esse lado perde uma memória boa. Errar para o outro lado só gasta o piloto, que vem de qualquer forma e pega a memória que não faz nada. Por isso se aceitou um corte frouxo: **até uns 21% de sinal à toa** (o pior caso), em troca de enxergar quedas de uns 25 pontos. O custo do outro lado é que uma queda menor (por exemplo, de 80% para 70%) passa só às vezes: o replay serve para pegar o que funciona bem, e não o que funciona pouco. Quem preferir menos sinal à toa pode subir para `D ≥ 4` (pior caso 13%), ao custo de só enxergar quedas de uns 30 pontos.

**O corte depende do número de repetições.** A mesma diferença (1 resposta a cada 20) é sorte em 20 respostas e é confiável em 1000 (50 a menos em 1000). O corte marca o que, com tão poucas respostas, se distingue de sorte, e não o que é importante. São duas perguntas diferentes: *a diferença é real?* (estatística, depende do número de respostas) e *é grande o bastante para a memória se pagar?* (`e_min`, [passo 1](passo-1-ficha.md#eficácia-mínima-e_min-o-teste-de-viabilidade), e a eficácia medida, passo 9).

**Repetir se o resultado ficar duvidoso.** Só é válido se a regra de repetir estiver escrita antes de rodar e as duas rodadas forem somadas, com um corte mais exigente para o total. Repetir depois de ver o resultado e passar com o mesmo corte dobra o sinal à toa (de 8% para 18%, no caso de 10 respostas). Por isso se fixou 20 desde o início, em vez de repetir.

#### Quantos passos se reenviam no replay

Texto explicativo; o uso está no [passo 4](passo-4-sonda.md#quantos-passos-se-reenviam). Decidido em 16/12/2026: **até 3 passos por par, somados, com corte em proporção**.

**A dúvida.** O corte de 3 em 20 foi pensado para **um** passo. Um passo mede um só contexto; vários passos medem mais, mas pedem uma regra para juntar o resultado. Se a soma de 3 passos (60 respostas de cada lado) usasse o corte de 3, ele ficaria frouxo demais, porque uma diferença de 3 em 60 é sorte. O corte tem de valer **em proporção**: **3 a cada 20 respostas** (6 em 40, 9 em 60).

**As opções comparadas:**

| Opção | O que faz |
|---|---|
| **A** | reenvia 1 passo (20 contra 20, `D ≥ 3`) |
| **B** | reenvia até `k` passos, soma as respostas e aplica a queda de 3 a cada 20 respostas: `D ≥ 9` em 60 contra 60 (3 passos); `D ≥ 15` em 100 contra 100 (5 passos) |
| **C** | reenvia até `k` passos, aplica `D ≥ 3` em cada um, e o par tem sinal se pelo menos metade dos passos tiver (2 de 3; 3 de 5) |

**Chance de o par ter "sinal"** (cálculo exato com a binomial; respostas independentes, mesma chance de erro dentro de cada lado e **a mesma memória agindo igual em todos os passos**; as taxas verdadeiras são hipóteses para ilustrar):

| Situação verdadeira | A (1 passo) | B, 3 passos | B, 5 passos | C, 3 passos | C, 5 passos |
|---|---:|---:|---:|---:|---:|
| a memória não faz nada (80% e 80%) | 16% | 3% | 1% | 7% | 3% |
| a memória não faz nada (50% e 50%) | 21% | 6% | 2% | 12% | 7% |
| reduz de 80% para 60% | 70% | 76% | 81% | 79% | 84% |
| reduz de 80% para 40% | 97% | 100% | 100% | 100% | 100% |
| reduz de 80% para 20% | 100% | ~100% | ~100% | ~100% | ~100% |

**O custo.** Cada passo são 40 chamadas (20 sem e 20 com memória):

| Opção | Chamadas por par |
|---|---:|
| A | 40 |
| B ou C, 3 passos | 120 |
| B ou C, 5 passos | 200 |
| C, 5 passos, parando cedo | cerca de 125 a 155 |

Na C se pode reenviar passo a passo e **parar** assim que 3 passos tiverem sinal ou 3 não tiverem, porque o resultado já está decidido: o número esperado de passos fica entre 3,1 e 3,9, contra 5. Na B, que soma tudo, não há como parar cedo. *Ordem de grandeza, com números de exemplo da unidade sandbox (cerca de 8 mil tokens por passo):* 120 chamadas são uns 1 milhão de tokens por par e 200 são uns 1,6 milhão, perto de 3 execuções inteiras com a mediana do exemplo (549 mil tokens), contra as 30 execuções inteiras da sonda. Não é uma medida.

**O que se vê.**

- **A** aprova uma memória inútil em até uns 21% das vezes (o pior caso) e mede um contexto só. Serve se a sonda só tiver 1 ou 2 passos com erro.
- **B** tem o menor sinal à toa (1% a 6%) e funciona com qualquer número de passos, porque o corte é em proporção. Com 3 passos perde pouco no efeito pequeno (76% contra 81% com 5).
- **C** pega um pouco mais de efeito pequeno (79% e 84%), mas aprova mais memória inútil (3% a 12%) e **quebra com poucos passos**: com 2 passos, "pelo menos metade" vira "pelo menos 1" e o sinal à toa sobe para uns 30%. A C tem a vantagem de mostrar a **consistência** entre os passos e de poder parar cedo.

**Decisão: B com até 3 passos**, por custo menor (120 chamadas), sinal à toa baixo, adaptação a poucos passos e uma regra só. A consistência entre os passos não se perde: o resultado de cada passo é gravado, e o pesquisador decide, anotando o motivo. A C com parada cedo fica como alternativa.

**A conferir no trace real e no ambiente:**

1. o trace completo tem `model_input_messages` com o prompt de sistema (a base 3 não tem);
2. como o agente cria e chama o modelo (cliente e parâmetros), para o script usar o mesmo;
3. o formato da injeção da memória ([passo 0](passo-0-ambiente.md)): o replay com memória só roda depois de ele estar fechado (decidido em 16/12/2026);
4. quantos passos por par se reenviam.

Fontes: [memória no smolagents](https://huggingface.co/docs/smolagents/tutorials/memory), [como funciona o laço do agente](https://huggingface.co/docs/smolagents/conceptual_guides/react), [modelos](https://huggingface.co/docs/smolagents/reference/models), [LangGraph time travel](https://docs.langchain.com/oss/langgraph/use-time-travel).

## Em aberto

- Berger & Hsu (1996) — ler antes do pré-registro;
- fichamento do MERIT em texto completo (o desenho diz: antes de fixar o §5 do plano);
- detalhar bootstrap (resample por input), estrito × amplo da guarda de migração, a validação do classificador no piloto (amostra, leitores, kappa);
- decidir se `03-conceitos.md` absorve parte daqui ou fica como camada didática separada.

## 12. O que vai para o documento de [metodologia](metodologia.md) (mencionado aqui, explicado lá)

- **intervalo de Wilson** — como se calcula o intervalo de uma proporção e por que não o "de livro";
- **confiança de desenho × intervalo de estimativa** — os dois "95%" (a fórmula `1−(1−p)ⁿ` vs Wilson);
- **`ρ` e a fórmula `N = n·(1+(K−1)ρ)/K`** — decomposição de variância entre/dentro de inputs, Miller (2024), e por que `K` repetições rendem `K/(1+(K−1)ρ)` observações;
- **poder e o `n` por braço** — a conta com redução de 50%, 80% de poder e α repartido;
- **interseção-união e Holm** — por que o `p` do par é o maior dos dois e por que o α se reparte 1,7%/2,5%/5% (Berger 1982, Holm 1979; leitura pendente: Berger & Hsu 1996);
- **bootstrap** — como sai o intervalo da média/mediana/p90 sem assumir distribuição;
- **kappa** — a concordância entre leitores e o que ela não vê;
- **replay de passo** — o catálogo de discordâncias replay × execução (a mecânica já está na seção [Mecânica do replay de passo](#mecânica-do-replay-de-passo));
- **taxa por oportunidade** — denominador "chegou ao ponto do erro" e o caso "falhou antes";
- **a mecânica dos scripts de volumetria** — que tabelas cada um lê (`erros_lidos.csv`, `base_contagens.parquet`, `perfis/<unidade>/casos.csv`, `triagem_por_papel.csv`), como cruzam e o que cada saída significa;
- **o número fixo da sonda** — o `p_mín`, o viés de parar no primeiro erro e o teto `3/n` (escritos em 16/12/2026: ver [a seção](metodologia.md#tamanho-de-amostra-da-sonda-confiança-de-desenho)).

- ⚠️ **Análise de poder do Miller com o piloto só sem memória** (05/12/2026). A Eq. 9, `n = (z_{α/2} + z_β)² · (ω² + σ_A²/K_A + σ_B²/K_B) / δ²`, pede `ω² = Var(x_A) + Var(x_B) − 2Cov(x_A, x_B)` e `σ_B²`, do braço **com** memória. O piloto roda tudo sem memória: mede só o lado A. O paper manda estimar de dados anteriores, que não temos. Saídas: um lote com memória no piloto, nas mesmas entradas; ou manter a fórmula de duas proporções, supondo a redução de 50%. Leitura nossa, não do paper ([fichamento](../../literature/miller-2411.00640.md); [roadmap](roadmap.md#adendo--05122026-lacuna-na-análise-de-poder)).
- **Os 40% de reprodução** das tabelas de 13/11 são hipótese sem justificativa registrada; não entram em nenhum filtro. A sonda dá a primeira medida de `p`, e o piloto a que dimensiona o `n`.
