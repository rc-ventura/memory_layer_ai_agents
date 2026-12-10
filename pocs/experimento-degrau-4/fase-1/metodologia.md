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
8. **replay de passo** — a mecânica completa (congelar mensagens, bifurcar no passo `t`), os quatro tipos de "refazer", por que só o replay e a execução inteira servem, o dimensionamento das ~10 repetições por leva (escolha de ordem de grandeza para triagem, não conta de poder — o que dez leem e o que dez não leem), e o catálogo de discordâncias replay × execução (o que investigar quando os dois contam histórias diferentes);
9. **taxa por oportunidade** — denominador "chegou ao ponto do erro" e o caso "falhou antes";
10. **a mecânica dos scripts de volumetria** — que tabelas cada um lê, como cruzam e o que cada saída significa;
11. **os lotes da sonda** — como o primeiro lote é dimensionado com o `π` histórico como piso, por que `p > π` é a aposta segura no gatilho, e como os lotes se encadeiam (cada lote ou entrega o erro, ou entrega o teto `3/n`).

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

`P(≥1 erro em n) = 1 − (1−p)ⁿ ≥ 95%` ⟹ `n ≥ ln(0,05)/ln(1−p) ≈ 3/p`. Usa `p` (taxa de reprodução no gatilho), não `π` — os números 7/12/159 do relatório de volumetria usavam `π` porque assumiam sorteio da população; no gatilho o denominador é a taxa de o input voltar a errar.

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
- **replay de passo** — a mecânica completa (congelar mensagens, bifurcar no passo `t`), os quatro tipos de "refazer", por que só o replay e a execução inteira servem, e o catálogo de discordâncias replay × execução;
- **taxa por oportunidade** — denominador "chegou ao ponto do erro" e o caso "falhou antes";
- **a mecânica dos scripts de volumetria** — que tabelas cada um lê (`erros_lidos.csv`, `base_contagens.parquet`, `perfis/<unidade>/casos.csv`, `triagem_por_papel.csv`), como cruzam e o que cada saída significa;
- **os lotes da sonda** — o `π` histórico como piso do primeiro lote, por que `p > π` é a aposta segura, e o encadeamento (cada lote ou entrega o erro, ou entrega o teto `3/n`).

- ⚠️ **Análise de poder do Miller com o piloto só sem memória** (05/12/2026). A Eq. 9, `n = (z_{α/2} + z_β)² · (ω² + σ_A²/K_A + σ_B²/K_B) / δ²`, pede `ω² = Var(x_A) + Var(x_B) − 2Cov(x_A, x_B)` e `σ_B²`, do braço **com** memória. O piloto roda tudo sem memória: mede só o lado A. O paper manda estimar de dados anteriores, que não temos. Saídas: um lote com memória no piloto, nas mesmas entradas; ou manter a fórmula de duas proporções, supondo a redução de 50%. Leitura nossa, não do paper ([fichamento](../../literature/miller-2411.00640.md); [roadmap](roadmap.md#adendo--05122026-lacuna-na-análise-de-poder)).
- **Os 40% de reprodução** das tabelas de 13/11 são hipótese sem justificativa registrada; não entram em nenhum filtro. A sonda dá a primeira medida de `p`, e o piloto a que dimensiona o `n`.
