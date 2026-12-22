# Rascunho — Metodologia da fase 1 (o "como se calcula")

> Companheiro do [desenho](visao-geral.md) (o texto legível); a porta de entrada é o [checklist](checklist.md).
> Aqui vive o que o desenho só menciona: fórmulas, estimadores, incerteza, correções e a mecânica dos scripts.
> Destino final: `pocs/experimento-degrau-4/05-metodologia-fase-1.md` na branch `2026-11-11-pocs-experimentos-design`
> (o arquivo vazio será criado na migração — a pasta não existe em `main`).
> Itens prometidos pelo desenho: §12 do rascunho.
>
> **Revisto em 21/12/2026.** A estatística segue o **Miller (2024)** como critério ([fichamento](../../literature/miller-2411.00640.md), 🔎✅). A sonda e o replay de passo saíram do experimento; o texto deles (tamanho da sonda, "qualquer erro, segue", entradas repetidas, mecânica e regra do replay) está no histórico do git, commit `2892938`, neste arquivo. A fórmula `N = n·(1+(K−1)ρ)/K` deu lugar à Eq. 9 do Miller.

## O que este documento deve conter (lista do §12)

1. **a estatística pelo Miller** — erro-padrão pelo TCL sobre as entradas, score fracionário, pareamento, erro agrupado, formato de reporte (escrito abaixo);
2. **o tamanho do experimento pela Eq. 9** — os três ingredientes, a conta do JoogleAnalytics e o recálculo no fim do piloto (escrito abaixo);
3. **o piloto interno** — por que as execuções do piloto podem contar no final e com que regras (escrito abaixo);
4. **interseção-união e Holm** — por que o `p` do par é o maior dos dois, e a divisão do limite entre pares quando houver mais de um (Berger 1982, Holm 1979; **leitura pendente: Berger & Hsu 1996**);
5. **bootstrap** — só para a mediana e o p90 do custo (re-sorteio de entradas);
6. **kappa** — a concordância entre leitores e o que ela não vê;
7. **taxa por oportunidade** — denominador "chegou ao ponto do erro" e o caso "falhou antes";
8. **a mecânica dos scripts de volumetria** — que tabelas cada um lê, como cruzam e o que cada saída significa (escrito abaixo).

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

É o **único filtro da triagem** (05/12/2026). A pergunta: *se a memória evitasse **todos** os erros, ela se pagaria?* A melhor eficácia possível é `e = 100%`; substituindo no break-even (`e·π·s ≥ c`), o par só é viável se **`π·s > c`**, isto é, `e_min = c/(π·s)` **abaixo de 100%**. `π` (histórico, no período mais recente) e o custo do passo são medidos; o tamanho da memória e os passos perdidos são hipótese, então a conta vai em **faixa**: sai quem passa de 100% até no otimista; faixa que cruza 100% entra e o piloto decide; sem erro no período, não se calcula; unidade não minerada fica como candidata. O descarte vale sob essas entradas, e o `π` de hoje pode ser outro. *Exemplo (unidade sandbox, só para ilustrar):* num agente a conta dá cerca de 6% e o par entra; em outro dá cerca de 360% e sai. **Custo do experimento e orçamento não filtram aqui** (dependem da taxa de hoje e do total de entradas, que só saem do piloto).


### A estatística pelo Miller

Decidido em 21/12/2026: o critério estatístico é o do Miller (2024), *Adding Error Bars to Evals* (arXiv:2411.00640). As páginas são as do PDF v1. O que o paper diz sobre perguntas de uma avaliação, aqui vale para as **entradas** do agente: a transposição (entrada no lugar de pergunta, execução no lugar de resposta) é nossa, não do paper.

**1. A unidade é a entrada.** O score de uma entrada é `s_i = x_i + ε_i`: `x_i` é a chance verdadeira de a entrada `i` dar o erro, `ε_i` a oscilação de uma execução para outra (p. 2–3). As `K` execuções da entrada viram **uma média** (um score fracionário, por exemplo 2 erros em 5 = 0,4), e o erro-padrão se calcula **sobre as entradas**:

`SE = √( Var(s) / n )`  (Eq. 1, p. 3), com `n` = número de entradas.

Empilhar as `K·n` execuções como se fossem independentes é **inconsistente** (p. 5): várias execuções da mesma entrada não são sorteios independentes.

**2. Score fracionário: nada de Bernoulli.** Com `K` > 1 o score da entrada não é 0 ou 1; usar `√(s̄(1−s̄)/n)` (Eq. 2) nesse caso dá intervalos largos demais (p. 3). Usa-se a variância observada dos scores (Eq. 1).

**3. A variância em duas partes** (lei da variância total, p. 5):

`Var(µ̂) = ( Var(x) + E[σ²] / K ) / n`

- `Var(x)`, **entre entradas**: umas entradas são fáceis, outras difíceis. Só **mais entradas** (`n`) a reduzem;
- `E[σ²]`, **dentro da entrada**: a mesma entrada acerta numa execução e erra na outra. As **repetições** (`K`) a reduzem.

O critério de `K` do paper: quando `E[σ²]/K ≪ Var(x)`, repetir mais quase não muda o erro-padrão (p. 5). O paper **não dá um número**; no exemplo dele (score 0/1, dificuldade uniforme) a redução é de 1/3 com `K` = 2, 1/2 com `K` = 4, 5/9 com `K` = 6, e nunca passa de 2/3.

**4. Comparar dois braços: pareado por entrada** (§4.2, Eq. 7, p. 7–8). Para cada entrada, a diferença `d_i = s_sem,i − s_com,i`; a estimativa é a média dos `d_i` e o erro-padrão é `√(Var(d)/n)`. O pareamento tira da conta a dificuldade da entrada, desde que os dois braços concordem sobre quais entradas são difíceis (p. 8). Na comparação pareada, a parte "entre entradas" que sobra é o `ω²`, o quanto **o efeito** muda de uma entrada para outra (abaixo).

**5. Entradas em famílias: erro-padrão agrupado** (§2.2, Eq. 4 e Eq. 8, p. 4 e 8). Se as entradas vêm em grupos relacionados (por exemplo, várias tarefas sobre o mesmo processo), elas não são independentes, e o erro-padrão é calculado por grupo. O que é uma família no agente ainda está em aberto ([passo 2](passo-2-entradas.md#como-montar-na-prática-)).

**6. TCL, não bootstrap, para médias** (p. 3): "consideramos o bootstrap desnecessário, a menos que se use um esquema de amostragem ou um estimador complicado". Aqui: as taxas e a média de tokens saem pelo TCL; a **mediana e o p90** do custo, que são estimadores complicados, por bootstrap que re-sorteia **entradas** (nunca execuções soltas; Cameron & Miller 2015).

**7. Temperatura não se mexe** (§3.3, p. 6): o agente roda com os parâmetros de produção.

**8. Como reportar** (p. 3 e Tabela 5, p. 8; a recomendação de reporte está na [leitura do Rafael](../../literature/miller-2411.00640.md#leitura-do-rafael-21122026)): toda média com o **erro-padrão entre parênteses** e o **`n`** ao lado; cada comparação pareada com **diferença, erro-padrão, intervalo de 95% e a correlação** entre os braços.

**O limite que o paper declara:** as fórmulas supõem "muitas perguntas" (p. 3). Com umas dezenas de entradas, o TCL tende a subestimar a incerteza (Bowyer et al. 2025, arXiv:2503.01747, sem fichamento). Fica anotado como ressalva do resultado.

### O tamanho do experimento pela Eq. 9

A Eq. 9 do Miller (§5, p. 9) responde: **quantas entradas são precisas para enxergar um efeito do tamanho que interessa, sem confundir com sorte?**

`n = (z_{α/2} + z_β)² · ( ω² + σ_A²/K_A + σ_B²/K_B ) / δ²`

**Os três ingredientes:**

| Ingrediente | Símbolo | No experimento |
|---|---|---|
| o efeito que se quer enxergar | `δ` | **uma queda de 1/4** da taxa sem memória: `δ` = `π`/4; **reserva de 1/3** (`δ` = `π`/3) se a conta não couber no orçamento. **Escolha do desenho** (21/12/2026), não medida — o porquê está logo abaixo |
| o ruído | `ω²`, `σ_A²`, `σ_B²` | `σ_A²` e `σ_B²`: o quanto a mesma entrada oscila, sem e com memória; `ω² = Var(x_A) + Var(x_B) − 2·Cov(x_A, x_B)`: o quanto o efeito da memória muda de uma entrada para outra. **Medidos no piloto** |
| a confiança | `α`, `β` | 5% de sinal à toa (bilateral) e 80% de poder; com um agente só, sem divisão entre pares |

A forma da conta: **entradas = confiança × ruído ÷ efeito²**. O efeito entra ao quadrado: um efeito com metade do tamanho pede **4 vezes** mais entradas.

**Por que uma queda de 1/4 (decidido em 21/12/2026).** As perguntas do experimento são duas: a memória reduz o erro? E compensa o custo? A régua da segunda é o `e_min`, que no JoogleAnalytics fica entre **6% e 22%**, do cenário otimista ao pessimista ([volumetria, Tabela 3](../04-relatorio-volumetria.md#L100)). Uma queda de 1/4 (25%) fica **acima até do pior cenário**: se o experimento a enxergar, a memória se paga em qualquer cenário. Enxergar quedas menores, entre 6% e 22%, custaria de ~2.400 a ~8.400 execuções, caro demais para um primeiro experimento. A primeira escolha, "cortar pela metade", só enxergava memórias muito fortes, e uma memória que corta 25% já compensa.

⚠️ **Ressalva (21/12/2026, a decidir):** a faixa de 6% a 22% foi calculada com a taxa histórica de julho–agosto (`π` = 35%). Como `π` está no denominador do `e_min`, com a taxa de agosto (13%) a faixa sobe para ~16% a ~59%, e uma queda de 1/4 deixa de ficar acima do pior cenário. O `e_min` que vale é o recalculado no [passo 6](passo-6-tamanho.md), com o `π` e o `s` de hoje ([roadmap](roadmap.md#passo-4--pré-registro-antes-do-piloto)).

**O orçamento (decidido em 22/12/2026, pelo tutor): no máximo 1.000 execuções no experimento inteiro, somando os três braços**, com as 300 do piloto dentro. Com `K` = 5, são ~66 entradas. Pela tabela abaixo (ruído suposto), a queda de 1/4 só cabe com a taxa de hoje de ~38% ou mais, e a de 1/3 com ~25% ou mais. Pela conta inversa (a Eq. 10 do Miller, p. 10: com `n` fixo, o menor efeito visível), as 1.000 execuções enxergam quedas de ~24% com a taxa de 40%, ~26% com 35%, ~33% com 25%, ~38% com 20% e ~49% com 13%.

**A reserva de 1/3.** Se, no fim do piloto, a conta para 1/4 passar do orçamento, o experimento mira 1/3 (33%): fica mais barato e deixa de enxergar quedas entre 25% e 33%. A troca depende só da taxa sem memória e do orçamento, nunca do efeito visto no piloto, e está escrita antes do piloto ([passo 4](passo-4-pre-registro.md)). **Se nem a reserva couber (decidido em 22/12/2026):** roda-se o teto de 1.000 execuções mesmo assim, e antes de rodar o resto declara-se a menor queda visível com elas, pela conta inversa (Eq. 10 do Miller, p. 10, na forma pareada): `δ_min = (z_{α/2} + z_β) · √( Var(d̂) / n )`, com `n` ≈ 66 entradas e `Var(d̂)` medida no piloto; a queda relativa é `δ_min ÷ π`. Só entram a taxa sem memória e o ruído, nunca o efeito visto. Com 13%, essa queda fica perto de 50%: uma memória forte aparece; uma que corte 25% a 30% dá "inconclusivo para quedas menores que essa". Descartado: trocar de alvo, porque os outros pares erram ainda menos (1,9% e 2,9%) ([passo 6](passo-6-tamanho.md)).

**Desenho fixo, sem segunda etapa (decidido em 21/12/2026).** Comparou-se com um desenho em duas etapas (rodar, olhar e, se der inconclusivo, rodar mais), que exige dividir o limite de 5% entre as duas olhadas: com 5% em cada uma, o sinal à toa total sobe para 8,3% (simulação de 21/12, [`contas/duas_olhadas.py`](../contas/duas_olhadas.py); as divisões de Pocock e de O'Brien e Fleming o trazem de volta a 5%). As duas etapas só economizam quando a memória funciona muito; o desenho fixo é mais simples de rodar e de defender.

**O `ω²` com três entradas (números inventados):**

| Entrada | Sem memória | Com memória (mundo 1) | Efeito | Com memória (mundo 2) | Efeito |
|---|---:|---:|---:|---:|---:|
| A | 60% | 30% | −30 | 0% | −60 |
| B | 30% | 15% | −15 | 30% | 0 |
| C | 0% | 0% | 0 | 0% | 0 |

No mundo 1 a memória corta pela metade em toda entrada: o efeito varia pouco, `ω²` pequeno, e repetir rende muito. No mundo 2 ela só funciona na entrada A: `ω²` grande, e só entradas novas ajudam.

**A conta no JoogleAnalytics** (erro do `pandas`, entradas sorteadas, `K` = 5, hipóteses; [`contas/miller_eq9.py`](../contas/miller_eq9.py)). Antes do piloto o ruído é hipótese: o script supõe a chance de erro de cada entrada espalhada em torno da taxa média (correlação intraclasse de 0,2 a 0,5; vale o maior número) e a memória cortando na mesma proporção em toda entrada (o mundo 1). A taxa de hoje só o piloto mede; 35% é a de julho–agosto e 13% a de agosto, na volumetria:

| Taxa sem memória (`π`) | Queda de 1/4: entradas · por braço · total (3 braços) | Reserva, queda de 1/3: entradas · por braço · total |
|---:|---:|---:|
| 40% | ~61 · ~306 · ~920 | ~35 · ~173 · ~520 |
| **35%** (julho–agosto) | **~75 · ~373 · ~1.120** | ~42 · ~211 · ~630 |
| 25% | ~118 · ~589 · ~1.770 | ~66 · ~331 · ~990 |
| 20% | ~155 · ~777 · ~2.330 | ~87 · ~436 · ~1.310 |
| **13%** (agosto) | **~257 · ~1.284 · ~3.850** | ~144 · ~720 · ~2.160 |

Quanto menos o agente erra, mais execuções: a queda de 1/4 de uma taxa menor é uma diferença menor em pontos (8,75 pontos com 35%; 3,25 com 13%), e a diferença entra ao quadrado. A taxa não barra o experimento (só o "nenhum erro" barra); quem barra é o orçamento.

O piloto (20 entradas, 100 execuções por braço) é a primeira parte de qualquer um desses totais ([passo 5](passo-5-piloto.md#de-onde-vêm-o-20-e-o-5)).

**No fim do piloto, a conta com o ruído medido [derivação nossa].** Como o piloto e o resto usam o mesmo `K` = 5, não é preciso separar `ω²` de `σ²`: a variância das diferenças por entrada observada no piloto, `Var(d̂)`, já é o termo `ω² + σ_A²/5 + σ_B²/5` da Eq. 9. Então:

`total de entradas = (z_{α/2} + z_β)² · Var(d̂) / δ²`,  com `δ` = 1/4 da taxa sem memória medida no piloto (ou 1/3, pela reserva).

Calcula-se para as duas comparações (memória × sem memória, memória × placebo) e vale **a maior**, porque o veredito exige as duas ([múltiplos testes](#múltiplos-testes-estrutura-do-veredito)). Separar `ω²` de `σ²` (apêndice C, p. 13–14, dividindo por `K − 1`) só serve para saber o que mudaria com outro `K`. O Miller pede que esses dados tenham `K` "muito maior que 1" (p. 13); o 5 está abaixo do que o paper sugere, e por isso a ressalva do piloto pequeno vale também aqui.

### O piloto interno

Decidido em 21/12/2026: as execuções do piloto **contam** no experimento final. É o desenho de **piloto interno** dos ensaios clínicos: o começo do ensaio serve de piloto, e no fim dele recalcula-se o tamanho (Wittes & Brittain 1990). O recálculo pela variância pode inflar um pouco o sinal à toa; calculado **sem separar os braços**, não infla (Kieser & Friede 2003). As duas referências estão em 📝 (só referência e resumo conferidos; [literatura](literatura.md)). **O desenho calcula separado por comparação** (decidido em 21/12/2026, abaixo), então essa pequena inflação fica como ressalva: a simulação abaixo usa tamanho fixo e não a mede.

**O que estraga o resultado não é reaproveitar: é deixar o efeito visto no piloto decidir se o par segue.** Simulação (memória inútil, taxa de 30%, 20 entradas de piloto e 60 de final, `K` = 3, teste pareado, limite de 5%; [`contas/reuso_piloto.py`](../contas/reuso_piloto.py)):

| O que se faz com o piloto | Sinal à toa |
|---|---:|
| descartar | 5,4% |
| reaproveitar, sem o piloto decidir nada pelo efeito | 5,3% |
| reaproveitar, mas só seguir se o piloto mostrou queda | 9,2% |

**As regras** ([passo 5](passo-5-piloto.md#o-tamanho-do-experimento-sai-no-fim-do-piloto)): o piloto não decide se o par segue pelo efeito; o recálculo usa só o ruído e a taxa sem memória; o total nunca fica abaixo das 20 entradas do piloto. A primeira se garante pelo script do piloto, que imprime só a taxa sem memória, o ruído e o custo, e guarda os resultados por braço num arquivo que só se abre no passo 8 (decidido em 21/12/2026; [passo 5](passo-5-piloto.md#o-tamanho-do-experimento-sai-no-fim-do-piloto)). O ruído se calcula separado por comparação (a variância das diferenças por entrada, como a Eq. 9 pede), e o script imprime só esse número; misturar os braços, como em Kieser & Friede, foi descartado (decidido em 21/12/2026; o porquê no [passo 5](passo-5-piloto.md#o-tamanho-do-experimento-sai-no-fim-do-piloto)). No fim, a análise roda também **sem as 20 entradas do piloto**, como conferência: mesmo arquivo, nenhuma execução a mais, comparando queda e intervalo; o veredito é sempre o da análise com todas as entradas (decidido em 21/12/2026; [passo 8](passo-8-medir.md)).

### Múltiplos testes (estrutura do veredito)

Não vem do Miller, que não trata de vários testes; complementa-o.

- dentro do par, o veredito exige vencer **os dois** contrastes (memória > sem; memória > placebo) → interseção-união: o p-valor do par é o **maior** dos dois (Berger 1982; a opção A' depende de Berger & Hsu 1996 — pendente de leitura antes do pré-registro);
- **com um agente só** (o experimento de agora, decidido em 21/12/2026) o limite de 5% não se divide. Quando os pares de erro raro voltarem, o limite se reparte por Holm entre os pares (o menor p-valor enfrenta 5% ÷ número de pares; com três pares: 1,7% / 2,5% / 5%);
- no JoogleAnalytics, o erro do `json` é medida informativa, fora do teste;
- placebo × sem memória: só descritivo (sanity check), fora da correção.

### Custo medido × custo previsto

`e_min` usa `c`, `π`, `s` previstos (álgebra). O custo líquido medido é conferência empírica: `média(com_memória) − média(sem_memória)` (custo real), `com − placebo` (economia dos passos evitados), `placebo − sem` (≈ `c`, cheque do placebo). A **média** sai pareada por entrada, com erro-padrão pelo TCL (Miller); a **mediana e o p90**, por bootstrap que re-sorteia entradas (as `K` repetições de uma entrada não são independentes).

### Literatura técnica (onde cada peça se ancora)

Cada peça do desenho descansa em maquinário metodológico estabelecido; a contribuição é a **montagem contextual** (avaliar memória de agentes), não uma técnica estatística nova:

| Peça do desenho | Ancoragem |
|---|---|
| **erro-padrão sobre as entradas, score fracionário, pareamento, erro agrupado, tamanho pela Eq. 9, reporte** | Miller (2024), arXiv:2411.00640 (fichamento 🔎✅, lido pelo Rafael em 21/12/2026) |
| **piloto interno** (o piloto conta no final; recálculo do tamanho pela variância) | Wittes & Brittain (1990), *Statistics in Medicine* 9; Kieser & Friede (2003), *Statistics in Medicine* 22 — 📝 |
| **sorteado por padrão, gatilho no erro raro** — eficácia medida nos "casos" (inputs que já erraram), incidência `π` e custo na população | desenho **caso-controle**: Cornfield (1951); *choice-based sampling* em econometria: Manski & Lerman (1977); viés de eventos raros: King & Zeng (2001) |
| **bootstrap agrupado por input** (só mediana e p90) | *cluster bootstrap*: Cameron & Miller (2015), *A Practitioner's Guide to Cluster-Robust Inference*, J. of Human Resources |
| **Holm + interseção-união** (o `p` do par = maior dos dois; α repartido entre pares) | Holm (1979) — fichamento `pocs/literature/holm-1979.md`; Berger & Hsu (1996) — **pendente de leitura antes do pré-registro** |
| **reexecução de agente / estabilidade** (`pass^k`, métrica secundária) | Yao et al. (2024) — τ-bench |
| **TCL com poucas entradas** (a ressalva) | Bowyer et al. (2025), arXiv:2503.01747 |
| **custo estocástico** | Cost-of-Pass: Erol et al. (2025), arXiv:2504.13359; TCA (arXiv:2609.23790); Token Reduction Is Not Cost Reduction (arXiv:2607.12161); Measuring the Wrong Number (ACM, DOI 10.1145/3843282.3844423) |
| **precedente do pacote** — bootstrap + pareamento + Holm num protocolo de memória | MERIT: Mishra & Mishra (2026), arXiv:2609.05441 — **fichamento em texto completo pendente** (o desenho exige antes de fixar o §5 do plano) |

## Em aberto

- Berger & Hsu (1996) — ler antes do pré-registro;
- fichamento do MERIT em texto completo (o desenho diz: antes de fixar o §5 do plano);
- fichamento de Wittes & Brittain (1990) e Kieser & Friede (2003), se o piloto interno precisar ser defendido além do resumo;
- o que é uma família de entradas no JoogleAnalytics (decide se o erro-padrão é agrupado);
- simular o sinal à toa com o tamanho recalculado pela variância separada por comparação (a simulação do piloto interno usa tamanho fixo);
- detalhar o estrito × amplo da guarda de migração e o kappa da validação do classificador no piloto (amostra, leitores e acerto mínimo decididos em 21/12/2026, [passo 5](passo-5-piloto.md#o-que-o-piloto-mede));
- decidir se `03-conceitos.md` absorve parte daqui ou fica como camada didática separada.
