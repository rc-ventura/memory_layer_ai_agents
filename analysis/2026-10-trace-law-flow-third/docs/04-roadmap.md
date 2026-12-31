# Roadmap — o backlog numerado da base 3

> Códigos e siglas: [glossário](../../glossario.md). O schema deste roadmap (o mesmo de todos) está em
> [`../../plano-atual.md`](../../plano-atual.md); as decisões em vigor, em [`../../decisoes.md`](../../decisoes.md); o que
> atravessa as bases, em [`../../roadmap-transversal.md`](../../roadmap-transversal.md). Os números são estáveis: um
> item feito é marcado `[x]` e desce para "Fechado" com a prova, sem mudar de número. **Os números deste arquivo são da
> base 3**; de fora, cite como `b3 #N` (o "roadmap #N" sem prefixo, nos docs antigos, é o da base 1).

Contexto: [relatório](02-relatorio-achados.md) da rodada `observada_609c947b15295c84` (14/10, a v2, depois do Ajuste 18; na v1, `3f9c…`, `b4fcc77…` e `0d23103…`) e
[limitações medidas](03-procedimento-validacao.md#4--limitações-da-extração-v1-medidas). Atualizado em 18/11/2026 (branch `2026-11-09-mineracao-residual`): **#5 fechado**, o resíduo fica em 314 erros com motivo. Antes, em 16/10/2026, noite
(branch `2026-10-16-base3-comparar-rodadas`): esquema da memória 0.2, o localizador da base 3 (#44, Ajuste 19); a parte específica da mineração vira script (Ajuste 20); **#42 fechado**: no ambiente da base a `96958e65…` não muda
nenhum número da `609c…` (o arquivo que parecia ausente era um caminho de 260 caracteres que o script não abria).
**A ordem do que falta** (decisões antes da rodada nova, conferência no ambiente da base, gráficos migráveis, pedido ao tutor,
primeira mineração): a seção [Plano de evolução](#plano-de-evolução-1610-a-ordem-do-que-falta), de 16/10.

## O plano de adaptação: feito e pendente

O plano era levar a base 3 (só os erros, em parquet) para o método das bases 1 e 2, em Python, com o painel no fim.

| Fase | Situação | O que foi feito / o que ficou |
|---|---|---|
| **0** · Conferir o que já existia | **Feita** | Código e schema do parquet conferidos; o código passou a existir nos dois ambientes |
| **1** · Base do pipeline, verificada na base 1 | **Feita** | A query da base 3 reescrita em Python (`validacao/porta_query_v1.py`) e comparada erro a erro com o pipeline da base 1: 498 erros, 415 na mesma unidade, 83 pendentes, 0 em unidade errada. Sem `analysis/etl/` próprio, sem `base.json`, sem `seguidor` opcional: o modo observado cobre |
| **2** · Rodar a base 3 | **Feita, com um resto** | Rodada oficial `0d23103…` (76% classificados) e, depois do Ajuste 17, `3f9c2806…` (14/10): 94% classificados; na v2 (Ajuste 18), `609c947b…` (14/10): **97,5% classificados**, 10 candidatas, 1 sinal de harness, resíduo 1,9%. O corte de texto acabou com a v2 (#14 fechado) |
| **3** · Depois do erro, custo, versão; suspeitas e protocolo | **Em parte** | Há o gráfico e os perfis do que vem depois do erro, por candidata. **Pendente:** custo da janela completa, unidade por versão → #15; suspeitas e protocolo por papel, mês e versão → #16 |
| **4** · Relatório e pedido de dados | **Feita** | `01` a `05` em `docs/` |
| **5** · Kit e auditoria independente | **Não feita** | → #17 |
| **6** · Painel e relatório | **Feita, auditada e rodada** | `executar.py relatorio`: parte 1 (os erros, 10 gráficos) e parte 2 (as taxas, 10 gráficos), auditados um a um e refeitos em 15–16/10 (#36, #40, fechados), lidos na rodada `96958e65`. Antes: 7 gráficos de leitura (#8–#10), refeitos em 14/10 para a `609c…` (#33) |
| **7** · Quando a v2 e a agregada chegarem | **Chegaram, conferidas e a v2 rodada** (#26, #31) | A v2 é a v1 sem o corte de texto; as contagens são o pedido A atendido, com a junção exata; rodada `609c…`: 97,5% classificados, 749 pendentes. O relatório foi migrado para ela (#33). **Pendente:** as taxas (#32) e B e C reescritos (#2) |
| **Documentos gerais** (glossário, livro-razão, `analysis/README`, `kit.md`) | **Não feita** | → #18 |
| **Teste de equivalência** `triagem_observada` × `bp.triagem` na suíte | **Só como script** | → #19 |

## Plano de evolução (16/10): a ordem do que falta

Em 15/10 as correções da auditoria dos gráficos (#36, parte 2; #40, parte 1) foram aplicadas no código (`51a9d15`) e
conferidas numa rodada de teste (a base 1 pela porta da query da base 3); 183 testes. Esta seção é a **ordem** e o
**passo a passo**, em cinco etapas; cada linha aponta para o item do backlog, que é onde se marca `[x]` com a prova.

- [x] **0** · Commit das correções de 15/10 → `51a9d15`
- [x] **1** · Decisões D1–D6 fechadas com o Rafael e aplicadas → #41, `b56204c`
- [x] **2** · Rodada nova no ambiente da base (`observada_96958e65cb7e615a`) e conferência gráfico a gráfico → #36 e #40 fechados (16/10); a comparação por hash com a `609c…` fechou no #42 (16/10)
- [ ] **3** · Gráficos da base 1 que já têm dado: duração por assinatura, global × papel, posição na trajetória → #43
- [ ] **4** · Pedido ao tutor reescrito e apresentação → #2, #11
- [ ] **5** · Mineração: localizador da memória → kit mínimo → registro do `try/except` → piloto do inventário do sandbox → #44, #17, #28, #12

**Onde estamos (16/10, fim do dia):** etapas 0–2 feitas — os 20 gráficos das duas partes foram auditados, refeitos,
lidos pelo Rafael na rodada `96958e65` e ajustados (`9dfb729`, `762527f`; o relatório não quebra mais no Windows com o
`.md` aberto, `f9cab0c`). Ficam **ajustes gerais de forma**, menores, que o Rafael lista quando rever o relatório
(#45 g), e as contagens e decisões do #45. **A ordem a seguir:**
1. **#42, feito (16/10):** o `comparar_rodadas.py` corrigido, no ambiente da base, saiu com "nenhum número mudou e as
   conferências fecham" (Etapa 2, passo 2);
2. **etapa 4 (#2, #11)** — o pedido ao tutor: os gráficos estão prontos e o `05` está desatualizado (descreve o pedido A
   como "a enviar"); é o que destrava os gráficos que ainda faltam dado e é a etapa que depende de outra pessoa, então
   quanto antes sair, antes volta;
3. **em paralelo, o que só pede uma decisão do Rafael:** o localizador da memória (#44), que abre a etapa 5, e as decisões
   do #45 (o asterisco; OBP × OBF);
4. **etapa 3 (#43)** — começa pela conferência do `step_number` na base 1 (aqui, sem o ambiente da base), que decide se a posição
   na trajetória migra ou vai para o pedido;
5. **etapa 5** — kit mínimo (#17), registro do `try/except` (#28) e o piloto do inventário do sandbox (#12).

### Etapa 1 · As decisões antes de rodar o relatório novo (#41)

**"Rodar" são dois comandos, com custo diferente.** `executar.py analisar` refaz a **rodada** (classificação, tabelas,
genealogia, perfis): é lento e, como o código mudou, gera um **identificador novo** — tudo o que muda a rodada tem de estar
decidido antes dele, senão roda duas vezes. `executar.py relatorio` só **lê** a rodada e desenha as duas partes: é rápido e
se repete à vontade. Por isso nenhuma decisão impede rodar hoje (o código tem um comportamento provisório em cada uma),
mas **D4 e D5 mexem na rodada** (fechar antes do `analisar`) e **D1, D2, D3 e D6 só no relatório** (podem vir depois da
rodada).

| # | Gráfico | O problema, em uma frase | Opções | Recomendação | Muda |
|---|---|---|---|---|---|
| D1 | Taxa de erro por mês (parte 2) | Novembro tem 446 passos: o 7,2% dele parece tão firme quanto o 15,7% de agosto (111 mil passos), e não é; os erros vêm em sequência na mesma execução, então a incerteza real é maior que a da conta simples | (a) faixa binomial (fácil, subestima por causa da sequência); (b) faixa por reamostragem de execuções (honesta, mais código e explicação); (c) mês com menos de 1.000 passos em cinza, sem estatística | **(c)** — simples de explicar ao tutor e a mesma régua do D2; (b) quando houver a taxa por papel e mês (#37) | relatório |
| D2 | Taxa por unidade e mês (parte 2) | (i) "por 1.000 passos" confundiu ("71,9 é %?"); em %, quase metade das células vira "<0,1%"; (ii) o limite de "mês com poucos passos" (cinza e fora da cor; hoje provisório em 1.000) | (i) % com 2 casas ("0,72%") ou manter por 1.000 com "≈ 10× o valor em %"; (ii) 1.000 passos (só nov/25 sai) ou 3.000 (nov e dez saem) | **% com 2 casas** (uma unidade só no relatório, como a taxa por mês) e **1.000 passos** (o mesmo do D1) | relatório |
| D3 | Prioridade (parte 2) | O gráfico ordena os papéis "para reduzir erros" (todos os tokens em erro, inclusive harness e infra); para memória, o critério é o teto (só as candidatas) | (a) segundo painel "para memória"; (b) não acrescentar | **(b)** — o teto por papel já está no gráfico do gasto por papel; repetir quebra "um insight por gráfico" | relatório |
| D4 | Genealogia (parte 1) | (i) os nós pequenos se amontoam; (ii) as colunas "unidade" e "destino" são 1 para 1 — a segunda repete a primeira com o nome da lição | (i) agrupar a cauda (< ~30 erros) em "outros" ou não; (ii) juntar as duas colunas ("lição (U_…) · decisão") ou manter | (i) **não agrupar** (a decisão de 24/09, seguir cada balde até o destino, continua; rever com a figura); (ii) **juntar** | rodada (a genealogia é desenhada no `analisar`) |
| D5 | O que vem depois do erro (parte 1) | Só as 10 candidatas; "erro é erro" pede todas (o `try/except`, a resposta sem bloco de código, o resíduo também têm cascata) | (a) o perfil inteiro de toda unidade (pesado; `perfil_unidade` recusa não-candidata); (b) uma tabela só de contagem na rodada: unidade × "o que vem depois" × "o seguinte é final" | **(b)** — a mesma conta do perfil, sem os casos; entra na mesma rodada nova | rodada |
| D6 | Concentração de custo (parte 2) | Pôr o índice de Gini (um número de 0 a 1 que resume a concentração) | no título / só no "Como ler" / não | **não** — "10% das execuções levam 64% do gasto" diz o mesmo sem pedir que o leitor aprenda um índice | relatório |

**Decidido em 16/10 e aplicado (`b56204c`; [`decisoes.md`](../../decisoes.md)):** D1 nenhuma faixa nem cor — o título se
apoia em meses grandes e o painel de cima já mostra o tamanho de cada mês (só uma frase no "Como ler"); D2 % com 2 casas e
mês com menos de 1.000 passos no sistema em cinza, fora da cor (nenhum erro sai da conta); D3 **(a)**, dois painéis, um
insight por painel (para reduzir erros | para memória); D4 como recomendado; D5 **(b) com duas extensões** — a unidade do
erro seguinte (a matriz de transição, que mostra se o agente repete o erro ou esbarra em outro) e o perfil sob demanda de
qualquer unidade (`executar.py analisar --perfil-investigacao <unidade>`, para os roteiros #3, #4, #5 e #6); D6 sem Gini.
Na rodada de teste da base 1, as transições já aparecem (ex.: explicação solta no código → a mesma unidade em 61% dos
erros; resposta sem bloco de código → explicação solta em 21%). 185 testes.

**Também antes do `analisar` (conferência, não decisão):** a genealogia tem "Protocolo do harness 4.591" na família e
`H_bloco_code` 4.592 na unidade — um erro de outra família entra nessa unidade; olhar no `genealogia_arestas.csv` da
rodada `609c…` as arestas que chegam em `harness_bloco_code` e trazer a contagem por família. **D4 e D5 no código:** coluna única em
`genealogia_sankey.render_png`; tabela `consolidacao_depois_unidade.csv` (`mineracao_observada.depois_por_unidade`), lida
por `figuras_painel.depois_do_erro`; testes: soma = todos os erros e, nas candidatas, igual ao perfil.

### Etapa 2 · Rodada nova no ambiente da base e conferência (#42)

1. `executar.py analisar` (id novo) e `executar.py relatorio --rodada <nova>`.
2. **A rodada nova não muda nenhum número** (decidido em 15/10): `validacao/comparar_rodadas.py` (escrito em 16/10)
   compara os SHA-256 dos artefatos dos dois `manifesto.json`. O que tem o mesmo hash não se abre; um CSV diferente é
   classificado (só colunas novas, só `rodada_id`, só a ordem das linhas, ou conteúdo diferente, com quantas linhas, nunca
   quais). Sai com 0 se nada mudou e com 1 e a lista do que não fechou, se não. No ambiente da base, da raiz:
   ```bash
   uv run python analysis/2026-10-trace-law-flow-third/pipeline/validacao/comparar_rodadas.py \
       --antes 609c947b15295c84 --depois 96958e65cb7e615a
   ```
   (a fonte para o gasto por papel é a v2 em `data/`, sozinha; outra, com `--fonte`)
   **Ensaio na base 1 (16/10):** a mesma fonte pela porta da query, com o código da `609c…` (`16bb4a6`) e o atual.
   Resultado: resumo 0 de 26 campos diferentes; 81 artefatos com o mesmo hash, inclusive os CSVs de erros, cobertura,
   triagem e `genealogia_arestas.csv` (a D4 só mudou o desenho). Novos só `consolidacao_unidade_papel_tokens.csv` e
   `consolidacao_depois_unidade.csv`. Nos perfis, `casos` e `amostra_investigacao` diferem só no `rodada_id`, e o
   `perfil` ganhou só a coluna `finalidade`. Mudou ainda o `genealogia_observada.png`, como esperado. Saída 0. No ambiente da base espera-se o mesmo padrão.

   **No ambiente da base (16/10):** mesma fonte (`908aa005…`, v2), os mesmos 4 arquivos de código mudados e o resumo
   do manifesto igual (29 campos, nenhum diferente). Mas `perfis/U_campo_inexistente/amostra_investigacao.csv` não tem
   mais o hash do manifesto **nas duas rodadas**. Como o `conferir` confere todos os hashes no fim da gravação, e as
   duas passaram, o arquivo mudou ou sumiu depois. Nessa versão o script parava ali, e o resto não foi comparado.

   **Pendência (para fecharmos):**
   - [x] levar o script de `6909c21` para o ambiente da base e rodar de novo (16/10): o arquivo aparece **ausente nas
     duas rodadas**, e todo o resto fecha — resumo 29 campos, 0 diferentes; 76 artefatos com o mesmo hash; 2 novos;
     a genealogia como figura diferente; `casos.csv` (10 unidades) e `amostra_investigacao.csv` (as outras 9) diferem só
     no `rodada_id`; `perfil.csv` só com a coluna nova `finalidade`; as tabelas novas conferem com o resumo e a fonte.
   - [x] achar a causa: **o arquivo não sumiu; foi o script que não o achou.** No ambiente da base o repositório está dentro do
     OneDrive, e o caminho completo de `perfis/U_campo_inexistente/amostra_investigacao.csv` tem 260 caracteres — o
     único da rodada que chega ao limite do Windows (`MAX_PATH`; o mais longo depois dele tem 257). A gravação e a
     conferência usam `mineracao_observada.caminho_io`, que acrescenta o prefixo `\\?\` de caminho longo; o
     `comparar_rodadas.py` abria o caminho comum, e o `is_file()` voltava falso. As hipóteses de editor, Excel,
     OneDrive ou política de dados ficam descartadas. Correção: o script passa a abrir a rodada pelo mesmo `caminho_io`
     (teste novo em `test_comparar_rodadas_base3.py`; 213 testes).
   - [x] rodar o script corrigido no ambiente da base (16/10, validado pelo Rafael): nenhum arquivo fora do manifesto, a
     amostra do campo inexistente entre as que diferem só em `rodada_id`, veredito "nenhum número mudou". Nada a restaurar.
   - [x] (risco registrado aqui) qualquer script novo que leia uma rodada no ambiente da base passa pelo `caminho_io`; um nome de
     unidade mais longo que `U_campo_inexistente` cruzaria o limite também em `casos.csv`.
3. A tabela nova somada por unidade = triagem (29.392 erros, 587,7 mi) e por papel = tokens de erro do papel na fonte —
   o mesmo script confere (o gasto por papel, com a fonte): por unidade = triagem, sem unidade = pendentes, total = resumo, por papel =
   fonte (diferença máxima 0), e o que vem depois do erro somado = todos os erros. No ensaio da base 1, tudo fechou
   (498 erros, 13.946.017 tokens, 13 papéis).
4. Os 10 gráficos de cada parte, conferidos um a um contra a coluna "Correção" do #36 e do #40; o conferido marca
   `[x]` com a rodada como prova. Depois, o relatório §7 relido e as taxas no §7 (#32).

### Etapa 3 · Gráficos da base 1 que ainda não migraram mas já têm dado (#43)

| | Gráfico da base 1 | Dado que já existe na base 3 | Pergunta que responde | Onde entra | O que conferir antes |
|---|---|---|---|---|---|
| M1 | Duração por assinatura (§2.3 da esteira) | `duracoes_assinaturas.csv` da rodada: erros, execuções, tokens, duração conhecida e ausente, medianas por assinatura (`duration_seconds` da v2) | Que erro faz o agente **esperar** mais, não só gastar tokens? | parte 1, depois de frequência × custo | quantas durações faltam por assinatura; insight único: frequência × custo é por unidade e em tokens, este é por assinatura e em segundos |
| M2 | Global × papel (§14.8 da consolidação) | `consolidacao_global_papel.csv`: papel, unidade, decisão, candidata no sistema, candidata no papel pela régua estrita (5 execuções, 3 meses) | A lição é recorrente no sistema todo mas em nenhum papel isolado (ou o contrário)? Decide o **escopo** da memória (papel ou global) | **tabela** no painel, não gráfico: o asterisco do papel × unidade já mostra a régua por papel | se a régua estrita por papel muda alguma candidata |
| M3 | Posição do erro na trajetória (§4/8.6) e "quantas trajetórias terminam num erro" (complemento do gráfico de custo com × sem erro) | **hipótese:** o número do passo com erro (`step_number`, v2) ÷ o total de passos do papel (`qtd_actionsteps`, contagens) = posição relativa; `recovery_signal = NO_NEXT_ACTION` marca o erro no último passo | O erro vem no começo (pouco contexto) ou no fim (contexto acumulado)? Testa o custo por contexto acumulado (#13) com a entrada do passo com erro × posição | parte 2 (precisa das contagens) | **na base 1, aqui:** se `step_number` conta só ActionSteps, bate com o `idx` do clássico e o máximo = total de passos do papel; se não, M3 vai para o pedido ao tutor. **Conferido em 23/10 (#56): não serve.** O `step_number` difere da posição do ActionStep no papel em 1.749 de 5.781 passos (30,3%), recomeça em 491 de 1.550 papéis (nova chamada) e o máximo é o total em só 1.059 de 1.550 (`validacao/conferir_recuperacao_base1.py`); o `step_pos` conta todas as classes de step. A posição relativa vai para o pedido ao tutor; "quantas trajetórias terminam num erro" saiu pelos vizinhos, no #56 |

Fica de fora o teste do ToolScan (§2.1): é verificação de código, não gráfico. Continuam sem dado (Etapa 4): sucesso por
conteúdo (§3.1/8.12), tokens por chamada de ferramenta (§3.3/8.9), propagação completa (§5/8.2), falhas silenciosas (§7).
A rodada de teste da base 1 (fonte pela `validacao/porta_query_v1.py`, contagens dos ActionSteps do trace dela) vira
script em `validacao/` aqui, para conferir as figuras antes de cada ida ao ambiente da base.

### Etapa 4 · O pedido ao tutor (#2, #11)

O pedido A (denominadores) **chegou e foi conferido** (#26), mas o [`05`](05-pedido-queries.md) ainda o descreve como "a
enviar" e pede coisas que a v2 resolveu (o corte de 20.000 caracteres acabou). Reescrever o `05` e montar a página do
tutor nesta ordem de valor; cada pedido leva a frase para o tutor, o porquê (a limitação medida), o que destrava e a
conferência no recebimento.

| Ordem | Pedido | Frase para o tutor (resumo) | Por quê | O que destrava |
|---|---|---|---|---|
| 1 | **Novo — tabela leve de todos os passos** | "Uma linha por ActionStep de todas as execuções do mesmo recorte, **sem nenhum texto**: execução, agente, papel, número do passo, se teve erro estruturado, tokens de entrada e saída, duração, nomes das ferramentas chamadas, se é a resposta final" | A base 3 só tem os passos com erro e a janela até n+2; o resto da trajetória é invisível. Só números e nomes: sem risco de sigilo; ~284 mil linhas | posição e propagação completas (§4, §5), recuperação além de n+2 e o custo da cascata (#15), tokens por chamada de ferramenta (§3.3/8.9), entrada × posição do passo (#13) |
| 2 | **C — nome do modelo e hash do system prompt** | "Em cada execução, o nome do modelo e um hash do system prompt de cada papel" | A versão do agente quase não varia (1 em 85 linhas de erro): não se separa erro do modelo de erro do prompt, nem se diz se uma unidade "aparece ou some" | os 514 do primeiro passo (#29); o critério "ainda relevante"; o antes × depois do prompt do `try/except` |
| 3 | **B — o que sobrou dos pendentes** (234 erros) | (i) os nomes das ferramentas declaradas no prompt de cada papel (papel × versão × ferramenta) — 215 timeouts; (ii) quantos pares `"chave": "texto"` nas observações anteriores do papel — 15 de histórico; (iii) o número da chamada antes do passo — 5 de numeração | a v2 já tirou 1.055 da pendência; estes três dependem de dado fora da janela | 0,8% dos erros saem da pendência; a regra do timeout separa código lento, tempo do interpretador e resultado bruto |
| 4 | **C — ajustes na extração** | (i) no filtro de tamanho, texto ausente = comprimento 0 (hoje exclui a execução; #58); (ii) "Error calling tool" nas observações como sinal próprio; (iii) todas as ferramentas do passo, não só a primeira | (i) 15 execuções sem resposta gravada podem estar sendo cortadas; (ii) a regra de suspeita pega 0 de 119 falhas silenciosas na base 1; (iii) na base 1 a primeira ferramenta é sempre o interpretador | o balde das falhas silenciosas; a ferramenta que de fato falhou (antes de pedir (iii), medir no `tool_calls` inteiro da v2) |

**Sai do pedido:** o agente na partição (uma execução tem um agente só) e a mensagem cortada e a linha rejeitada
(resolvidas pela v2). **Não pedir ainda:** o sucesso por conteúdo (exige a resposta final, texto sensível), até decidir
que marcas sim/não calculadas na consulta bastariam (`transversal #1`, `#2`). Passos: `05` reescrito → página de uma tela
com o painel novo (depende da Etapa 2) → levado ao tutor, resposta registrada no `05`.

### Etapa 5 · A hora da mineração: o primeiro arquivo de memória da base 3

A base 1 já tem dois arquivos finais (`memoria_U_campo_inexistente_base1.json`, `memoria_U_contrato_dict_base1.json`); a
base 3, nenhum. O piloto é o **inventário do sandbox** (`U_sandbox`, 3.653 erros, 16 papéis) porque a lição sai da
**própria mensagem de erro** (import não permitido, função proibida): fecha só com o parquet, sem esperar o tutor, e o
resultado é uma lista determinística dos nomes bloqueados, sem LLM na classificação.

| Passo | O que fazer | Por quê | Decisão do Rafael |
|---|---|---|---|
| 5.1 (#44, **feito**: Ajuste 19) | **Localizador da memória:** o [esquema](../../registros/esquema-memoria.json) (v0.1) pedia `idx` em `location.casos`; a base 3 não tem `idx`. Proposta: aceitar `step_ref` + `fonte_id` + `rodada_id`; esquema v0.2, entrada no livro-razão, `validar_memoria.py` aceitando os dois | sem isso o arquivo final não valida | **aprovado em 16/10** (o arquivo sai inteiro: só hashes) |
| 5.2 (#17) | **Kit mínimo para a base 3:** o `conferir_versao` reconhece o código da third; a preparação da `mineracao-base` chama `executar.py` e lê a capacidade (a skill de falhas silenciosas para e explica); um `audit_recompute` da base 3, só biblioteca padrão e `leitor_trace`, que recalcula a parte genérica (recorrência, sub-unidades, antes, depois, estabilidade, população) direto do parquet | o método exige a auditoria independente em paralelo: "re-rodar não é verificar" | não (método de 05/10) |
| 5.3 (#28) | **Primeiro registro:** o monitoramento do `try/except NameError` em [`monitoramento.json`](../../registros/monitoramento.json): linha de base (base 3: 5.764, 5.667 em agosto e 95 em julho; base 2: 105), gatilho (qualquer erro com a assinatura depois de corrigido o prompt, ou num papel novo), ação | destino já decidido (sinal de harness); o `monitorar.py` lê o arquivo no passo 0 de toda mineração | se o gatilho entra também em % (o denominador já existe) |
| 5.4 (#12, fechado 19/10) | **Piloto** `/mineracao-candidata U_sandbox` no ambiente da base: parte genérica (o perfil já existe na rodada), auditoria em paralelo, encontro por script; pelo funil, parte específica **determinística**: contar os nomes bloqueados por papel e mês a partir da mensagem | gera o inventário (o `correction_guidance`) e o escopo (papel ou global, com o M2) | aprovar a proposta do notebook específico (procedimento `16`) |
| 5.5 (#12) | **Saída:** `memoria_U_sandbox_base3.json` validado, relatório e dossiê de decisão; do ambiente da base saem só contagens e nomes de função e módulo | o destino "memória" vira arquivo, com a origem de cada campo (`checado` / `hipótese`) | **sim:** aprovar a memória (o gate do pesquisador) |
| 5.6 (#39) | **Linha de base da economia:** o registro versionado em `registros/` com o teto por papel e unidade, os passos por papel e os hashes — sai da tabela nova da Etapa 2 | o "antes" do teste de compensação (decidido em 15/10) | o formato do registro |
| 5.7 (#7) | **Próximas candidatas**, pela ordem de tokens: retorno-string (207 mi; o #35 já aponta a ferramenta e o papel), argumento nomeado, `next()` sobre gerador; as que precisam do contrato da ferramenta esperam o pedido C | — | — |

## Backlog — em ordem de valor

- [ ] **#60** **URGENTE: alinhar a lição da unidade `U_contrato_dict` no pipeline à lição da memória** (decisão do Rafael,
  03/11; levantado pelo tutor na causa "dict iterado como lista"). O `UNI` do `base_pipeline.py` diz "acessar
  `r['result'][0]` e iterar a lista interna; nunca `r[0]`, nunca iterar o dict"; o "nunca" mira só o erro de faltar a
  chave. Lidos os 7 casos da causa na base 1: nos 7 o agente já usa `result` e escreve `['result'][0][0]`, um nível a
  mais, e em 6 esse é o erro seguinte ao `docs[0][0]`. A `correction_guidance` da memória só afirma o caminho certo
  (`03-procedimento-validacao.md` da base 1) e não avisa desse nível a mais. **Redação (a dos slides, decisão do Rafael,
  03/11):** "Ferramentas de documento retornam `{'result': [[...]]}`: use `r['result'][0]`, que é a lista de documentos;
  `r['result'][0][0]` é um documento só." A mesma redação vai para a `correction_guidance` da memória. Não muda contagem,
  causa, unidade nem destino, e A e B continuam na mesma unidade. **Custo:** o `base_pipeline.py` entra no hash de
  código, então a mudança pede rodada nova no ambiente da base 3 antes de minerar de novo; alinhar também o da base 1 e
  registrar o ajuste em [`pipeline-entre-bases.md`](../../pipeline-entre-bases.md).

- [ ] **#2** **Fechar os pedidos de dados** ([`05`](05-pedido-queries.md)): **A** (denominadores) **chegou e foi conferido**
  (#26: junção exata chave a chave) — sai do pedido; falta integrá-lo ao pipeline (#32). **B** (complemento dos
  pendentes): **a parte do corte saiu** — na rodada da v2 (#31) os 1.009 de mensagem cortada e os 46 de linha
  rejeitada viraram unidade ou resíduo; ficam os 15 de histórico, os 5 de numeração ambígua e, para os 215 timeouts,
  os nomes das ferramentas declaradas no prompt (o código inteiro já veio). Os 514 do primeiro passo dependem do nome
  do modelo (#29). **C** (ajustes na extração): o agente na partição
  **sai** (uma execução tem um agente só); ficam "Error calling tool", o nome do modelo e o hash do system prompt — mais
  importantes agora que `cod_vers_aget` quase não varia — e o texto ausente como comprimento zero (#58); "todas as
  ferramentas do passo" é para medir antes no `tool_calls` inteiro da v2. **Falta:** reescrever B e C no `05`
  (que ainda descreve A como "a enviar") e levar ao tutor (#11).
- [ ] **#32** **Taxas e relatório único (pedido A integrado)** — **código pronto (14/10), falta rodar na base 3:**
  `executar.py relatorio` gera o painel, as taxas e `<rodada>/relatorio/relatorio.md` (parte 1, os erros; parte 2, as
  taxas). As taxas (`execucao/taxas.py`, `execucao/figuras_taxas.py`) só saem se a junção fonte × contagens conferir
  (7 verificações; se falhar, a parte 2 diz o motivo). Dez gráficos: funil, taxa por mês (com e sem o sinal de harness),
  papel volume × taxa, custo de execução com × sem erro, concentração (Lorenz), custo mensal por execução, entrada ×
  saída (#13 no agregado), taxa por unidade e mês, fatia do orçamento de cada papel por destino, prioridade por
  critério. 182 testes (4 novos em `test_taxas_base3.py`). **Rodado na base 3 em 15/10** (rodada `609c…`): a junção
  passou nas 7 verificações e os números batem com o resumo (283.925 ActionSteps; 30.141 erros, 10,6%; 3.729,3 mi de
  tokens, 592,9 mi em passos com erro). **Falta:** auditar e corrigir os gráficos (#36) e só então reescrever o
  [relatório](02-relatorio-achados.md) §7 com as taxas.
- [ ] **#37** **Gráfico novo — taxa de erro e custo por papel × mês, com o papel fixo (o baseline da tese).** Resolve de
  uma vez três pontos do #36: a queda do custo mensal (gráfico 6), a queda do campo inexistente (gráfico 8) e a oscilação
  da taxa (gráfico 2) — todos podem ser mudança da mistura de papéis, e só a taxa do próprio papel separa "o sistema errou
  menos" de "entrou um papel que erra menos". **Dados:** as contagens já têm papel e mês. **Duas visões baratas, só de contagem, para checar a mistura cedo (proposta de 15/10, a partir da leitura do Rafael do gráfico 6):** (1) **execuções por papel e mês** — mostra quando cada papel entrou em produção e se as ≈ 10 mil execuções de junho são de um papel novo e leve; (2) **a mediana de tokens por execução, por papel e mês** — se a queda da mediana global some com o papel fixo, era mistura. **Gráfico 6 da base 1 que ele
  continua:** §3.6/8.11, o teste da hipótese nula ("o custo cai sozinho, sem memória?"). **Aguarda o sim do Rafael.** **21/10 (código, falta rodar no ambiente da base):** a taxa por papel e mês saiu em `taxas_papel_mes.png` e `taxas_por_papel_mes.csv` (pedido do Rafael ao montar o slide da escala); a primeira visão barata (execuções por papel e mês, com o mix do mês) saiu em `taxas_papel_entrada.png`; a mediana de tokens por papel e mês segue aberta.
- [ ] **#38** **Unidades por destino e tipo de memória (factual × estratégia)** — **entra na parte 1 do relatório como gráfico 12 do #40 (decidido em 15/10)**; **o gráfico está feito e foi lido na rodada `96958e65` (16/10; `51a9d15`, `9dfb729`) — fica aberto só pelo resto abaixo (composição por mês; os não migrados, agora no #43)**; — o §14.6 do
  `consolidacao_unidades.ipynb` (antes 9.3 da esteira) e o §8.5 ("só o que o agente pode aprender"): uma barra por
  unidade, agrupada pela decisão, com o tipo no rótulo. **Não migrado**; o tipo já existe no pipeline (`bp.UNI[u][1]`),
  falta desenhar. **Candidato novo (proposta de 15/10): composição dos erros por mês** — barras empilhadas a 100%, uma cor por unidade, a **participação** de cada unidade nos erros do mês (agosto: `U_verificacao_try_nameerror` 5.667 ÷ 17.485 = 32%, `H_bloco_code` ≈ 24%), que conta a mudança no tempo sem dividir por volume; é outra pergunta que a **taxa** do gráfico 8 (erros da unidade ÷ passos do mês) e não deve dividir a célula dele com ela; agrupa por unidade, não por destino (decisão de 15/10). **Também não migrados, só código:** §2.1 (teste do ToolScan) e §2.3 (duração por assinatura; a v2 tem
  `duration_seconds` dos passos com erro). **Não migráveis com a extração atual** (faltam dados, pedido C): sucesso por
  conteúdo (§3.1/8.12), tokens por chamada de ferramenta (§3.3/8.9), posição na trajetória (§4/8.6) e propagação
  (§5/8.2), falhas silenciosas (§7).
- [ ] **#39** **Teste de compensação da memória: o teto de economia × o custo de injetar** (enquadramento do Rafael, 15/10;
  [racionais §7](01-racionais.md#7--o-teto-de-economia-e-o-teste-de-compensação-da-memória)). O gráfico do orçamento de cada papel
  (#36, gráfico 9) vira a **linha de base**: o **teto de economia** (candidatas: 387,0 mi = 10,4% do gasto; hipótese, sem
  descontar a injeção) e o **orçamento de injeção** (≈ 1.363 tokens por passo do sistema; `U_tipo_retorno`, 207,0 mi ÷ 283.925 ≈ 729).
  **O papel deste item mudou em 22/12/2026 (decisão do Rafael):** a prova de que uma memória reduz o erro e compensa é o
  experimento da [fase 1](../../../pocs/experimento-degrau-4/02-fase-1-mitiga-erro.md) (entradas sorteadas, braço sem memória
  e placebo ao mesmo tempo), não o antes × depois deste item, que engana por regressão à média
  ([`17`](../../2026-09-trace-law-flow/docs/17-validacao-memorias.md#os-quatro-degraus)). Aqui ficam a linha de base, o teto
  de economia e o **acompanhamento depois da adoção**.
  **Quando houver uma memória adotada (acompanhamento, não prova):** (1) congelar a linha de base (rodada `609c…`, fonte `908aa005…`, contagens com hash) —
  **decidido pelo Rafael em 15/10 ([`decisoes.md`](../../decisoes.md)): um registro versionado em `analysis/registros/`, no estilo do
  `monitoramento.json`**, com o teto por papel e unidade, os passos por papel, os hashes (fonte, contagens, rodada) e a data;
  só números, nenhum identificador; **só é criado depois da tabela de tokens por unidade × papel** (#36, gráfico 9, opção A),
  porque o teto por papel e unidade sai dela; ao criar, entra na lista do [`registros/README.md`](../../registros/README.md); (2) medir,
  nos mesmos papéis e unidades, os tokens em erro depois da injeção; (3) **economia medida** = base − depois; **custo da
  injeção** = tokens injetados × passos em que entrou; **compensa** se economia medida − custo > 0; **eficácia** = economia
  medida ÷ teto; (4) comparar **por taxa e por papel**, nunca por total (a mistura de papéis muda o custo sem mudar a
  eficiência — #36, gráfico 6; #37). **Falta:** definir onde a memória é injetada (todos os passos do papel? só no início?),
  ~~o desenho do experimento (antes × depois, ou papéis com e sem memória no mesmo período)~~ (fechado em 22/12/2026: é o
  da fase 1, com e sem memória ao mesmo tempo) e **o formato do registro** da
  linha de base (a decisão de guardar está tomada; o formato se define aqui).
  Depende de #37 e do gráfico 9 corrigido.
- [ ] **#11** **Apresentação ao tutor** com o painel (relatório + gráficos) e o pedido de dados ([`05`](05-pedido-queries.md)):
    o método transfere (com um ajuste, o 17), os erros moram em poucos papéis, a maior unidade é um sinal de harness (o
    `try/except NameError`, 5.764 erros) e o maior problema isolado de protocolo é o `H_bloco_code`, e o que falta para
    as taxas e para os 2,5% pendentes. Depende de #2 e #32.
- [ ] **#28** **Registro de monitoramento do `try/except NameError`** em [`registros/monitoramento.json`](../../registros/monitoramento.json):
  linha de base (base 3: 5.764, com 5.667 em agosto e 95 em julho; base 2: 105), gatilho (qualquer erro com a assinatura
  depois de o prompt ser corrigido, ou num papel novo) e ação. O gatilho em % de execuções espera o denominador (#2).
- [ ] **#29** **Os 514 erros do primeiro passo sem a assinatura** (`RoteadorCivel` 397, `RespostaBacen` 89; 2,2 mi de
  tokens): outro mecanismo; na base 2 os 6 casos do `RoteadorCivel` são do modelo novo e o prompt não tem a instrução.
  Prioridade baixa: depois do nome do modelo (#2).
- [ ] **#18** **Documentos gerais** (a dívida mais concreta): o glossário ganha `STRUCTURED_ERROR`, `OBSERVATION_SUSPECT`,
  "candidata observada", "pendente", "componente" (= a cascata das bases 1 e 2), `recovery_signal` e os estados de
  capacidade; o livro-razão (`pipeline-entre-bases.md`) ganha a etapa da base 3 (o Ajuste 17, de 13/10, já está lá; falta a
  etapa da base 3 em si); o `analysis/README.md`, o intake por formato; o `kit.md`, o que o kit pode e não pode na base 3. Regra do
  repositório: um código novo entra no glossário no mesmo commit. (O `plano-atual.md` não entra: virou o schema dos
  roadmaps — ver o #20, fechado.)
- [x] **#50** **O degrau 2 (conferida) das memórias do sandbox e o degrau 3 (revisada) das 3 que vão para o agente** ([`17`](../../2026-09-trace-law-flow/docs/17-validacao-memorias.md),
  dossiê §2f). (1) ~~o script do degrau 2 no kit~~ **feito em 20/10** (`conferir_memorias.py`, Ajuste 25; com o prompt da
  base 1 reproduz o §2f → dossiê §2g); **a unidade fecha no degrau 3** para as que vão para injeção (decisão de 20/10); (2) ~~rodá-lo na base 2~~ **feito em 20/10** (66 versões, 18 papéis: o mesmo resultado da base 1 → dossiê §2h); (3) o
  ~~Ajuste 26~~ **escrito em 20/10** (o import de `get_document_text` → `U_ferramenta_nao_declarada`, harness; emenda 7 do
  racional; base 1 sem mudança; esperado na base 3: 167 saem do sandbox — livro-razão) e ~~corrigir o script específico~~ **corrigido em 20/10** (emenda 9; ensaio da base 1: 31 medidas iguais; dossiê §2h, 9; **revalidação 7 aprovada, 189/189, e
  script aprovado pelo Rafael, 20/10**) — C com
  o `pd` só nos papéis com `pandas`, E sem a verificação, B sem o `get_document_text` e com o texto dos nomes do framework corrigido ("não importe `python_interpreter`…: o seu
  código já roda no interpretador", não "chame-as direto"; dossiê §2h, 6) — e a verificação com valor padrão
  do ContestacaoCivel → harness (decidido em 20/10; ~~a regra~~ **escrita em 20/10**: Ajuste 27, pelo papel, emenda 8;
  esperado na base 3: 135 passam à verificação) — e revalidar;
  (4) decisões do Rafael: as 6 que falham na recorrência (#48) — 5 delas são D e já têm destino (o destino da verificação
  com valor padrão: harness, 20/10; as D: monitoradas como *memória de reforço*, não injetadas, 20/10 — no nível da memória:
  o tipo e o alarme no catálogo, conferidos pelo `catalogar_memoria.py` a cada nova mineração (os dois níveis do
  monitoramento: `16`, "O monitoramento", 20/10); o experimento de reforço é o EX-8 do blueprint das POCs); (5) mineração de novo no ambiente da base e catálogo com o degrau de cada memória. Inclui o #48 e o #49. **21/10:** o plano do fechamento e as 8 decisões do Rafael (`decisoes.md`); o degrau 2 confere o ambiente pelo
  interpretador (Ajuste 28, que fecha o #55); medido na base 1 (dossiê §2h, 22) — falta: rodar na base 2 e com o
  ambiente da base 3 (decide a C no managerAgent), a checagem "uma causa só" de cada memória injetada, `--registrar`,
  ~~o tipo e o alarme das 13 não injetadas no catálogo~~ **feito em 22/10** (Ajuste 29; dossiê §2h, 25), o degrau 3
  das 3 injetadas (C, E, C.JoogleAnalytics; lidas em todas as bases, prioridade para a base 3 — decisão de 22/10; o
  `drill_down.py` da base 3 está pronto, §2h, 26) e a parte F. **26/10:** a ida ao ambiente (§2h, 27) confirmou o degrau
  2 das 3 com o prompt da base 2 e sustentou "uma causa só" da C (0 de 423 importados antes), da C.JoogleAnalytics (0 de
  231; 77% com outro erro em seguida) e da E (92% inspeção); as amostras do degrau 3 estão prontas (30 de 30 nas três).
  Decidido: a C exclui o managerAgent (feito no catálogo, `nao_vale_em`, Ajuste 30); "uma causa só" passa nas 3
  (gravado em `decisoes_degrau2.json`). **As 3 completam o degrau 2 com a base 1** (§2h, 28), **gravado no catálogo**
  (`--registrar`, §2h, 29; a base 2 confirma). Degrau 3 sem esperar a cota (§2h, 30): regras contadas +
  10 casos mascarados por memória, transcritos (`degrau3_sandbox.py`); os dois leitores no dia 30. ~~Rodar no ambiente e a
  leitura aqui~~ **feito em 30/10** (§2h, 31): a causa se confirma nas três (10 de 10 cada); na
  C.JoogleAnalytics o erro é esquecer **dois** imports (`pandas` e `json` na mesma linha), o que explica os 77% com outro
  erro depois (`json` na linha em 231 de 231); ~~a decisão sobre o texto dela~~ **decidido em 30/10: fica como está e
  só vale junto com a C** (`vale_junto_com` no catálogo, Ajuste 31). **03/11:** lista de categorias aprovada; os dois leitores da C
  fechados (§2h, 33: `causa` 30 de 30, `conserto` 28 de 30). **04/11:** os dois leitores da C.JoogleAnalytics fechados (§2h, 34:
  `causa` e `tambem_json` 30 de 30, `conserto` 29 de 30) e os da E (§2h, 35: `causa` 26 de 30, 28 com os rótulos livres
  unificados; `conserto` 22 de 30). ~~O gate do
  pesquisador nas três~~ **feito**: C e C.JoogleAnalytics em 04/11 (os 3 casos de `datetime` da C: `esqueceu_import` 3 de 3,
  §2h, 37–39), E em 09/11 (as 2 discordâncias relidas: causa em 27 de 30, §2h, 40–42). ~~Gravar o degrau 3 no catálogo~~
  **feito em 09/11** (`catalogar_memoria.py --revisar`, Ajuste 32): **as três no degrau 3 (revisada); a unidade fecha.** O
  degrau 4 (validada) é o #39; as outras 13 entradas do catálogo seguem monitoradas. ~~A parte F~~ **fechada em 31/10: vai inteira para o #51** (§2h, 32:
  37 erros, na maior parte verificação de existência; decisão do Rafael, `decisoes.md`).
- [ ] **#54** **As 9 verificações de variável fora do ContestacaoCivel: sem instrução mesmo? e por quê? (aberto em 20/10,
  baixa prioridade).** Na base 3, 9 erros de verificação com `globals`/`locals` em 7 papéis (CalculoTrabalhista 2,
  RespostaBacen 2, AgenteTestemunhas, AnaliseProcessual, JoogleAnalytics, RecursoCivel, RespostaOficios, 1 cada) ficam no sandbox porque o prompt desses papéis não tem a instrução de verificar — visto nas bases
  1 e 2 (todos os papéis), **não** nas execuções da base 3, que não guarda o prompt. Duas perguntas abertas: (1) o prompt
  dessas execuções tem alguma instrução parecida (as bases podem ter versões diferentes, como no `json`)? (2) por que o
  agente verifica sem instrução — "hábito" do modelo é interpretação, não achado. Investigar alguns casos pela skill
  `mineracao-investigacao` (leitura com dois leitores) ou pedir à plataforma o prompt dessas execuções. Baixa prioridade:
  são 9 erros e não viram memória injetada (a memória E deixa `globals`/`locals`) → dossiê do sandbox §2h, 8;
  [`decisoes.md`](../../decisoes.md) (20/10).
- [ ] **#53** **Descobrir, no prompt, as ferramentas citadas e não declaradas (aberto em 20/10).** Hoje o
  `contar_ferramentas_prompt_base2.py` testa nomes dados (`get_document_text`, `python_interpreter`); a lista do Ajuste 26
  (`FERRAMENTAS_NAO_DECLARADAS`) só cresce pelo que já errou. Estender o script para listar, por papel e versão do prompt,
  todo nome que o prompt cita como ferramenta (entre crases ou com parênteses, fora de código de exemplo) e que não está
  entre os `def` — os candidatos do passo 1 viriam do prompt, não só dos erros. Rodar nas bases 1 e 2 → procedimento
  `16`, "Uma ferramenta citada e não declarada".
- [ ] **#52** **O `monitorar.py` (passo 0) ler as tabelas da base 3 (aberto em 20/10).** Hoje ele lê a
  `erros_mecanismo.csv` das bases 1 e 2; na base 3 o passo 0 fica "não conferido". Ensinar o script do kit a ler as
  tabelas da base 3 (outro formato: só erros, do parquet), com teste e `VERSAO` nova; vale para toda unidade, não só o
  sandbox. Decisão do Rafael (20/10): item próprio, fora do fechamento do sandbox (#50) → [`decisoes.md`](../../decisoes.md).
  **Junto (11/11), os monitoramentos que esperam este item** — cada um entra no `monitoramento.json` quando o script ler a
  base 3, com linha de base e gatilho:
  - **os padrões do resíduo em observação** (o filtro precisa de expressão na mensagem, `coluna~regex`, que o
    `aplicar_onde` ainda não tem; a população é o `casos.csv` do `especificas/residuo.py`): o primeiro é a "recusa do
    LLM" (5 erros, 2 execuções, abril; gatilho: a régua, ≥3 execuções e ≥2 meses) → `decisoes.md` 11/11;
  - **o `try/except NameError`** (#28);
  - **o gatilho da `H_contrato_ferramenta`** (Ajuste 36: ficou como decisão separada);
  - **a memória de reforço da `U_nome_ferramenta_como_variavel`** (Ajuste 37; tipo "memória de reforço", gatilho
    "triplicou"): linha de base a escolher, porque a taxa do OBFCivel já subiu de 0,4% (abr–jun) para 1,8% (jul–ago);
  - **os gatilhos que só estão no texto das unidades** e não no registro: `H_timeout_ferramenta` e `H_bloco_code` ("≥2
    casos num mês ou > 1/1k steps") — conferir se entram;
  - um item sem tabela na base não pode parar o passo 0 das outras bases (hoje todo item lê as tabelas das bases 1 e 2,
    e a base 3 sai com "falta tabela").
- [ ] **#51** **Uma memória "como verificar se uma variável existe, no sandbox" (aberto em 20/10, depois do #50).** Ideia do
  Rafael na decisão 2 do fechamento do sandbox: quando o prompt manda verificar sem dizer como, uma memória pode dizer
  como — `try/except Exception`, ou `x = None` no primeiro passo e `if x is None` depois; nunca `globals()` nem
  `except NameError` (o sandbox lança o próprio erro, que esse `except` não pega). Reproduzido no interpretador
  (`pipeline/validacao/historico/testar_sandbox_try_nameerror.py`, variantes 3, 4 e 8; smolagents 1.26.0, a versão da plataforma
  não é conhecida). População: toda a `U_verificacao_existencia` (introspecção, valor padrão, `eval` e `try/except`),
  hoje harness. Minerar pelos quatro degraus como qualquer candidata; se passar, decidir ali se o destino de parte da
  unidade muda (memória enquanto o prompt não é consertado) — sem reabrir o Ajuste 21 antes disso →
  [dossiê](../propostas/U_sandbox/dossie_base3.md) §2h. **31/10:** a parte F do sandbox (37 erros de `globals`, `eval`,
  `locals`, `vars`) entra aqui (§2h, 32). **Nota:** a memória contrasta com o prompt novo do ContestacaoCivel (ago/26: manda
  `try/except NameError`), então ali a parte deve sair harness; a memória vale para os papéis sem a instrução (na F, 12
  erros em 9 papéis, a passar na régua). **09/11:** a releitura da E achou também `dir()` usado para saber se uma variável
  existe (1 dos 30 casos lidos, `34c2c8ed…`, §2h, 41). Ao minerar, contar esse uso dentro da E também.
- [ ] **#7** **Minerar as demais candidatas, uma por vez**, pela ordem de tokens. Cada uma com racionais, relatório e
  procedimento próprios ([procedimento de mineração](../../2026-09-trace-law-flow/docs/16-procedimento-mineracao-candidatas.md)),
  destino decidido na base 3. Fecham só com o parquet: argumento nomeado, `next()` sobre gerador. Precisam do
  prompt ou do contrato da ferramenta (pedido C do `05`): retorno pode chegar como string, campo inexistente.
- [ ] **#19** **Teste de equivalência na suíte:** `triagem_observada` × `bp.triagem` sobre a base 1 pela porta da query, fixando
    "mesmas decisões, 0 em unidade errada" como teste e não só como script (`validacao/comparar_base1.py`).
- [ ] **#13** **Conferir tokens de entrada × saída por unidade** — contagem no ambiente da base 3. Confirma (ou não) que o custo
    por erro é o contexto acumulado, a leitura do gráfico frequência × custo. **Já se sabe (14/10, #26):** a saída é
    9,0% dos tokens nos passos com erro e 4,6% em todos os ActionSteps; a v2 traz entrada e saída de cada passo com
    erro, e as contagens trazem as do papel — dá para fazer junto com o #32.
- [ ] **#15** **Depois do erro, completo (e4):** a recuperação em n+1 e n+2 recalculada das colunas (sem usar o
    `recovery_signal` pronto da query); o custo da janela só quando ela está completa (`has_full_2_action_window`); a
    unidade por versão do agente ("aparece ou some"), para o critério "ainda relevante". **A versão não serve (14/10,
    #26):** `cod_vers_aget` vale 1 em 85 linhas de erro e 147 de 71.894 nas contagens; "aparece ou some" fica pelo mês
    (a taxa por unidade e mês do #32) até haver o nome do modelo ou o hash do prompt (pedido C).
    **A recuperação até o fim do papel saiu à parte, no #56 (23/10):** o #15 fica com a janela n+1/n+2, o custo da
    janela e o "aparece ou some".
- [ ] **#56** **Rodar a recuperação depois do erro por trajetória no ambiente da base e ler os números** (decisão do Rafael,
  23/10; [`decisoes.md`](../../decisoes.md)). Cada papel numa execução conta uma vez, do primeiro erro até o fim do papel
  (um erro só, cascata, recaída, terminou no erro, limite de passos, indeterminado); dois gráficos na parte 2 do relatório
  (`taxas_recuperacao.png`, a população com o denominador das contagens; `taxas_recuperacao_papel.png`, um por papel) e
  as tabelas `taxas/recuperacao_*.csv`. **Feito aqui:** `execucao/recuperacao.py`; teste com resposta conhecida na base 1
  (`validacao/conferir_recuperacao_base1.py`: 354 de 354 trajetórias na mesma categoria pelo trace completo e só pelos
  erros; 74,3% um erro só, 12,7% cascata, 13,0% recaída, nenhuma terminou no erro); `test_recuperacao_base3` (8 testes).
  **No ambiente da base, da raiz:** `uv run python analysis/2026-10-trace-law-flow-third/pipeline/executar.py relatorio --rodada
  <a rodada atual>` (sem rodada nova: lê a fonte e as contagens). **Conferir ao trazer:** os indeterminados por motivo
  (`recuperacao_indeterminados.csv`; esperado poucos — mais de um agente com o mesmo papel e vizinhos que não conferem);
  quantos terminaram no erro e quantos esgotaram os passos (na base 1, zero dos dois); as duas figuras. Depois, os números
  entram no relatório `02` (§7.6).
- [ ] **#57** **Rodar a genealogia em duas figuras no ambiente da base e ler** (decisão do Rafael, 23/10;
  [`decisoes.md`](../../decisoes.md)). A de cinco colunas juntava duas análises; agora o painel traz o **censo do
  sintoma** (família → assinatura, em barras: é uma árvore) e a **genealogia da decisão** (assinatura → mecanismo →
  unidade · destino, em Sankey, em duas figuras: cor = família do erro, a mesma do censo, e cor = destino — 26/10). `execucao/figuras_genealogia.py --unidade <U_…>` recorta uma unidade para o
  estudo de caso (a figura e um `.md` com o "como ler" em `<rodada>/genealogia/`). Tudo do `genealogia_arestas.csv` da
  rodada: sem rodada nova (`execucao/figuras_genealogia.py`, fora do hash de código; de propósito não é comando do
  `executar.py`, que está no hash). **Feito aqui:** ensaio da base 1 de
  20/10 — 498 erros, 21 assinaturas, 21 causas, 17 lições; 11 assinaturas se abrem em mais de uma causa, 10 causas
  recebem mais de uma assinatura; nenhuma causa em duas unidades; o recorte `U_sandbox` soma 16 erros (4 assinaturas,
  2 causas); `test_genealogia_figuras_base3` (4 testes). **No ambiente da base, da raiz:** `executar.py relatorio --rodada
  <a rodada atual>` (as duas figuras entram na parte 1) e, para o sandbox, `execucao/figuras_genealogia.py --rodada
  <a rodada atual> --unidade U_sandbox`.
  **Conferir ao trazer:** que o script não recusou ("causa em mais de uma unidade" pararia tudo, com o nome da causa); as
  duas figuras e o recorte.
- [ ] **#58** **O filtro de tamanho da query pode ter tirado da base 3 as execuções sem resposta final: viés de seleção
  (aberto em 28/10; hipótese, não fato).** **O que é:** a query `ICTI_crossmemory_query_mineracao_erros` tem um filtro de
  tamanho que soma o comprimento de três textos da execução. No SQL, `length(NULL)` é NULL e a soma vira NULL; a execução
  com um dos textos ausente (por exemplo, sem resposta final gravada) não passa no filtro e sai da base. **O que a v2
  resolveu e o que não:** a v2 (Ajuste 18) tirou o **corte de 20.000 caracteres da mensagem de erro** (limitação 1 do
  [`03`](03-procedimento-validacao.md#4--limitações-da-extração-v1-medidas); 1.009 erros). Ela **não mudou quais execuções
  entram**: são as mesmas 31.421 linhas e as mesmas 20.986 chaves da v1 (`validacao/conferir_contagens.py`). São dois
  limites diferentes (o do texto de cada mensagem e o das execuções que entram), e só o primeiro acabou. As contagens do
  pedido A foram pedidas com "o mesmo recorte", então a seleção, se existe, vale também para o denominador.
  **Evidência (indireta):** (1) o comportamento do SQL com NULL; (2) o teste na base 1 (`validacao/porta_query_v1.py`): se
  o texto vazio virasse NULL, sobrariam 100 de 1.000 execuções ([`03`](03-procedimento-validacao.md), limitação 7);
  (3) na base 3, 20.971 de 20.986 execuções com erro (99,9%) têm resposta final gravada, contra 34 de 318 (10,7%) na base
  1. **O que não prova:** sem a tabela de origem (e sem acesso ao Athena) não dá para saber se a extração cortou as sem
  resposta; período e recorte diferentes entre as bases também explicariam parte da diferença.
  **O que fica exposto se for verdade:** o que depende de como a execução termina, porque as que morrem sem resposta
  seriam as cortadas. A recuperação depois do erro (#56: só 0,1% termina no erro) e o "termina no erro / limite de
  passos" podem estar otimistas; as taxas (#32) valem para as execuções que a extração cobre, não para todas. As
  classificações dos erros (famílias, mecanismos, unidades) não dependem disso.
  **Como fechar:** no pedido ao tutor (Etapa 4, linha 4; #2, C): (a) tratar texto ausente como comprimento zero
  (`COALESCE(length(...), 0)`) e entregar a diferença; (b) informar quantas execuções do banco, no mesmo período e
  recorte, têm a resposta final vazia ou NULL. Se o número for muito maior que as 15 sem resposta da base 3, o viés
  existe: a rodada, as taxas e a recuperação são refeitas na extração nova. **Enquanto isso:** todo número de desfecho
  (termina no erro, tem resposta final, taxa por execução) leva a ressalva "execuções que a extração cobre". Já
  aparece como ponto de atenção no relatório mensal de outubro (`docs/reports/relatorio-mensal-2026-10.md`).
- [ ] **#16** **Trilhas paralelas (e5):** as suspeitas da query por padrão × papel × mês (só contagem); o protocolo do harness
    por papel, mês e versão. O que não der na extração vai para o relatório como indisponível.
- [ ] **#17** **Kit e auditoria independente (Fase 5):** o kit chamando o `executar.py` na preparação; o `conferir_versao`
    cobrindo o código novo; as skills consultando a capacidade (a das falhas silenciosas para na base 3 e explica);
    um `audit_recompute` independente da base 3 (só biblioteca padrão e `leitor_trace`) e o encontro com as tabelas.
- [ ] **#3** **Protocolo do harness:** resposta sem bloco de código (`H_bloco_code`, 4.592 erros em 4.030 execuções, 14
  papéis, 10 meses). Racionais, relatório e procedimento próprios, como na base 1.
- [ ] **#4** **Críticos:** as 25 execuções que esgotaram os passos (`C_limite_passos`) — o caminho de erros até o fim de cada uma.
- [ ] **#6** **Conferir o timeout de ferramenta** (`H_timeout_ferramenta`: 1.117 erros num mês e num papel) — incidente pontual
  ou padrão. O gráfico linha do tempo (item 9) já mostra o mês.

- [ ] **#43** **Gráficos da base 1 que já têm dado:** duração por assinatura, global × papel (tabela) e posição na
  trajetória (depois de conferir o `step_number` na base 1) → [Etapa 3](#etapa-3--gráficos-da-base-1-que-ainda-não-migraram-mas-já-têm-dado-43).
- [ ] **#45** **O que sobrou da auditoria dos gráficos (#36, #40) e não é desenho:** (a) **o asterisco do papel × unidade** marca "candidata dentro do papel" (destino), num gráfico de volume — tirar? (proposta de 16/10, a decidir); (b) **OBPCivel × OBFCivel** — papel real ou nome cortado na origem (como "ontestacaoCivel")? Se for corte, entra no mapa de exibição; (c) a genealogia tem "Protocolo do harness" 4.591 e `H_bloco_code` 4.592 — contar por família as arestas que chegam em `harness_bloco_code`; (d) a composição dos erros dos papéis pequenos de taxa alta (AnaliseProcessual 44%, AgenteProcuracoes 25,5%: unidade e pendentes); (e) quantas trajetórias terminam num passo com erro (`recovery_signal = NO_NEXT_ACTION`); (f) a amostra de ≈ 20 casos do campo inexistente na base 1, para as hipóteses da "resposta final alta" (a aprovar). (g) ajustes gerais de forma nos gráficos (o Rafael lista ao rever o relatório da rodada `96958e65`, 16/10). São contagens no ambiente da base ou decisões; nenhuma muda gráfico sem passar pelo Rafael.
- [ ] **#46** **Ajuste 21 — a introspecção usada para verificar a variável vai para a unidade do `try/except`** (renomeada
  `U_verificacao_existencia`, destino harness). Evidência: a instrução "verifique se a variável existe" do prompt do
  ContestacaoCivel causa a introspecção barrada (prompt antigo, sem dizer como: 36 de 127 na base 2; 1.527 + 709 na base 3)
  e o `try/except NameError` (prompt novo: 97 de 97 na base 2; 5.667 em ago na base 3). **Aprovado em 19/10** (regra (b),
  condicionada ao teste; nome novo; nas três bases; monitoramento junto; aviso adiado — `decisoes.md`). Teste da regra (b)
  na base 3: 2.218 instruídas no ContestacaoCivel, 0 nos outros papéis; resíduo de 157 aceito (19/10). **Implementado**
  (livro-razão, Ajuste 21; ensaio na base 1: 1 erro muda). **Rodada nova na base 3** (`observada_85706f1e94f88f59`):
  conferida — só a mudança esperada (2.217 erros; resumo do manifesto igual). **Falta:** a replicação na base 2 e a nova
  mineração do sandbox →
  [dossiê](../propostas/U_sandbox/dossie_base3.md), "A evidência, achado por achado".
- [ ] **#59** **Automatizar a checagem "uma causa só" do degrau 2 (aberto em 30/10).** Hoje nenhum script grava `causas`, a
  checagem sai "não verificável" e o pesquisador a decide com a evidência; a confirmação independente é a leitura do
  degrau 3. Para automatizar: (1) a regra de classificação de causa nasce da investigação (leitura aberta, segundo leitor,
  `testar_regra.py`, concordância ≥ 90%), não do minerador; (2) `causas` é registrada na granularidade da lição da memória (a
  lição é o que a memória carrega; causas com a mesma lição levam o mesmo rótulo), o que mantém o `conferir_memorias.py` como está (falha com
  mais de uma causa distinta); (3) o script específico grava `causas` e a auditoria independente a recalcula no encontro;
  (4) se `causas` virar campo do esquema, o `esquema-memoria.json` está na lista do hash e pede rodada nova no ambiente da
  base 3. Decisão do Rafael em `decisoes.md`, 30/10 → [doc 17](../../2026-09-trace-law-flow/docs/17-validacao-memorias.md).
- [ ] **#61** **Ler os erros que vêm depois do import: os `TypeError` "não module" e os `JSONDecodeError` (aberto em 04/11, depois do #50).** No
  passo seguinte ao import, a C.JoogleAnalytics tem `TypeError` "o objeto JSON deve ser str…, não module" 7 e `JSONDecodeError`
  12, e a C tem `JSONDecodeError` 25; só a mensagem foi contada, nenhum caso foi lido com esse foco. Duas perguntas: (1) qual é o
  mecanismo dos 7? (2) os 37 `JSONDecodeError` vêm do retorno de ferramenta que chega como texto (hipótese, não verificada) e têm
  dono em alguma unidade? Não trava o fechamento do sandbox: esses erros vêm depois do import e não mudam a causa nem o texto das
  duas memórias. Serve também para saber o que esperar delas: 78 dos 231 erros da C.JoogleAnalytics têm outro erro no passo
  seguinte sem relação com import (inferência da contagem; quem mede é o degrau 4). Limite: a contagem olha só o passo seguinte →
  dossiê do sandbox §2h, 31 e 39; decisão do Rafael (04/11).
- [ ] **#62** **Rodada nova da base 3 depois do Ajuste 33 (aberto em 09/11).** O vocabulário mudou em dois arquivos da lista de
  hash (`base_pipeline.py` e `validacao/validar_observada.py`, só comentários), e a rodada atual passa a ser recusada. No
  ambiente da base: `git pull`, `executar.py conferir` e `executar.py relatorio --rodada <a nova>`; os números devem sair
  iguais. Não mexe no catálogo: as 3 memórias do sandbox continuam no degrau 3; se o sandbox for minerado de novo, rodar o
  degrau 2 e o `--revisar` outra vez (Ajuste 33) → [`pipeline-entre-bases.md`](../../pipeline-entre-bases.md); decisão do
  Rafael (09/11).
- [ ] **#63** **Os rótulos de exibição fora da lista de hash (aberto em 09/11, ligado ao #45 b).** Hoje o nome que aparece nas
  figuras (unidades, assinaturas, papéis cortados na origem, como "ontestacaoCivel") vive em `base_pipeline.py`, `paleta.py` e
  `genealogia_sankey.py`, os três na lista de hash da rodada: trocar um rótulo invalida a rodada, e por isso não dá para ajustar
  uma figura direto no ambiente da base. Proposta: um arquivo de rótulos de exibição (por exemplo
  `pipeline/execucao/rotulos.py`) lido só pelas figuras e fora da lista de hash, como as outras figuras da rodada
  (`execucao/figuras_*.py`). Mudar um rótulo ali não mexe na rodada. Pergunta antes de fazer: quais rótulos hoje estão nos três
  arquivos e quais figuras os leem? A regra do ambiente da base está no `AGENTS.md` (decisão do Rafael, 09/11).
- [ ] **#64** **A re-entrada do inventário do sandbox depois do Ajuste 38 (aberto em 12/11).** O script e o procedimento
  existem (`especificas/reentrada.py`; base 1 `16`, "Re-entrada"; `decisoes.md`, 12/11); ensaio na base 1: 1 erro
  entra (o `NoneType`), sem parte, estado `descoberto`, e duas execuções gravam os mesmos arquivos. Falta, no ambiente
  da base: (1) rodar `reentrada.py --todas` na rodada do Ajuste 38 (esperado no inventário do sandbox: `descoberto`, 47
  sem parte; a foto é a pasta `resultados/mineracao/U_sandbox/` da mineração que fechou o catálogo, rodada
  `99e032ad3a8528d8`; se ela foi sobrescrita, o resumo avisa) — **feito em 12/11**, rodada `c2e5e8b31f297d21`:
  1.100 → 1.147 erros, entraram 47, saíram 0, os 47 sem parte, estado `descoberto` (livro-razão, Ajuste 38). Os 5
  "mudaram de parte" da primeira execução eram um defeito da re-entrada (vazio × vazio), achado pelo agente do
  ambiente e corrigido em 12/11; **(1b) rodar de novo
  com o `reentrada.py` corrigido** (esperado: mudaram de parte 0, estado só `descoberto`); (2) a emenda ao racional do sandbox com a parte nova
  "sintaxe que o interpretador não implementa" e os degraus só para ela, **(o balde "sintoma não reconhecido" fechou em
  13/11; `decisoes.md`)**; (3) a régua de `revisar` (20%, proposta,
  decisão do Rafael).
  **Próxima branch (escopo decidido pelo Rafael em 29/12)**, aberta depois do merge da PR #45
  (`2026-12-08-minerar-tipo-retorno`): três frentes, para fazer **uma rodada nova só** na base 3. Ordem proposta:
  1. o que ficou de fora de `U_tipo_retorno` (#68), que ainda pode pedir Ajustes;
  2. os Ajustes do pipeline, para os números mostrarem a causa real: os 156 (#66), os 789 da `H_contrato_ferramenta` (#67), os 427 (#69) e os que saírem do passo 1;
  3. a regra do sandbox (este item);
  4. a rodada nova, e com ela a mineração e a entrada no catálogo das candidatas do sandbox e de `U_tipo_retorno` (#65).

  **A frente do sandbox.** A sintaxe vira uma memória **candidata separada**: não entra
  no texto das três já revisadas (`U_sandbox.C`, `U_sandbox.C.JoogleAnalytics`, `U_sandbox.E`), que ficam como estão na
  fase 1 do degrau 4 (o alvo sai dos `nomes` do catálogo). Nesta ordem:
  - a emenda 10 ao `propostas/U_sandbox/racional.md`, antes do código: a parte nova, o texto e o destino (gate do Rafael);
  - a regra em `especificas/mineracao_U_sandbox.py` e na auditoria, com testes. Hoje a suíte tem 2 testes que falham por
    essa falta (`test_mineracao_candidata_base3.py`: `test_ponta_a_ponta_no_ensaio_da_base1` e
    `test_divergencia_e_explicada`): no ensaio da base 1, 1 erro de 17 fica sem nome, a cobertura dá 94,1% (limiar 95%)
    e a mineração para; o segundo só falha porque ela parou antes de gravar a auditoria. O limiar não muda;
  - a mineração na base 3 com `--saida` numa **pasta nova** (a pasta padrão é a foto que fechou o catálogo) e a entrada no
    catálogo, no degrau 1;
  - os degraus 2 e 3 só para ela, se o Rafael decidir seguir depois do degrau 1; senão, fica monitorada. No degrau 2,
    conferir antes se o `conferir_memorias.py` lê construções (`{**x}`, `:=`, `global`): hoje ele confere nomes.
- [ ] **#65** **A candidata de `U_tipo_retorno`: converter o retorno das seis ferramentas (aberto em 29/12).** 1.370 erros (os
  1.401 menos 31 frases de erro), só no ContestacaoCivel; destino candidata a memória, com sinal de harness junto (Rafael, 31/12), e texto
  aprovado (29/12). Falta: (1) o racional e a regra específica, e a
  entrada no catálogo no degrau 1; (2) os degraus 2 e 3 → [dossiê](../propostas/U_tipo_retorno/dossie_base3.md) §2 e §7.
- [ ] **#66** **Os 156 textos colados vão para `U_repr_colado` (aberto em 29/12).** 156 de 156 são cópia do que o agente já tinha
  visto; destino aprovado pelo Rafael em 29/12. Falta o Ajuste (a regra no pipeline, com testes e auditoria) e a rodada nova → [dossiê](../propostas/U_tipo_retorno/dossie_base3.md) §4.
- [ ] **#67** **A ferramenta não cumpriu o contrato: 789 erros vão para `H_contrato_ferramenta` (aberto em 29/12).** São 583
  `json.loads` que falham no retorno direto e 206 em que a ferramenta devolveu uma frase no lugar do resultado (Rafael, 31/12). Falta o
  Ajuste: a regra precisa olhar o código, porque o `JSONDecodeError` não diz de onde veio o texto; o alcance (só ferramentas de contrato
  conhecido ou qualquer uma) está em aberto; pede rodada nova. Falta também perguntar à equipe das ferramentas o que elas devolvem quando
  falham, e rodar de novo a concentração por dia (`fechar_hipotese_json_tipo_retorno.py`, corrigido) → [dossiê](../propostas/U_tipo_retorno/dossie_base3.md) §3 e §7.
- [ ] **#68** **O resto de `U_tipo_retorno` (aberto em 29/12): 2.215 erros sem investigação.** 451 de texto em conta, 339 que parecem
  lista e 1.425 outros, na maioria `json.loads`. Script pronto e ensaiado na base 1 (31/12), com os limites fixados antes:
  `investigar_resto_tipo_retorno.py` compara cada erro com o contrato da ferramenta. Falta rodar no ambiente da base → [dossiê](../propostas/U_tipo_retorno/dossie_base3.md) §7 e §9.
- [ ] **#69** **O código de assunto do RespostaBacen: 427 erros são sinal de harness (aberto em 31/12).** Destino do Rafael, 31/12. O destino
  é dado por unidade, então eles precisam de uma própria para sair da conta: falta o nome e o Ajuste → [dossiê](../propostas/U_tipo_retorno/dossie_base3.md) §7.
- [ ] **#70** **A candidata do argumento errado: 399 erros (aberto em 31/12).** Candidata a memória (Rafael, 31/12); a lição é outra, "passe o
  argumento no tipo que a ferramenta declara". Texto aprovado (31/12). Falta contar as trocas de tipo na base 3 (parte C do script do #68), e decidir se
  fica em `U_tipo_retorno` ou ganha unidade própria → [dossiê](../propostas/U_tipo_retorno/dossie_base3.md) §7 e §8.

## Fora de escopo / adiado

- **Aviso a quem cuida do harness** sobre o `try/except NameError` (`transversal #7`): decisão de 14/10 de não fazer agora;
  a evidência está em [`02` §7.9–7.10](02-relatorio-achados.md#79--a-causa-uma-instrução-do-prompt-que-o-ambiente-de-execução-não-suporta-base-2-1310).
- **Se o parágrafo da instrução já estava no prompt de julho** (base 2): é do [`b2 #3`](../../2026-09-trace-law-flow-second/docs/04-roadmap.md).

## Fechado

Cada linha: o que foi feito → o commit ou o documento (a prova).

- [x] **#5** **Resíduos:** os 565 erros de causa ou sintoma não reconhecidos (376 + 189, rodada `609c…`; eram 538 na
  v1) — padrões recorrentes e regra nova, se houver (regra nova só olhando as duas bases). **O instrumento existe desde
  09/11** (`transversal #8`): `especificas/residuo.py --rodada <id>` grava a tabela de padrões, a auditoria
  `audit_residuo_base3.py` e o encontro conferem, e a skill `mineracao-residuo` monta o relatório
  (procedimento: base 1 `docs/19`). **Próximo:** rodar no ambiente da base, na rodada vigente, e trazer a tabela de
  padrões (mascarada) e o encontro; a ordem dos padrões a investigar e cada Ajuste são decisões do Rafael.
  **Primeira rodada (10/11, `5d2098f6d706bd3b`):** 565 erros, 120 padrões, 23 recorrentes; encontro: 0 divergências.
  **Ajuste 34** (a máscara do padrão: endereço de memória e corte depois da máscara): rodada `13b0d026242de2dc`
  (10/11), 111 padrões, 25 recorrentes; encontro: 0 divergências; `comparar_rodadas.py` contra a `5d2098…` (recriada,
  11/11): nenhuma divergência.
  **Grupo infra / LLM (54 erros, 10/11):** contado por script (`validacao/contar_infra_residuo.py`) e lido inteiro
  (`[assistido]`, um leitor). **Ajuste 35** (aprovado): a conexão perdida na chamada aninhada a outro agente (rede e
  API, 33) → `H_infra_llm`, submecanismo `conexao_llm_aninhada`. Rodada `ed138b1815816ea3` (11/11): só os 33
  mudaram (sintoma não reconhecido 189 → 156); resíduo **532 erros, 108 padrões, 24 recorrentes**; encontro: 0
  divergências. **Ajuste 36** (aprovado, 11/11): a ferramenta que sai do próprio contrato (16: `None` fora do esquema,
  11; Traceback vazado, 2; ausência como exceção, 3) → unidade nova `H_contrato_ferramenta`. Rodada `7f146976cf5c74ed`
  (11/11): só os 16 mudaram (sintoma não reconhecido 156 → 140, 20 unidades); resíduo **516 erros, 104 padrões, 24
  recorrentes**; encontro: 0 divergências. A "recusa do LLM" (5) **fica em observação** (11/11): estouro do limite
  de tokens de entrada (285.148 contra 272.000) com rótulo de política de conteúdo, 2 execuções num mês
  (`decisoes.md`). **O grupo infra / LLM fecha:** 33 + 16 saíram do resíduo, 5 ficam com motivo.
  **Grupo nome de ferramenta usado como variável (49, 11/11):** contado por script
  (`validacao/contar_nome_ferramenta_residuo.py`) e fechado no ambiente da base (bases 2 e 3) e aqui (base 1, o prompt:
  `validacao/contar_regra_nome_ferramenta_prompt.py`). **Ajuste 37** (aprovado): unidade nova
  `U_nome_ferramenta_como_variavel`, erro do agente, destino memória de reforço (o prompt padrão já proíbe; não é sinal
  de harness → `decisoes.md`). Rodada `2db46d963c549710` (11/11): só os 49 mudaram (sintoma não reconhecido
  140 → 91, 21 unidades, 11 candidatas); resíduo **467 erros, 103 padrões, 23 recorrentes**; encontro: 0 divergências.
  **Grupo sintaxe que o interpretador não implementa (47, 12/11):** contado por script
  (`validacao/contar_limites_interpretador_residuo.py`; teste no interpretador:
  `validacao/testar_sandbox_construtos.py`); o agente troca a construção no passo seguinte em 46 de 47. **Ajuste 38**
  (aprovado): estende o inventário do sandbox (`U_sandbox`), submecanismo `sintaxe_nao_suportada`, erro do agente,
  destino memória. Rodada `c2e5e8b31f297d21` (12/11): só os 47 mudaram (sintoma não reconhecido 91 → 44, 21
  unidades, 11 candidatas); resíduo **420 erros, 98 padrões, 20 recorrentes**; encontro: 0 divergências. A
  re-entrada do sandbox segue no #64.
  **O que sobrou do balde "sintoma não reconhecido" (44, 12–13/11):** medida a recorrência por grupo
  (`validacao/contar_recorrencia_sintoma_residuo.py`: passam o PDF 13, dado/conta 7, etapa já executada 3 e sem
  nome 3, mas só o PDF passa sozinho) e o agente do ambiente testou a tabela de decisão (nenhum grupo tem erro nas
  outras unidades). **Decisão (13/11, `decisoes.md`):** só o PDF vai à investigação (13 erros, 12 execuções, fev a
  abr, AgenteEstruturador, `LayoutError` vindo de uma de duas ferramentas, o agente conserta no passo seguinte em
  13 de 13); o resto fica no resíduo com motivo, sem Ajuste. **Medida do que o agente muda no passo seguinte**
  (`validacao/contar_pdf_residuo.py`, rodada no ambiente em 13/11): 8 erros do `orquestrador_eletronico` e 5 do
  `orquestrador_papel`; o agente **deixa de chamar a ferramenta em 6 de 13**, chama de novo com o código ≥ 20%
  menor em 4 e muda outra coisa em 3; **divide o conteúdo em várias chamadas em 0**. No `orquestrador_papel` o maior
  literal do passo que falhou é pequeno (mediana 74 caracteres): o conteúdo grande chega por variável, de passos
  anteriores. **Correção à leitura anterior:** "13 de 13 sem erro no passo seguinte" não é "o agente corrige": em 6
  deles o passo seguinte nem chama a ferramenta, e em 9 de 13 a execução acaba logo depois — o PDF pode ter deixado de
  ser gerado (falha silenciosa). **Para onde o agente vai** (extensão do script, 13/11): nenhum vai para a
  ferramenta irmã; 9 de 13 chamam a ferramenta de novo (7 no passo seguinte, 2 no depois dele) e o erro não se repete
  no passo seguinte em nenhum; 4 de 13 (1 do eletronico, 3 do papel) nunca chamam de novo e terminam com
  `final_answer` no passo seguinte (candidatos a falha silenciosa). **Hipótese de destino (a testar, não achado):**
  harness — a ferramenta devia partir a linha ou tratar o erro (o erro nasce dentro dela, o conteúdo do papel chega
  por variável, 0 divisões e 3 reações diferentes), com possível falha silenciosa nos 4; memória é a menos provável
  (o agente não vê o tamanho; só uma memória de recuperação ajudaria os 4). **Leitura dos 13 casos** (ambiente,
  13/11, `[assistido]`, um leitor): conteúdo da linha grande de variável de passo anterior em 10 e escrito no
  próprio passo em 3 (tipo não visto em 7); tabela sempre de 5 colunas, linha mais alta de 690 a 8058 pontos para
  716,5 disponíveis; nos 9 que voltam, 4 encurtam e 5 mudam outra coisa sem relação com o tamanho; dos 4
  `final_answer`, 2 admitem que não geraram e 2 não mencionam o documento (nenhum afirma que gerou).
  **Decisão (13/11, `decisoes.md`, opção 1):** o PDF fecha no resíduo com uma pista de harness (a ferramenta devia
  partir a linha ou tratar o `LayoutError`), sem unidade nem Ajuste. **O balde "sintoma não reconhecido" fecha**:
  os 44 têm destino, nenhum vira Ajuste; segue a re-entrada (#64). **Pistas para o balde de causa sem regra:** ContestacaoCivel em jul/ago concentra 99 dos
  420 (24%), mais de 99% na versão v1 (medir se é só volume); "etapa já executada" pode ser código do passo
  levantando `RuntimeError` (conferir no prompt do papel).
  **Balde "causa não identificada" (376: 250 `causa_sem_regra` + 126 `codigo_mal_escrito`, 13/11):** dos 20 padrões do
  resíduo que passam na régua, 19 estão aqui. Mesmo caminho do balde do sintoma: medir primeiro a recorrência por
  família de mecanismo (`validacao/contar_recorrencia_causa_residuo.py`: 19 famílias por regra sobre a mensagem, e
  se um padrão recorre sozinho ou só somado, com o passo seguinte pela fonte), decidir em lote o que investiga e
  deixar o resto no resíduo com motivo. Maiores padrões vistos (13/11): `invalid syntax` 75, soma entre tipos 33,
  barra no fim da linha 32, `round` sobre texto 24, "Número inválido: deve conter n dígitos" 23, formato
  desconhecido 20, construtor de DataFrame 19; o papel ContestacaoCivel em jul/ago concentra 99 dos 420 erros do
  resíduo (24%; medir se é só volume).
  **Recorrência medida no ambiente (13/11):** 20 famílias (375 de 376 cobertos; `outro` 1 erro); 14 passam a régua e
  12 têm um padrão que recorre sozinho; passam só somando `sintaxe_outra` (12) e `data_ou_hora` (9); não passam
  (1 mês) "Número inválido" 23, JSON ausente 13 e índice de lista com texto 7. **Pistas que atravessam famílias:**
  (A) `round`/formato em texto (45, todos CalculoTrabalhista) e a soma entre tipos (41 de 52 do mesmo papel) têm 31
  erros cada em agosto: valor numérico que chega como texto (cerca de 86 erros, 6 milhões de tokens); (B) barra
  invertida no código do ContestacaoCivel em jul/ago: barra no fim da linha 32 (30 do papel) + f-string + 8 do
  `decodificar_barra` do balde do sintoma (cerca de 45); (C) `invalid syntax` 75 erros e 3,37 milhões de tokens, o
  único em que o agente quase não se corrige (33% dos passos seguintes sem erro); (D) construtor de DataFrame 19
  (JoogleAnalytics, 84% se corrigem); (E) `object is not callable` 7, com nomes de ferramenta na linha (pode ser o
  Ajuste 37). Cuidado: agosto teve mais execuções e taxa de erro por ActionStep de 6,7% → 15,7%, então parte das
  rajadas é volume.
  **Primeira leitura no ambiente (13/11, `[assistido]`, um leitor):** (A) 86 erros: o valor em texto vem de retorno
  de ferramenta em 79, de arquivo ou JSON em 5 e é escrito pelo agente em 2; formato com símbolo de moeda 43, com
  ponto 36, com vírgula 5; no passo seguinte o agente converte o texto em 68; só 1 execução tem as duas famílias
  (round/formato e soma); a taxa de agosto no CalculoTrabalhista é 3,3 vezes a dos outros meses (1,305% × 0,393%).
  (B) 44 erros: o texto com barra é literal escrito pelo agente em 20 de 20; barra: 11 escape digitado, 7 regex, 2
  caminho; nenhuma execução com mais de uma ponta; 40 de 44 no ContestacaoCivel em jul/ago e nenhum antes de julho
  (começo em julho, não efeito de volume). (C) 75 `invalid syntax`: a regra de forma concordou em 7 de 15 com a
  leitura e 45 ficaram em "outra": falta leitura aberta. (D) 19 DataFrame: "passou uma string" = 0; 10 de
  variável de passo anterior, 9 "outra". (E) 7 `not callable`: 0 de 7 com atribuição local, 7 de 7 "não deu
  para ver" (a fonte só guarda um passo para trás): inconclusivo, não contradiz. O agente sugeriu subir a indexação
  sem evidência nova (só a recorrência). **Proposta (tabela aprovada como hipótese de trabalho):** A, B e C a
  investigar; D, E, "ficam" e "em observação" como estavam. **Para fechar o A:** cada ferramenta devolve sempre o
  mesmo formato (memória: o formato de retorno) ou mistura (harness: o contrato da ferramenta)?
  **Continuação da leitura no ambiente (14/11, `[assistido]`, um leitor; o prompt, de uso único, foi apagado):**
  (A) as ferramentas do retorno em texto: `calcular_correcao_monetaria` 43 (0 em jan, 2 em mar, 8 em jul, 33 em
  ago), `calculadora_de_pedido` 7, `validador_calculo` 7, `indice_correcao_monetaria` 6 (só em jan),
  `metadados_processo` 5, `corrigir_e_salvar` 4 e mais cinco com 1 a 2; o formato do valor mistura dentro de 6
  das 11 ferramentas (na `calcular_correcao_monetaria`: moeda 23, ponto 16, vírgula 3, outro 1) — pode ser por
  campo, não por chamada (não medido); o formato "outro" só aparece em agosto; dos 18 "outra" do passo seguinte,
  16 inspecionam o tipo ou a estrutura antes (o agente não sabia) e 2 migram para outro erro. (B) o
  ContestacaoCivel só tem ActionSteps a partir de junho (196), 8.205 em julho e 22.501 em agosto: a taxa de B é
  0,158% em julho e 0,120% em agosto, ou seja, **é volume de um papel novo, não rajada** (isso derruba a pista
  "o ContestacaoCivel concentra o resíduo"); classe da barra: jul 11 escape digitado, 0 regex, 2 caminho; ago 16,
  7, 4; dos 11 de escape lidos, 10 são `\n` em aspas duplas. (C) das 45 "outra": 29 "linha fragmentada com
  sintaxe inconsistente", 11 "rótulo isolado sem expressão válida", 4 operador lógico no fim, 1 marcador de
  markup (validação do mesmo leitor 10 de 10); o passo seguinte vem sem erro em 14 de 29 das fragmentadas e em 3
  de 11 dos rótulos (7 migram para outra família).
  **Decisão (14/11, `decisoes.md`):** o A vira ajuste de regra em `U_tipo_retorno`; o C vai à leitura dos 75
  (hipótese: `e_texto` não pega rótulo curto nem texto em inglês). O contrato das ferramentas do A e a barra do B
  esperam a base 2.
  **Leitura do `invalid syntax` (ambiente, 16/11, `[assistido]`, um leitor):** reproduz 75 erros, 54 execuções, 9 meses,
  10 papéis. A hipótese de que a regra `e_texto` deixava passar texto em português **caiu**: só 13 de 75 (17%) são
  texto ou rótulo (o corte era um terço), 0 parecem português e 12 parecem inglês; relaxar a regra pegaria 23 dos 75.
  Categorias lidas (erros · tokens · passo seguinte): outra linguagem 20 · 0,75 mi · 14 mudam de erro; marcador de
  formato 20 · 0,92 mi · **14 repetem o mesmo erro**; deslize de Python 17 · 1,15 mi · 11 acertam; texto ou rótulo 13 ·
  0,24 mi · 8 mudam de erro; aspas ou fora do ASCII 4 · 0,29 mi; código cortado 1. Traços do script: erro na 1ª linha do
  bloco em 37, bloco com marcador de formato em 20, repetição na mesma execução em 21. Qualidade: o mesmo leitor releu
  15 casos às cegas e concordou em 14 (não é segundo leitor); 17 casos com confiança baixa; o traço "termina no meio"
  (20) não bate com o "código cortado" lido (1). **Teste no harness** (código sintético, `smolagents` 1.20.0, 1.22.0,
  1.24.0 e 1.26.0): cerca markdown, rótulo (`Thought:`, `Resposta:`) ou SQL dentro de `<code>` ficam no código
  executado e dão `invalid syntax` na linha 1; a cerca **sem** `<code>` o harness remove. **Proposta (decisão 1,
  pendente):** juntar pela cura (doc 09 §3, "causas diferentes, mesma cura") marcador, outra linguagem e texto ou
  rótulo (até 53 erros, 1,9 mi de tokens, 57%) estendendo `U_texto_solto` ("o bloco de código contém só Python");
  deslize de Python, aspas e cortado (22) ficam no resíduo.
  **Leitura do contrato (base 2, CalculoTrabalhista, 16/11):** os 4 prompts distintos do papel não têm instrução
  específica do papel, e o aviso de que o retorno é texto está em 0. Dos 78 erros do A atribuídos a uma ferramenta: 50
  (64%) a ferramenta **não declara o tipo de retorno** (`calcular_correcao_monetaria` 43, `corrigir_e_salvar` 4, três
  com 1), 15 declaram `str` com descrição incoerente (`calculadora_de_pedido` 7, `validador_calculo` 7,
  `calculo_vale_alimentacao_refeicao` 1), 7 declaram `str` coerente (`metadados_processo` 5, `calculo_horas_extras` 2) e 6
  declaram `float_ou_int` e devolveram texto (`indice_correcao_monetaria`). Base 1 × base 2: 9 de 11 ferramentas
  iguais; `calcular_correcao_monetaria` só existe na base 2 (e só em agosto: 16 chamadas, "string com ponto" em 16 de
  16); 3 ferramentas não estão em nenhuma das duas. As declarações `Returns:` não mudam entre os meses, mas o hash do
  bloco de ferramentas muda (fev para jun, jun para ago): o "sem mudança em agosto" do agente vale só para a
  declaração. A base 2 cobre jan, fev, jun e ago. Pontas soltas: o formato (base 2 "com ponto" 16 de 16 × base 3
  "com símbolo de moeda" 23 de 43) e a estabilidade do formato (quase tudo "não deu para ver"). **B:** o prompt do
  ContestacaoCivel (25 prompts) instrui `\n` e traz 50 exemplos de sequência de escape, 450 de caminho e 0 de regex; o
  erro é raro (40 em 30,9 mil passos, 0,13%) e 7 dos 40 são regex: presença da instrução, não prova da causa.
  **Proposta (decisão 2, pendente):** destino memória para o A, com a pista de harness (declarar o tipo de retorno e
  corrigir as descrições incoerentes). **Próximo:** uma rodada para cada decisão
  (as duas já rodaram, abaixo), com o critério de decisão fixado antes dos números (memória × harness × resíduo).
  **Segunda rodada do `invalid syntax` (ambiente, 16/11, `[assistido]`, um leitor):** derruba a regra por traços e o plano
  de estender `U_texto_solto`. Erro na 1ª linha do bloco: 37 de 75 (marcador 17 de 20, deslize 15 de 17, outra linguagem 3
  de 20, texto ou rótulo 0 de 13, aspas 2 de 4, cortado 0 de 1). Bloco com marcador de formato: 20 de 20 do marcador e 0
  das demais. Os 20 do marcador: **0 cercas markdown, 0 rótulos tipo `Thought:`, 4 tags e 16 "outro"**; a posição é o
  **meio** do bloco em 20 de 20 (nunca a 1ª linha). Os 20 de outra linguagem: HTML ou XML 9, SQL 3, outra 8; em 0 deles a
  1ª linha mostra a linguagem. "Termina no meio" (20): outra linguagem 15, texto ou rótulo 3, marcador 1, cortado 1 (é
  um traço do bloco, não a categoria "código cortado"). **Regra v0** (1ª linha: cerca markdown, rótulo de 1 a 2
  palavras com dois-pontos ou palavra SQL inicial): pega **2 dos 53** e 0 dos 22 restantes (zero falso positivo
  trivial, porque quase não pega nada). Dos 14 marcadores que repetem a mesma família, **13 repetem o mesmo marcador**
  no passo seguinte. **Leitura:** o teste sintético no harness (cerca, rótulo ou SQL **no começo** do `<code>` dão
  `invalid syntax` na linha 1) mostra que o mecanismo existe, mas **não é o que aconteceu nos casos reais**, porque o
  marcador está no meio do bloco; a regra por 1ª linha não separa; e a cura comum que sustentava juntar os 53 não está
  provada. **Decisão 1 (Rafael, 16/11): mais uma leitura (opção b)**, para dizer **o que** está no meio do bloco
  (hipóteses: H-a um texto longo em HTML ou markdown dentro de um literal de string mal fechado; H-b uma tag solta fora
  de string; H-c outra), por script, com a classe da linha apontada, se ela está dentro de uma string aberta, o literal
  longo antes dela e a repetição no passo seguinte (resultado abaixo).
  **Rodada do contrato na base 2 (ambiente, 16/11, `[assistido]`, um leitor; o prompt, de uso único, foi apagado):**
  (1) a `calcular_correcao_monetaria` devolve, nas 16 chamadas bem-sucedidas (todas em agosto), "só dígitos e um ponto
  decimal", sem "R$"; mas o formato vem do que foi **impresso** no log, e um número e um texto impressos são iguais;
  a base 3 achou "R$" em 23 dos 43 erros da mesma ferramenta (não explicado). (2) `validador_calculo` e
  `metadados_processo` têm sempre a mesma estrutura; a `calculadora_de_pedido` "varia" nas 47 chamadas, mas é um texto
  livre ("o valor calculado e o racional") e "outra" quer dizer "o script não reconheceu": **não é evidência de
  contrato instável**. (3) taxa de erro de valor em texto por chamada na base 2: zero em cerca de 115 chamadas (45 em
  agosto; 16 da ferramenta principal): **sem valor**, a amostra é pequena (0 de 16 é compatível com uma taxa de até
  uns 19%; com 1% por passo, esperaria-se menos de 1 erro). (4) sem erro, o agente quase nunca converte o valor (1 em
  cerca de 74 chamadas) e só imprime na maioria; 21 usam o valor direto numa conta sem erro (classificador
  heurístico). (5) o bloco de ferramentas muda por **troca de ferramentas**, não por mudança de descrição: jan e fev
  para jun entram `buscar_salario_legado`, `calculo_correcoes_monetarias`, `formatar_calculo_trabalhista` e
  `gera_boxplot_calculo_trabalhista` e saem `calculo_PLRPR` e `envia_excel_para_usuario`; jun para ago entram
  `buscar_salario` e `calcular_correcao_monetaria` e saem `buscar_salario_legado` e `indice_correcao_monetaria` (a
  ferramenta de 43 erros **substitui** outra); nenhuma das 11 ferramentas do A mudou de descrição. (6) a base 2 tem 9
  meses (dez/2025 a ago/2026, de 4 a 454 execuções por mês); março e julho existem. (7) `invalid syntax` na base 2: 14
  erros, todos em fev/2026 e no CalculoCivel; a 1ª linha é Python em 13 e rótulo em 1; o trace **guarda a resposta crua
  antes do parser** (14 de 14) e em 0 há cerca, rótulo ou SQL dentro do `<code>`: **não replica** o padrão da base 3
  (75 erros, 10 papéis, 9 meses). **Correções registradas (16/11):** (a) o "64% sem tipo de retorno declarado" é o
  resultado de um script que só conhecia `object`, `str`, `float_ou_int` e `dict`: o `smolagents` aceita `string`,
  `number`, `object`, `any` e outros (`def f(x: string) -> string:`); as 5 ferramentas em "outro" (a principal e
  `corrigir_e_salvar`, `envia_excel_para_usuario`, `corrigir_pela_selic_ajustada`, `gera_boxplot_calculo`) podem ser
  `string` (contrato claro) — **não provado**; (b) "formas diferentes" e "nasceu sem contrato" eram leituras minhas
  sem evidência e foram retiradas; (c) a evidência sólida é a mensagem do Python (`'str'`, `__round__`), e a
  recuperação do agente (84 de 86: 68 convertem, 16 inspecionam o tipo antes) é leitura de um leitor.
  **Critério do Rafael (16/11) para o destino do A:** o contrato diz texto com clareza e o agente trata como número →
  **memória** (unidade `U_tipo_retorno`), e consertar a ferramenta não faz sentido; contrato **ambíguo** ou
  contraditório sobre o tipo, ou ferramenta que devolve tipo diferente do declarado → sinal de **harness**; o agente
  erra, entende e se recupera → evidência forte de memória. **Aplicação aos 86:** contrato diz texto sem ambiguidade 15
  (`metadados_processo` 5, `calculo_horas_extras` 2, `validador_calculo` 7, `calculo_vale_alimentacao_refeicao` 1);
  ambíguo sobre o tipo 7 (`calculadora_de_pedido`: "valor calculado" × `Returns: str`, lido na base 1); declara
  número e devolveu texto 6 (`indice_correcao_monetaria`, só em janeiro, não verificado); **dependem do tipo exato**
  50 (a principal 43 e 3 ferramentas com 6 erros, ausentes do prompt da base 2); não vêm de ferramenta 8 (arquivo ou
  JSON 5, escrito pelo agente 2, outro 1). Fora da regra: uma unidade tem um destino só (os 13 de possível harness
  ficam na memória, com a pista por ferramenta); escopo da regra (exigir `'str'` na mensagem; exigir que o valor tenha
  vindo de ferramenta, pela função que já rastreia a origem da variável) — o filtro de origem foi depois descartado
  (abaixo). **Checagem do tipo exato (ambiente, 16/11, `[assistido]`, um leitor; o prompt, de uso único, foi
  apagado):** a assinatura é `-> object` em todas as ferramentas presentes no prompt, nas bases 1 e 2. A primeira
  versão marcou a linha de retorno como "não diz" porque o tipo fica na linha de baixo do `Returns:`; refeita lendo
  o primeiro token da linha seguinte, bate com a base 1 lida diretamente: `Returns: str` em `calculadora_de_pedido`,
  `validador_calculo`, `metadados_processo`, `calculo_horas_extras` e `calculo_vale_alimentacao_refeicao`;
  **`Returns: float` em `indice_correcao_monetaria` e em `calcular_correcao_monetaria`** (só na base 2); sem linha
  de retorno em `envia_excel_para_usuario`; `corrigir_e_salvar`, `corrigir_pela_selic_ajustada` e
  `gera_boxplot_calculo` não estão no prompt das bases 1 e 2 nem como chamada na base 2 (há uma
  `gera_boxplot_calculo_trabalhista`). A descrição chama o resultado de "valor" em `calculadora_de_pedido`,
  `calcular_correcao_monetaria` e `calculo_horas_extras`. **Quem transformou o número em texto** (base 3, por
  script, nos 49 erros das duas ferramentas que declaram `float`): a variável da conta veio **direto do retorno da
  ferramenta** em 48 (`calcular_correcao_monetaria` 42: mar 2, jul 8, ago 32; `indice_correcao_monetaria` 6: jan 4,
  fev 2), de um campo do retorno em 0, **passou por formatação do agente em 0**, não deu para ver em 1; "R$" aparece
  em outra parte do código em 18 dos 48. **Decisão 2 (16/11, `decisoes.md`):** 49 para `H_contrato_ferramenta`
  (harness: o contrato diz `float` e a ferramenta entrega texto) e 37 para `U_tipo_retorno` (memória: o contrato
  diz `str` no docstring e o agente não converteu, 22; retorno sem `Returns:` ou de contrato desconhecido, 7; o
  valor veio de arquivo, JSON ou do próprio agente, 8). Interpretação de cada Ajuste antes do código.
  **Ajuste 39 (implementado, 16/11; livro-razão):** texto numa conta no fim do `submecanismo()` (só alcança o resíduo):
  `H_contrato_ferramenta` (`tipo_de_retorno_descumprido`) quando a variável veio de uma ferramenta cujo contrato
  declara número — no prompt (bases 1 e 2) ou, na base 3, em `CONTRATOS_DE_RETORNO_CONHECIDOS` (as duas ferramentas de
  correção monetária, provisório) —, `U_tipo_retorno` no resto. Ensaio na base 1: 0 de 498 mudam. **Rodada
  `c1e1b338fe6b9cd4` (16–17/11):** só os erros de texto numa conta mudaram (resumo do manifesto igual, as 11 famílias
  com os mesmos erros); `H_contrato_ferramenta` +46 (16 → 62), `U_tipo_retorno` +37; resíduo **420 → 337** (94
  padrões, 16 recorrentes); encontro: 0 divergências; re-entrada do sandbox: entraram 47, mudaram de parte 0.
  Depois: o Ajuste dos 17 do `invalid syntax` (`H_bloco_code`).
  **Ajuste 40 (implementado, 17/11; livro-razão):** todo erro de sintaxe com `<code>`/`</code>` no código vai para
  `H_bloco_code` (`bloco_mal_fechado`), nas bases 1 e 3 (decisão de 17/11: na base 1 o mesmo erro estava em
  `U_texto_solto`). Ensaio na base 1: 23 de 498 mudam (`U_texto_solto` 33 → 10, `H_bloco_code` 33 → 56); a regex do
  harness reproduzida na resposta do modelo dá o código que falhou em 23 de 23. **Rodada `dbd40c0f4d3604b1` (18/11):**
  resumo do manifesto igual, as 11 famílias com os mesmos erros; 195 erros entram em `H_bloco_code` (4.592 → 4.787):
  159 de `U_texto_solto` (**190 → 31**, segue candidata), 13 de `U_texto_literal` (152 → 139) e 23 do resíduo; resíduo
  **337 → 314** (92 padrões, 16 recorrentes; `codigo_mal_escrito` 126 → 103); encontro: 0 divergências.
  **Próxima leitura (aprovada pelo Rafael, 18/11):** indexação recusada (34), barra invertida com f-string (38) e construtor
  de DataFrame (19). **Critério fixado antes dos resultados, por subgrupo (um grupo pode ter vários destinos):** unidade que
  já existe, se um sinal observável por script reproduz a leitura em pelo menos 80% do subgrupo; harness, se o contrato promete
  um tipo e a ferramenta entrega outro, se o contrato é ambíguo ou se o agente repete sem se recuperar; memória nova, se o
  subgrupo tem 3 execuções, 2 meses e uma cura só; reforço, só se o prompt traz a instrução; sem sinal observável, fica no
  resíduo com o motivo. **Os outros 124 erros** (fora esses 91 e os 55 do `invalid syntax`) não têm destino decidido: os
  padrões deles serão comparados com as unidades que já existem.
  **Terceira rodada do `invalid syntax` (ambiente, 16/11, `[assistido]`, um leitor; o prompt, de uso único, foi
  apagado):** nos 53 do grupo-alvo (marcador 20, outra linguagem 20, texto ou rótulo 13), a linha do erro começa com
  letra em 43, tem uma tag no meio em 5 e começa com símbolo ou fecha-tag em 5; as tags achadas são todas `code` (6).
  **H-a caiu:** a linha está dentro de uma string aberta em 1 dos 53 e em 1 dos 22 de controle (não separa). Texto
  longo antes da linha: 9 de 53. **O bloco contém `<code>` ou `</code>` como texto em 17 dos 53** (marcador 5, outra
  linguagem 9, texto ou rótulo 3; o controle não foi contado neste traço); `final_answer` depois da linha do erro em
  13. Dos 13 que repetem o marcador, 12 repetem a mesma classe de linha no passo seguinte. A reclassificação dos 24
  sem nome só deu classes de forma ("começa com letra, fora de string"), não causa. **Divergência entre rodadas:** a
  posição "1ª linha" deu marcador 17 e outra linguagem 3 de 20 na rodada 2, e 8 e 14 na rodada 3 — os traços de
  posição não são confiáveis. **Teste no harness** (`smolagents` 1.26.0, código sintético): o modelo esquece de fechar
  um bloco e abre outro (`<code>` … texto … `<code>` … `</code>`); o harness pega do primeiro `<code>` ao primeiro
  `</code>` e cola tudo: `invalid syntax` na linha de texto do meio, fora de string, com a tag no código extraído e o
  `final_answer` depois — o retrato medido; com os dois blocos fechados, roda. **Decisão 1 (16/11, `decisoes.md`):**
  os 17 com a tag no código viram candidatos a um 7º mecanismo de `H_bloco_code` ("bloco mal fechado", harness;
  regra sem leitura: o código que falhou contém `<code>` ou `</code>`); os outros 58 ficam no resíduo com motivo.
  Antes do Ajuste, a interpretação conta a regra nos 75 e nos erros das outras unidades (falso positivo).
  **Fechado em 18/11:** o resíduo fica em **314 erros** (270 de causa não identificada e 44 de sintoma não reconhecido;
  rodada `dbd40c0f4d3604b1`, 92 padrões, 16 recorrentes). Os 215 lidos ficam no resíduo, sem Ajuste: nenhuma categoria teve
  sinal observável e a releitura às cegas repetiu a categoria em 4 de 15 (Parte A) e 2 de 15 (Parte B). Hipóteses abertas:
  lista fora do tamanho e "Número inválido" → [`decisoes.md`](../../decisoes.md) (18/11).
- [x] **#55** **O degrau 2 e as funções embutidas** — fechado em 21/10 (Ajuste 28). O `conferir_memorias.py` lê, em
    `--funcoes`, as funções embutidas testadas uma a uma no interpretador (`pipeline/validacao/historico/testar_sandbox_funcoes.py`
    → `analysis/registros/funcoes_sandbox.json`; smolagents 1.26.0: 111 funcionam, 40 barradas); a memória E passa na
    checagem do ambiente com o prompt da base 1 → dossiê do sandbox §2h, 22; [`decisoes.md`](../../decisoes.md) (21/10).
- [x] **#48** **As memórias pequenas do sandbox: a régua de memória rara** — fechado em 20/10. Das 6 que falham na
    recorrência, as 5 de "import fora da lista" ficam monitoradas como *memória de reforço* (repetem o prompt) e a
    `U_sandbox.B.RespostaBacen` (1 erro) como *memória rara*; nenhuma é injetada; as duas no nível da memória (o
    catálogo; `16`, "Dois níveis") → [`decisoes.md`](../../decisoes.md) (20/10), dossiê §2h.
- [x] **#49** **A parte B do sandbox no OBFCivel: o `get_document_text` é sinal de harness** — fechado em 20/10. Na base 2
    (`contar_ferramentas_prompt_base2.py`), as 63 execuções do OBFCivel (abr–ago/26, as 4 versões do
    prompt, um só conjunto de ferramentas declaradas) citam `get_document_text` e não a declaram; na base 1, 11 de 11.
    Decisão do Rafael (20/10): harness — o Ajuste 26 entra no #50 (3); o resto da parte B segue memória do OBFCivel →
    [dossiê](../propostas/U_sandbox/dossie_base3.md) §2h, [`decisoes.md`](../../decisoes.md) (20/10).
- [x] **#12** **Piloto de mineração de ponta a ponta: inventário do sandbox** — fechado em 19/10. Na base 3, rodada
    `aedb9b5db70d6c92` (código com os Ajustes 21–23 e as emendas 1–6 do racional): os 9 passos do `minerar.py` fecham —
    1.401 erros, cobertura 99,6%, 75 medidas iguais à auditoria independente, **14 memórias** no esquema 0.3 (C global
    656 erros, E global 488, B por papel 2, D por papel 10), todas registradas no catálogo
    [`registros/memorias.json`](../../registros/memorias.json) (Ajuste 22). No caminho: a introspecção e o `eval` da
    verificação de existência saíram para o harness (Ajustes 21 e 23), o script foi validado 6 vezes (laudo em
    `propostas/U_sandbox/validacao.md`) → [dossiê](../propostas/U_sandbox/dossie_base3.md) §2d; `decisoes.md`, 19/10.
- [x] **#47** **Comparação base 1 × modo observado: 82 erros em "unidade diferente"** (81 de `U_contrato_dict` e 1 de
  `U_tipo_retorno` caem em `X_causa_nao_identificada` no modo observado). O `03-procedimento-validacao.md` registra 83
  pendentes e 0 em unidade errada; o resultado atual (já antes do Ajuste 21, conferido em 19/10 com o código de antes) é 82
  em unidade diferente. Achar desde quando e por quê, e corrigir o procedimento ou o código.
  → **Causa: o script de comparação, não o pipeline.** Desde o Ajuste 18 (14/10) a fonte padrão é a extração v2 (sem corte
  de texto), e o `comparar_base1.py` lia a base 1 pela porta da query (que reproduz o corte da v1) como se fosse v2: as 81
  mensagens cortadas eram tratadas como inteiras e, sem o trecho que a regra procura, caíam no resíduo. Com
  `carregar_carga(path, "v1")`: 415 na mesma unidade, 83 pendentes, 0 em unidade diferente — o que o `03` registra.
  Corrigido em 19/10.
- [x] **#42** **Conferir a rodada nova contra a `609c…`** por hash (`validacao/comparar_rodadas.py`, escrito e ensaiado na
  base 1 em 16/10, saída 0; no ambiente da base parou: a amostra do campo inexistente está fora do manifesto nas duas rodadas —
  pendência na Etapa 2) e a tabela nova contra a triagem e a fonte → a `96958e65…` não muda nenhum número da `609c…`
  (resumo 29 campos iguais; 76 artefatos com o mesmo hash; perfis diferem só no `rodada_id`; as duas tabelas novas
  conferem com o resumo e a fonte, 21 papéis, diferença 0). O "ausente" era o caminho de 260 caracteres no OneDrive,
  que o script não abria pelo `caminho_io`: `6909c21`, `08daa7f`; rodado no ambiente da base e validado pelo Rafael em 16/10
  → [Etapa 2](#etapa-2--rodada-nova-no-ambiente-da-base-e-conferência-42).
- [x] **#44** **Localizador do arquivo final da memória na base 3** (`step_ref` + fonte + rodada no lugar do `idx`;
  esquema v0.2) — pré-requisito do piloto (#12) → esquema 0.2 e `validar_memoria.py` aceitando os dois localizadores;
  aprovado pelo Rafael em 16/10, com o arquivo saindo inteiro do ambiente da base (só hashes, sem `exec_id`); 9 testes novos, 212
  na suíte → livro-razão, [Ajuste 19](../../pipeline-entre-bases.md#ajuste-19--o-arquivo-final-da-memória-aponta-o-caso-por-hash-na-base-3-esquema-02).

- [x] **#40** **Auditoria dos gráficos da parte 1 do relatório (painel), um por um** (aberta em 15/10; mesma regra do #36: Rafael
  audita, a correção é só registrada aqui e aplicada em lote quando a auditoria fechar). Ordem do painel: cobertura, destinos, frequência × custo,
  concentração por papel, papéis das candidatas, linha do tempo, depois do erro, pendentes (+ os três da rodada:
  genealogia, tokens por unidade, papel × unidade).

  | # | Gráfico | O que a conferência achou | Correção proposta | Estado |
  |---|---|---|---|---|
  | 1 | Cobertura das regras (`cobertura.png`) | Os números conferem (26.441 + 2.056 + 895 = 29.392; 514 + 215 + 15 + 5 = 749; soma 30.141; a soma de todas as unidades da triagem dá 29.392). O **título errava a leitura**: "29.392 caem numa unidade" — observável é "a regra tem a evidência para decidir", não "reconhecido"; dos 29.392, 565 são resíduo (`X_*`), 5.764 são sinal de harness e 5.728 são não-memória, e só 28.827 (95,6%) caem numa unidade reconhecida. Cores só explicadas no título, cinza dos pendentes quase invisível, sem os totais dos dois grupos, eixo sem ponto de milhar (rótulos com), só contagem (a tabela acima já tem % e tokens), nome do motivo opaco. | Título "a regra tem a evidência para decidir em X de Y (97,5%)" + linha do resíduo (28.827, 95,6%); legenda com os totais e os tokens dos dois grupos (pendentes: 0,9% dos tokens contra 2,5% dos erros); cinza mais escuro; rótulos "n (%) · mi tokens" com "<0,1%"; eixo com ponto de milhar; "regra pela mensagem (inteira)" → "mensagem de erro inteira basta"; a linha do resumo "Caem numa unidade" → "A regra tem a evidência para decidir". | **Registrado em 15/10; correção NÃO aplicada** — o código (`painel.figura_cobertura`) só muda quando fecharmos o gráfico. Quando aplicar, mudar também o texto "caem numa unidade" no [relatório](02-relatorio-achados.md) (resumo inicial e leitura da tabela de cobertura), a linha do resumo do painel e o nome do motivo na tabela |
  | 2 | Genealogia: família → assinatura → mecanismo → unidade → destino (`genealogia_observada.png`; gerada por regra, `genealogia_sankey.py`) | Sem defeito de conta (cada coluna soma os 30.141 erros; U_sandbox 3.653 = 2.997 + 656). **Defeito de leitura (visto por Rafael na figura inteira):** os rótulos dos nós pequenos ficam um embaixo do outro, sem folga, e fitas finas de cores diferentes passam por baixo e por dentro dos textos (1ª coluna: Sintoma não reconhecido 189, Suposição sobre dados 106, Erro crítico 25, Infra/LLM 4; 2ª: Texto do documento colado em literal 795, String não fechada 207, Data DD/MM 26, Indentação inválida 2, e Timeout 1.117, Sintoma 189, Formato/valor 106, Limite de passos 25, Falha do LLM interno 4; 3ª: `codigo_mal_escrito` 126 e `texto_solto_no_codigo` 190); "Mecanismo pendente – falta de evidência · 749" termina no nó da coluna seguinte. **Causa no código:** nó com altura mínima 0,16 + espaço 0,12 = 0,28 por nó, quase a altura do texto; fundo do rótulo 75% opaco. **Outros pontos:** a altura mínima infla os nós abaixo de ≈ 334 erros (0,16 ÷ (3,4 ÷ 7.101)) — o nó de 1 erro é desenhado como um de 334, então a espessura só vale como volume acima disso; as colunas "unidade" e "destino" são 1 para 1 (o código diz) e a segunda repete a primeira; título com "30,141" e rótulos sem separador ("7101", "5764"); a coluna "mecanismo" mostra identificadores (`harness_bloco_code`, `nome_de_step_que_falhou`); legenda de cores com 12 itens em uma linha (≈ 21,3 de 21,5 pol por estimativa; **vista cortada nas duas pontas** — o primeiro item perde o marcador e o último, "Evidência insuf…", é cortado; é mais larga que o Sankey inteiro; falta abrir o PNG para separar figura de preview). **Conferido por Rafael em 15/10:** os rótulos de destino não saem da borda (a estimativa anterior estava errada); sem "Como ler" (largura = erros, não tokens; cor = família). **A conferir:** "Protocolo do harness" 4.591 na 1ª coluna e `H_bloco_code` 4.592 — um erro de outra família entra nessa unidade (olhar as arestas que chegam em `harness_bloco_code` no `genealogia_arestas.csv`). | (a) Mais espaço entre nós pequenos (só os abaixo do mínimo); (b) fundo do rótulo opaco com contorno branco; (c) afastar rótulos vizinhos que ainda encostem, com traço ligando ao nó; (d) **a decidir:** agrupar a cauda (nós < ~30 erros) em "outros" colorido pela família — conflita com a decisão de 24/09 de não ter agregados; (e) aviso de que a espessura só vale como volume acima de ≈ 330 erros; (f) número em pt-BR (30.141, 7.101); (g) nome legível no mecanismo, identificador entre parênteses; (h) legenda em 2 linhas; (i) **a decidir:** juntar "unidade" e "destino" numa coluna; (j) "Como ler" ao lado. | **Registrado em 15/10; nada aplicado** |
  | 3 | Tokens dos erros por unidade (`unidades_observadas.png`; `mineracao_observada.grafico_unidades`) | As barras conferem com a coluna "Tokens (mi)" da triagem. **Defeitos:** (1) o título diz "30,141 erros" mas as barras são só as unidades observáveis (29.392 erros, 587,7 de 592,9 mi tokens; os 749 pendentes, 5,1 mi, ficam fora) e o número está em inglês; (2) sem legenda de cores — a cor é a família do erro, explicada só na genealogia — e o que o leitor quer (candidata × harness × resíduo × crítico) só está no texto do rótulo; (3) sem valor nas barras (as três menores são invisíveis) (o subtotal por destino já existe no gráfico "Para onde vão os erros e os tokens": candidatas 65% dos tokens e 57% dos erros, sinal de harness 19%, harness/infra 11% — conferido contra a triagem); (4) texto técnico ("custos conhecidos de n", "silenciosas não medidas", "atribuídos") e identificadores (`U_tipo_retorno`) no lugar do nome da lição; (5) não diz que o número é o dos tokens do passo que errou, não o da recuperação, nem quantos erros ficam sem token conhecido; figura sem "Pergunta / Como ler / Limitação" no painel (entra só pela lista `FIGURAS`). | (a) Título com a população certa e em pt-BR ("29.392 erros observáveis; 749 pendentes ficam fora"); (b) **sem cor, marca nem texto de destino** (decisão de 15/10 em `decisoes.md`: "erro é erro" nos gráficos de volume, taxa e custo; o destino mora nos gráficos de destino) — cor por família com legenda (ou neutra) e rótulo sem o "candidato observado"; **decidido por Rafael em 15/10: sem exceção, cor por família com legenda (isto desfaz a escolha "cor por destino" dada antes, que contradizia a decisão); o destino e o tipo da memória ficam no #38, que entra na parte 1**; a coluna "Tokens (mi)" da triagem repete os números deste gráfico; (c) valor e % em cada barra ("207,0 mi · 34,9%"), sem repetir o subtotal por destino (já está no gráfico de destinos; usar as mesmas cores e legenda dele); (d) nome da lição com o identificador entre parênteses; (e) eixo "Tokens dos passos com erro (milhões)", sem jargão; (f) "Como ler": o que mede (passo que errou, não a recuperação), é teto (hipótese) e não economia, e quantos erros estão sem token conhecido (a contar); (g) entrar em "Leituras" com Pergunta / Como ler / Limitação. | **Registrado em 15/10; nada aplicado** |
  | 4 | Erros por papel × unidade (`papel_unidade.png`; `mineracao_observada.grafico_papeis`) | **Cobertura incompleta:** as colunas são só as 12 unidades `U_*` (10 candidatas + `U_contrato_dict` + `U_verificacao_try_nameerror`) = 23.074 dos 29.392 erros observáveis (78,5%); faltam `H_bloco_code` 4.592, `H_timeout_ferramenta` 1.117, `H_infra_llm` 19, resíduo `X_*` 565 e `C_limite_passos` 25 (6.318 erros), embora o título diga "erros observáveis por papel × unidade" — é o mesmo filtro que limita o gráfico 9 das taxas (`mineracao_observada.py`, linha 135, só unidades de memória em `triagem_por_papel`). Escala de cor linear em azul sem barra de cores: poucas células (5.762, 2.674, 2.613, 2.385, 1.584, 1.399) pintam tudo e quase todas as outras ficam brancas. Contagem absoluta: um papel que roda mais tem mais erros (o título avisa "não taxa de falha"). O "*" (recorrência da célula: ≥ 3 execuções e ≥ 2 meses) só é explicado no subtítulo e não é tamanho: 92 sem asterisco ao lado de 30\*. Sem separador de milhar ("2613", "5762"), `base3` e identificadores `U_…` rotacionados. **A conferir no PNG:** (1) as células parecem borradas nas laterais (suavização do `imshow`; a correção seria `interpolation="nearest"`); (2) o último rótulo de papel aparece como "ontestacaoCivel" (sem o C) e depois de `managerAgent`, porque o `pivot` ordena por texto e o "o" vem depois do "m". **Explicação do Rafael (15/10): é o ContestacaoCivel; o regex que gera o nome na origem (a tabela/consulta da empresa) captura "ontestacaoCivel".** Conferido no repositório: o nosso código não extrai o nome do papel, lê a coluna `papel` como vem (`adaptador_trace.py:233`); a consulta só faz `NULLIF(TRIM(papel), '')`; a junção das taxas usa o `papel` como parte da chave e conferiu no ambiente da empresa (a trava `toda_chave_da_fonte_nas_contagens` passou) — então a fonte e as contagens têm o mesmo texto e **a junção não corre risco**; o problema é só o nome. **Os documentos usam as duas grafias:** o relatório (`02`, a seção dos papéis por unidade, linhas ≈ 259–272) escreve `ontestacaoCivel`, o resto escreve ContestacaoCivel. **Decidido por Rafael em 15/10:** um mapa de exibição no pipeline (só o rótulo; a chave da junção e os hashes não mudam) e os documentos padronizados em ContestacaoCivel; a correção do regex na origem fica para quando houver consulta nova (pedido B/C). `managerAgent` e `JoogleAnalytics` são nomes reais (confirmado). **Leituras do Rafael conferidas célula a célula (15/10):** `U_tipo_retorno` está em 17 papéis mas 5 têm 97% (ContestacaoCivel 2.385 = 45%, RespostaBacen 889, CalculoTrabalhista 680, OBFCivel 638, JoogleAnalytics 576; soma da coluna = 5.319); ContestacaoCivel concentra `U_verificacao_try_nameerror` 5.762 (sinal de harness), `U_sandbox` 2.674 e `U_tipo_retorno` 2.385; RoteadorCivel concentra `U_arg_nomeado` 2.613 (67% da unidade) e `U_repr_colado` 1.584 de 1.588 — mas contagem absoluta não é propensão (a taxa por papel é o #37). Sem "Pergunta / Como ler / Limitação" no painel (entra só pela lista `FIGURAS`). | (a0) **total por papel na margem direita e total por unidade embaixo** (o que era único do gráfico 8, cortado em 15/10); (a) Todas as unidades, **sem agrupar nem marcar por destino** ("erro é erro", `decisoes.md` 15/10), ordenadas por erros — usa a tabela de erros e tokens por unidade × papel de todas as unidades (a opção A do gráfico 9, **aprovada em 15/10**); (b) **retirado por Rafael em 15/10: a parcela de cada unidade por papel é o gráfico 7**; este fica com as contagens; a taxa por papel fica no #37; (c) escala de cor com barra de cores e `nearest`; (d) o "*" explicado ao lado ("recorre nesse papel"); (e) números em pt-BR e nome da lição no rótulo da coluna; (f) mapa de exibição do nome do papel ("ontestacaoCivel" → "ContestacaoCivel"), também nas taxas e no relatório — **decidido em 15/10: sim**; (g) entrar em "Leituras" com Pergunta / Como ler / Limitação. | **Registrado em 15/10; nada aplicado** |
  | 5 | Para onde vão os erros e os tokens (`destinos.png`; `figuras_painel.destinos`; já em "Leituras", com Pergunta / Como ler / Limitação) | **Os números conferem** (tokens: candidatas 387,0 ÷ 592,9 = 65%, sinal de harness 112,0 = 19%, harness/infra 64,2 = 11%; erros: 17.308 ÷ 30.141 = 57%, 5.764 = 19%, 5.728 = 19%) e o código trava se uma decisão da triagem ficar sem faixa. **Ajustes:** (1) o título diz "65% dos tokens estão em candidatas" mas a base são os **tokens dos erros (592,9 mi = 15,9% dos 3.729,3 mi do sistema)**: sem isso lê-se como 65% do gasto; as candidatas são 10,4% do gasto total (o teto de economia, hipótese); (2) só as faixas de 4% ou mais têm valor: crítico, resíduo, sem recorrência e pendente ficam sem número (resíduo: 565 erros, 21,9 mi; pendente: 749 erros, 5,1 mi; crítico: 25 erros, 2,5 mi; sem recorrência: 2 erros) — pôr contagem e mi de tokens na legenda; (3) só percentual: pôr também o absoluto (erros e mi tokens) em cada faixa ou na legenda; (4) o "como ler" diz que a diferença entre as barras mostra onde o erro é mais caro, mas não dá o número: tokens por erro — candidatas ≈ 22,4 mil, média ≈ 19,7 mil, sinal de harness ≈ 19,4 mil, harness/infra ≈ 11,2 mil; (5) o eixo "% do total" não diz de quê (de erros / de tokens de erro); (6) legenda com termos internos ("sem recorrência demonstrada", "pendente (falta dado na extração)"); (7) a ordem das barras (tokens em cima) é a inversa do título (erros primeiro); (9) **os cinzas da legenda se confundem** — harness/infra (cinza escuro: 5.728 erros = 19%, 64,2 mi = 11%), sem recorrência (cinza claro: 2 erros) e crítico (azul-marinho) — e Rafael leu os 11% e 19% como "sem recorrência"; usar cores bem distintas e valor na legenda; (8) o "sinal de harness" é uma unidade só (`U_verificacao_try_nameerror`, 5.764 erros) — dizer na legenda. Cores e nomes de destino valem só para os gráficos de destino (este e o gráfico 9 das taxas); os de volume e custo por unidade não usam cor por destino (decisão de 15/10). | (a) Título com a base: "…65% dos tokens dos erros (10,4% do gasto total do sistema)"; (b) legenda com contagem e mi de tokens de cada destino; (c) absolutos nas faixas ou na legenda; (d) tokens por erro no "Como ler" (calculado da triagem, não escrito à mão); (e) eixo "% de cada barra" e erros em cima; cores distintas para harness/infra, sem recorrência e crítico; (f) nomes de legenda claros e a unidade do sinal de harness citada; **sem decisão pendente** | **Registrado em 15/10; nada aplicado** |
  | 6 | Frequência × custo por erro (`frequencia_custo.png`; `figuras_painel.frequencia_custo`; já em "Leituras") | **Os valores conferem** com a triagem (tokens por erro: `U_tipo_retorno` 38,9 mil = 207,0 mi ÷ 5.319; `U_verificacao_try_nameerror` ≈ 19,4; `U_sandbox` ≈ 19,1; `U_arg_nomeado` ≈ 13,1; `H_bloco_code` ≈ 7,6; `U_repr_colado` ≈ 4,1; média 20,0 mil = 587,7 mi ÷ 29.392, só observáveis). **Defeitos:** (1) o título "a maior em tokens (U_tipo_retorno) custa 38,9 mil por erro" se lê como "a mais cara por erro", mas o ponto mais alto é `C_limite_passos` (≈ 100 mil, 25 erros), seguido de `X_causa_nao_identificada` e `U_texto_solto` (≈ 43–44 mil); a leitura certa é que `U_tipo_retorno` é a única unidade grande bem acima da média (a outra acima é `H_timeout_ferramenta`, ≈ 25,9); (2) rótulos sobrepostos no canto inferior direito (`U_sandbox` atrás da bolha de `U_verificacao_try_nameerror`; `U_nome_inventado` sobre `U_estado_perdido`; `U_campo_inexistente`, `U_arg_nomeado`, `H_bloco_code` sobre as bolhas; `U_texto_solto` coberto por `X_causa_nao_identificada`); (3) `C_limite_passos` estica o eixo vertical e comprime os outros 18 pontos; eixo horizontal só em 10¹, 10², 10³; (4) tamanho = execuções, sem legenda, quase repete o eixo horizontal, e o gráfico não mostra o peso total (erros × custo por erro), que é a pergunta dele; (5) cor = família do erro, sem legenda; (6) o "Como ler" afirma como fato "alto quer dizer que o erro acontece tarde ou num papel de contexto grande" (hipótese não testada) e a Limitação diz que a entrada × saída é hipótese, o que as taxas (gráfico 7) já medem; **Leitura do `C_limite_passos` (Rafael, 15/10, conferida):** 25 erros e 2,5 mi de tokens = ≈ 100 mil por erro, cerca de 5× a média, por isso está no alto; pesa 0,4% dos tokens dos erros, então é caro por erro e pequeno no total. **Hipótese não testada:** o custo do passo é quase todo contexto acumulado e o limite de passos ocorre no fim de uma trajetória longa; testar com a posição do passo e o tamanho do contexto nos 25 casos. O número é só o passo do erro, não a execução inteira (custo das 25 execuções: medida possível com o pedido A, não pedida). (7) a média aqui é 20,0 mil (observáveis) e a da linha 5 é 19,7 (todos os erros) — padronizar e dizer a base; a população (29.392 observáveis, sem os 749 pendentes) não está no título. | (a) Título: "só `U_tipo_retorno`, entre as grandes, custa bem mais que a média por erro"; (b) separar os rótulos (afastar com traço ao ponto, ou rotular só as unidades com ≥ 300 erros e listar as outras ao lado); (c) eixo vertical sem estourar (cortar em ≈ 60 mil com seta para `C_limite_passos` = 100 mil, ou escala log) e eixo horizontal com 10, 100, 1.000; (d) **tamanho = tokens totais da unidade, sem curvas — decidido por Rafael em 15/10** (hoje o tamanho é o número de execuções distintas da unidade); legenda de tamanho com 2 ou 3 referências em mi de tokens; (e) sem cor por destino ("erro é erro"); cor por família com legenda, como na genealogia; (f) "Como ler" sem a hipótese como fato (ou rotulada como hipótese) e Limitação atualizada com a entrada × saída medida nas taxas; (g) base da média e população no título | **Registrado em 15/10; nada aplicado** |
  | 7 | Concentração de cada candidata por papel (`concentracao_papel.png`; `figuras_painel.concentracao_papel`; já em "Leituras") | **Os números conferem** com o gráfico 4 (`U_repr_colado` 1.584 de 1.588 no RoteadorCivel = 99,8%; `U_arg_nomeado` 2.613 de 3.927 = 67%; `U_tipo_retorno`: 5 papéis têm 97% dos 5.319). **Defeitos:** (1) as três faixas azuis são por posição (1º, 2º, 3º papel), o mesmo tom não é o mesmo papel entre linhas, e o nome só aparece se couber — em `U_campo_inexistente` o 2º e o 3º não têm nome nem número, em `U_sandbox` e `U_arg_nomeado` o 2º e o 3º ficam sem nome; (2) "demais 14" é número de papéis, não de erros, e o % do resto não aparece; (3) "17 papéis" sugere espalhado, mas 5 papéis têm 97% — melhor "papéis para chegar a 90%"; (4) ordem das linhas sem critério visível (5.319, 3.653, 3.927, 1.569, 544, 190, 1.588…, parece ser por tokens); (5) escopo só das 10 candidatas: falta o sinal de harness (`U_verificacao_try_nameerror`: 5.762 de 5.764 no ContestacaoCivel — o caso mais nítido de erro de um papel só, que aponta para o prompt dele) e as demais unidades; (6) a Limitação ("separar exige o denominador") está desatualizada: o denominador já está na parte 2, e um papel que roda mais erra mais em número, então a concentração deve ser comparada com o peso do papel em ActionSteps (parte 2, #37); (7) título com jargão ("mora") e parêntese de cor; nome "ontestacaoCivel" (mapa decidido no gráfico 4); eixo até 125 com escala 0–100; "100%" é 99,8%; linhas com identificador `U_…` em vez do nome da lição. | (a) Uma cor por papel (≈ 7 mais frequentes, o resto cinza) com legenda, nome e % em todos os segmentos grandes; (b) "demais" com número de papéis e % de erros; (c) "papéis para chegar a 90%" no lugar de "N papéis"; (d) ordenar por erros (dito no eixo); (e) **todas as unidades, inclusive `U_verificacao_try_nameerror`, sem marca de destino** ("se é unidade, é unidade" — Rafael, 15/10; `decisoes.md`), usa a tabela da opção A; título "cada unidade", não "cada candidata"; (f) peso do papel em ActionSteps como marca por linha, ou a comparação na parte 2 (#37); (g) título e eixo sem jargão, nome da lição na linha; (h) esta figura é a parcela por papel: **fica só aqui, tirada do gráfico 4 em 15/10** | **Registrado em 15/10; nada aplicado** |
  | 8 | Quais papéis concentram os erros das candidatas (`papeis_candidatas.png`; `figuras_painel.papeis_candidatas`; já em "Leituras") | **Números conferem** (ContestacaoCivel 5.296 + RoteadorCivel 5.029 = 10.325 = 59,7% dos 17.308; o total do ContestacaoCivel fecha com a soma das células do gráfico 4: 47 + 58 + 12 + 2.674 + 54 + 66 + 2.385). **É a mesma tabela dos gráficos 4 e 7** (erros por papel × unidade): o 7 é uma barra por unidade dividida por papel (em %), o 8 é uma barra por papel dividida por unidade (absoluto); só o 8 dá o total por papel. **Defeitos:** (1) paleta própria de 10 cores sem relação com a família (contraria a decisão de cor por família), com cores parecidas (dois verdes, dois dourados), legenda embaixo (não aparece na figura) e barras pequenas que somem; (2) só as 10 candidatas (17.308 erros): filtro por destino num gráfico de volume, contra "erro é erro"; (3) contagem absoluta — um papel grande parece pior (a Limitação diz isso e o denominador já está na parte 2); (4) eixo sem separador de milhar ("1000") e rótulos com ("5.296"); "ontestacaoCivel" (mapa decidido); "demais 9 papéis" quase invisível. | **Cortado em 15/10, pelo critério do Rafael ("cada gráfico, um insight único; se for muito parecido, cortar")**: não é igual ao 7 (o 7 é % por unidade, o 8 é absoluto por papel), mas vem da mesma tabela dos gráficos 4 e 7 e conta a mesma história; o que tem de único, o total por papel (ContestacaoCivel e RoteadorCivel = 60% das candidatas), passa para a margem do gráfico 4 (total por papel à direita, total por unidade embaixo); a taxa por papel fica na parte 2 (#37). O que o Rafael achou bonito (cores vivas) entra no gráfico 7: uma cor por papel, com legenda. Reversível a pedido | **Registrado em 15/10; nada aplicado** |
  | 9 | Erros por unidade e mês (`linha_do_tempo.png`; `figuras_painel.linha_do_tempo`; já em "Leituras") | **Mesma grade do gráfico 8 das taxas** (unidade × mês, cor relativa ao pico da linha); a célula é a **contagem** aqui e a **taxa por 1.000 ActionSteps do mês** lá. Como o sistema cresceu ≈ 13× de janeiro a julho, o mês de pico muda: argumento nomeado jul (1.810) → dez (61,8); campo inexistente mai (476) → fev (51,0); texto solto jul (59) → nov (20,2); texto longo em literal ago (49) → nov (15,7). Único da contagem: o valor absoluto (ex.: `H_timeout_ferramenta` 1.117 erros só em agosto, um papel, um incidente). **Defeitos:** a Limitação ("sem denominador mensal não dá para separar") está desatualizada (o denominador está na parte 2); célula vazia e valor pequeno se confundem; cor relativa ao pico de cada linha esconde quais unidades pesam mais; linhas com identificador `U_…`, sem o nome da lição; sem barra de cores. | **Cortado em 15/10, pelo critério "um insight único por gráfico"**: o redesenho do gráfico 8 das taxas (#36) já prevê **dois painéis lado a lado (contagem e taxa)**, com as mesmas linhas e meses; a contagem passa a ser o painel da esquerda. Reversível a pedido | **Registrado em 15/10; nada aplicado** |
  | 10 | O que vem depois do erro (`depois_do_erro.png`; `figuras_painel.depois_do_erro`; já em "Leituras") | **Insight único, nenhum gráfico da parte 2 repete; fica.** Cada barra soma 100%. **Defeitos:** (1) o verde ("sem erro no passo seguinte") inclui o caso em que o passo seguinte é a **resposta final** (`next_is_final_answer`); o texto à direita "seguinte é final: X%" não é explicado e, em todas as unidades da figura, é menor que o verde (consistente com estar dentro do verde, **a confirmar nos dados**): `U_campo_inexistente` verde 88% e final 77% (≈ 11% segue sem erro); `U_sandbox` 71% e 48% (≈ 23%); `U_texto_literal` 77% e 49% (≈ 28%); `U_texto_solto` 38% e 25% (≈ 13%); `U_tipo_retorno` 60% e 24% (≈ 36%); `U_repr_colado` 96% e 4% (≈ 92%) — sem separar, "se corrige" é superestimado; (2) o "Como ler" afirma como fato "muito laranja = o agente não aprende com a mensagem de erro, e é onde a memória tem mais valor" (hipótese não testada: o novo erro pode ser outro problema); (3) cores que colidem com as de outros gráficos (laranja = sinal de harness no gráfico 5 e família "Contrato de retorno"; verde = família "Suposição sobre estado"); (4) só as faixas ≥ 7% têm valor: "vínculo não confirmado", "suspeita" e "sem passo seguinte na janela" ficam sem número; legenda embaixo; (5) só as 10 candidatas (filtro por destino; "erro é erro" pede todas, o que exige gerar os perfis de todas as unidades na rodada); linhas com `U_…` em vez do nome da lição. | (a) Separar o verde em "segue sem erro" e "o seguinte é a resposta final" (e explicar "final" em uma frase); (b) "Como ler" com a hipótese rotulada como hipótese, e a cascata somando laranja + laranja-claro ("o seguinte também erra"); (c) paleta própria que não pareça família; (d) valor e legenda nas faixas pequenas; (e) todas as unidades — **a decidir**, junto com a rodada da opção A (perfis de todas as unidades); (f) nome da lição na linha; **(g) indicador de tamanho (pedido do Rafael, 15/10): "n erros · n execuções" em cada linha e linhas de base pequena em cinza** — `U_texto_solto`: 190 erros em 76 execuções (2,5 por execução; `U_arg_nomeado` 1,6; `U_tipo_retorno` 1,5; `U_repr_colado`, `U_sandbox`, `U_campo_inexistente` ≈ 1,0–1,1) — **hipótese não testada:** os 62% de cascata do `U_texto_solto` podem vir de poucas execuções com sequências de erros seguidos (numa sequência de 5, 4 têm "erro no passo seguinte"); contar também por **episódio** (sequência de erros seguidos); **(h) "resposta final alta" (ex.: `U_campo_inexistente` 77%) — hipóteses, nenhuma testada:** erro sem importância para a tarefa (a verificação falha e o agente responde mesmo assim); o agente desiste e entrega pior; o erro é no último passo de trabalho com a resposta já pronta; o agente aprende com a mensagem e responde certo; distinguir exige a qualidade da resposta (o "sucesso por conteúdo" depende de dados novos, pedido C) ou **amostra de ≈ 20 casos de `U_campo_inexistente` na base 1** (trace inteiro) — proposta, **a aprovar** | **Registrado em 15/10; nada aplicado** |
  | 11 | Onde estão os pendentes (`pendentes.png`; `figuras_painel.pendentes`; já em "Leituras") | **Insight próprio, que o gráfico 1 não tem** (o 1 diz por quê, este diz onde): os 749 pendentes estão concentrados — o título dá 57% no RoteadorCivel (≈ 427) e, pela figura, ≈ 450 dos 749 (≈ 60%) caem em agosto (valor lido do gráfico, aproximado). **Hipótese a conferir (não testada):** é uma célula só, RoteadorCivel × agosto — o bloco marrom ("nome não definido sem passo anterior identificado", 514 no total) é ≈ 390 no papel e ≈ 410 em agosto; confirmar na `consolidacao_pendencias_papel_mes.csv` (motivo, papel, mês). **Defeitos:** (1) o "Como ler" diz que "concentrado num papel aponta para o prompt ou o harness desse papel; espalhado, para o agente" — hipótese dita como fato: o pendente é lacuna de dado (a regra existe, faltou o dado) e a concentração pode vir de como as execuções do papel são montadas (ex.: erro no primeiro passo não tem passo anterior); (2) o título só fala do papel e o mês, que concentra tanto quanto, fica sem destaque; (3) os quatro motivos usam tons de marrom/cinza parecidos, as barras não têm valor e o papel/mês pequenos some; (4) o eixo de meses começa em 2026-01 (com tick sem barra) e os outros gráficos começam em 2025-11 — confirmar se nov e dez de 2025 não têm pendentes ou se foram omitidos; (5) falta ligar cada motivo ao que o resolve (timeout 215, histórico 15 e numeração 5: pedido B; o "sem passo anterior", 514, ainda sem pedido definido) e o peso: os pendentes são 2,5% dos erros e 0,9% dos tokens (5,1 mi); (6) "ontestacaoCivel" (mapa decidido); "12 com mais" corta papéis. | (a) Título com o papel **e** o mês (se a hipótese da célula única se confirmar); (b) "Como ler" sem a hipótese como fato; (c) cores bem distintas e valores nas barras; (d) mesmo eixo de meses dos outros gráficos; (e) legenda dos motivos com o que resolve cada um e o peso em % dos erros e dos tokens; (f) mapa do nome do papel | **Registrado em 15/10; nada aplicado** |
  | 12 | **Novo — Unidades por destino e tipo de memória** (#38; §14.6/8.5 do `consolidacao_unidades.ipynb` da base 1; ainda não existe na base 3) | Incluído na parte 1 por decisão de Rafael em 15/10: é o gráfico de roteamento (unidade → destino) com o **tipo da memória** da régua de Hu et al. 2025 (*Memory in the Age of AI Agents*, arXiv 2512.13564, §4, como no racional da base 1): factual · ambiente e experiencial · estratégia; o tipo já existe no pipeline (`bp.UNI[u][1]`). É o lugar do destino, para os gráficos por unidade (3, 4, 6, 7) ficarem sem ele. Na base 1 o gráfico foi colorido pelo tipo e, desde 24/09/2026, usa a cor da família com o tipo escrito no rótulo, ordenado por tokens, com tokens e ocorrências. | Desenhar: uma barra por unidade, agrupada pela decisão (candidata / sinal de harness / não-memória / resíduo / crítico), cor da família, tipo no rótulo, ordenada por tokens, rótulo com tokens e ocorrências; nome da lição; entra em "Leituras" com Pergunta / Como ler / Limitação. **A conferir ao desenhar:** que o tipo de cada unidade da base 3 está em `bp.UNI` e a que a tabela de triagem da rodada tem as colunas para o rótulo | **Decidido em 15/10; a desenhar na aplicação em lote** |

  **Aplicação em lote (15/10, código; falta rodar no ambiente da base):** `mineracao_observada.py` grava a tabela
  `consolidacao_unidade_papel_tokens.csv` (a opção A: erros e tokens por unidade × papel de todas as unidades, pendentes
  como "sem unidade (pendente)"; teste novo: soma por unidade = triagem, total = todos os erros) — **o código da rodada
  mudou, então a próxima `analisar` tem id novo**; `execucao/figuras_painel.py` reescrito e `painel.py` com a nova ordem:
  1 cobertura (título "a regra tem a evidência para decidir" + linha do reconhecido sem o resíduo, legenda com totais e
  tokens, cinza mais escuro, "n (%) · mi", milhar; o motivo virou "mensagem de erro inteira basta"; a linha do resumo
  mudou); 2 genealogia (folga só entre nós pequenos, rótulos opacos e afastados com traço, pt-BR, mecanismo com nome
  legível, legenda em 2 linhas, aviso do limiar da espessura, "Como ler" em Leituras); 3 tokens por unidade desenhado no
  painel (todas as unidades, cor por família com legenda, "mi · %", nome da lição, população certa no título, erros sem
  token no "Como ler"); 4 papel × unidade com todas as unidades (da tabela nova), escala log com barra, `nearest`, totais
  nas margens, "*" explicado; 5 destinos (erros em cima, base no título com a fatia do gasto total quando o relatório
  único passa as contagens, legenda com absolutos, cores distintas, tokens por erro calculados); 6 frequência × custo
  (tamanho = tokens da unidade com legenda, rótulos sem sobreposição, teto do eixo com o ponto fora marcado, título
  calculado, hipótese rotulada); 7 concentração com todas as unidades, uma cor por papel, "90% em k papéis"; 8 e 9
  **cortados** (o 9 é o painel esquerdo do gráfico 8 das taxas); 10 depois do erro com o verde separado (resposta final ×
  segue sem erro — na base 1, a resposta final cai 100% no verde: 204 de 204), cascata somada, tamanho da base por linha
  (erros · execuções · ocorrências), linhas pequenas em cinza, paleta própria; 11 pendentes (título com papel, mês e a
  célula do topo, meses de todos os gráficos, motivo com peso e o que o resolve, "demais papéis"); 12 **novo**, unidades
  por destino e tipo de memória. Nome do papel com o mapa de exibição; "ontestacaoCivel" → ContestacaoCivel no relatório e
  no `05`. **Ficou de fora, à espera do Rafael:** no 2, agrupar a cauda em "outros" e juntar unidade e destino; no 10,
  todas as unidades (exige gerar os perfis de todas na rodada) e a amostra de ≈ 20 casos do campo inexistente na base 1;
  a conferência "Protocolo do harness 4.591 × `H_bloco_code` 4.592" (olhar as arestas no ambiente da base).

  **Fechado em 16/10:** correções aplicadas (`51a9d15`; genealogia em quatro colunas e o depois do erro de todas as unidades em `b56204c`), lidas pelo Rafael na rodada `observada_96958e65cb7e615a` (16/10) e ajustadas (`9dfb729`: cobertura sem legenda, nome da lição sem o identificador, legendas enxutas e afastadas). O que sobrou e não é desenho foi para o #45.

- [x] **#36** **Auditoria dos 10 gráficos de taxas, um por um** (aberto em 15/10; Rafael audita cada gráfico e
  acrescenta complementações). Conferido em 15/10 por duas vias — os números lidos das imagens cruzados entre si e
  com os totais, e o código de cada figura (`execucao/figuras_taxas.py`, `execucao/taxas.py`). **Os números
  conferem:** somas por mês (283.925 / 30.141 / 71.881); as 10 taxas do gráfico 2 recalculadas das barras; 5 células
  do gráfico 8 = contagem do painel ÷ ActionSteps do mês; fatia × gasto do papel (gráfico 9) = tokens em erro do gráfico
  10 nos 10 papéis, com diferença máxima de 0,4 mi; os 10 papéis somam 589,5 dos 592,9 mi. **O que precisa corrigir:**

  | # | Gráfico | O que a conferência achou | Correção | Auditado |
  |---|---|---|---|---|
  | 1 | Funil | O mesmo rótulo ("com erro estruturado") conta execuções à esquerda (20.442) e passos à direita (30.141), e o título mistura as duas unidades — por isso 20.442 e 30.141 parecem inconsistentes. A barra "com ActionStep" repete "execuções" (71.881). **A limitação escrita está errada para estes dados:** diz que execuções sem ActionStep contam no total, mas toda execução (execução + agente) tem ao menos um passo (as 6 linhas com 0 passos são papéis dentro de execuções que têm outros papéis com passos). Os 28,4% contam só erro estruturado: com as suspeitas (20.986 execuções no parquet de erros) seriam 29,2% | Rótulos "execuções com pelo menos um erro" e "passos com erro"; título "28,4% das execuções têm pelo menos um erro · 10,6% dos passos são erro"; tirar a barra repetida; linhas "1,47 erro por execução com erro" (30.141 ÷ 20.442) e "3,95 passos por execução" (283.925 ÷ 71.881); reescrever a limitação; nota dos 29,2% com as suspeitas | [ ] |
  | 2 | Taxa por mês | **Os números batem** (as 10 taxas recalculadas). **Decisão de 15/10 ([`decisoes.md`](../../decisoes.md)): erro é erro — tirar a linha tracejada "sem o sinal de harness"**: o destino depende da classificação, que muda a cada investigação, e o gráfico de volume ficaria sempre por refazer (a separação por destino mora no gráfico 9 e no #38); sai também `taxa_sem_harness` e `erros_sinal_harness` de `taxas_por_mes.csv` e o uso da tabela da rodada nesta figura. Demais ajustes: (a) o **título destaca o pico** ("2026-01, 16,4%"), mas dezembro tem 16,40% e janeiro 16,43% — empate; a mensagem é a ausência de queda sustentada (16,4% → 4,1% → 15,7%); (b) rótulos de julho (6,7%) e junho (4,1%) colidem com os marcadores; (c) o eixo de volume sem separador de milhar (100000) enquanto as barras usam 111.373; (d) **amostra pequena não está sinalizada**: só vira cinza com menos de 20 execuções, mas novembro tem 446 passos (7,2% ± 2,4 pontos, binomial ingênuo) e dezembro 2.769 (± 1,4); a subida de novembro para dezembro é real, mas jan/fev/mar (16,4; 14,5; 14,7) não se distinguem com folga — e os erros vêm em cascata (até 26 por execução), então a incerteza real é maior que a binomial; (e) a **limitação não diz que a taxa mistura papéis**: a queda de dezembro a junho coincide com o volume ×3 de maio para junho e pode ser mistura (#37). (A leitura "agosto sem o `try/except` ainda 10,6% × 6,6% em julho" sai da figura; fica como texto do relatório, §7.5, ou vai para o gráfico de destinos) | Título "A taxa de erro não cai de forma sustentada: 16,4% (dez/jan) → 4,1% (jun) → 15,7% (ago)"; uma linha só, rotulada em todos os meses sem colisão; separador de milhar no eixo; faixa de incerteza (ou cinza abaixo de 1.000 passos); acrescentar à limitação "a taxa mistura papéis; ver #37" | [ ] |
  | 3 | Papel: volume × taxa | **Coerente com os outros gráficos:** o tamanho das bolhas segue o gasto do gráfico 9 (OBFCivel > ContestacaoCivel > CalculoTrabalhista > RoteadorCivel > RespostaBacen); RoteadorCivel (≈ 150 mil passos a ≈ 5%) e OBFCivel (≈ 65 mil a ≈ 3%) dão ≈ 7,5 mil e ≈ 2,1 mil erros, compatíveis com as candidatas e os pendentes deles. Ajustes: (a) o **título lista três papéis acima do dobro da média, mas dois deles não têm rótulo** (AnaliseProcessual e AgenteProcuracoes, os pontos de ≈ 50 a 70 passos a 25% e 44%); 9 outros pontos também ficam sem nome. **Causa (pergunta do Rafael, 15/10): o título e os rótulos usam regras diferentes** — o título lista todo papel com ≥ 20 execuções e taxa > 2 × 10,6% = 21,2%; os rótulos vão só nos 10 papéis com mais erros **absolutos**, e os dois papéis pequenos têm poucas dezenas de erros. São os dois pontos azuis no alto à esquerda; qual é qual, só o `taxas/taxas_por_papel.csv` diz. Regra da correção: todo papel citado no título leva rótulo; (b) o **título não diz a mensagem do gráfico** — quem erra mais por passo não é quem roda mais (ContestacaoCivel ≈ 38% em ≈ 35 mil passos; RoteadorCivel ≈ 5% em ≈ 150 mil); (c) **a taxa inclui o sinal de harness — e fica assim (decisão de 15/10: erro é erro)**; o ContestacaoCivel erra em ≈ 38% dos passos (≈ 43% dos erros dele são o `try/except`, estimativa lida da figura), e essa separação aparece no gráfico 9, não aqui; (d) a linha "média 10,6%" é a **taxa global** (ponderada pelo volume, dominada pelo RoteadorCivel e pelo OBFCivel), não a média dos papéis; (e) a taxa de cada papel é do **período inteiro** e esconde o mês (o ContestacaoCivel pesa em agosto); (f) os rótulos de JoogleAnalytics e RespostaBacen se sobrepõem; (g) **o tamanho da bolha não está definido (pergunta do Rafael, 15/10):** é a soma dos tokens de **todos** os ActionSteps do papel, com ou sem erro (`tokens_total` das contagens; `figuras_taxas.py:85`), não só dos passos com erro (ex.: OBFCivel 1.222 mi no total e 29,5 mi em erros) — o "Como ler" diz só "gasto total em tokens" e a figura não tem escala de bolha; (h) **a conferir:** os papéis pequenos com taxa alta (AnaliseProcessual, AgenteProcuracoes) aparecem também no gráfico de pendentes, com timeouts — a taxa deles pode ser sobretudo erro que a regra não classifica (hipótese) | Título com a mensagem, calculado dos dados (o papel de maior taxa e o de maior volume, com os dois números); rótulo em todo papel com pelo menos 20 execuções, ou ao menos nos citados no título; "taxa global 10,6%" no lugar de "média"; afastar os rótulos sobrepostos; "Como ler" com "tamanho = gasto total do papel em tokens, em todos os seus ActionSteps (com ou sem erro)" e uma legenda de escala (1 bi, 500 mi, 100 mi); contar a composição dos erros dos papéis pequenos de taxa alta (unidade e pendentes) | [ ] |
  | 4 | Custo com × sem erro | **REDESENHAR (decisão do Rafael, 15/10): o gráfico ficou confuso (mediana, p90 e duas escalas na mesma figura; nem o autor da pesquisa o entendeu) e não será enviado ao tutor como está.** Os números **estão certos** (43.774 ÷ 10.074 = 4,3×; n = 20.442 + 51.439 = 71.881); o que **não está estabelecido** é a leitura "o erro custa 4,3×". Achados da conferência: (a) título causal ("custa"); (b) **provável mistura de papéis, como no gráfico 7 (hipótese)**: a mediana é 4 contra 3 passos (1,3×), os tokens por passo diferem muito entre papéis (ContestacaoCivel ≈ 25 mil, RoteadorCivel ≈ 3 mil); (c) barras ilegíveis (eixo até 500 mil por causa do p90); (d) "sem erro" inclui as execuções só com suspeita; (e) mediana e p90 sem explicação, eixo de passos com decimais (2,5) e escalas independentes não avisadas. **O que o gráfico deve responder (Rafael): "nossos erros custam X× mais tokens e X× mais passos".** **Desenho proposto:** dois painéis simples, cada um com duas barras normalizadas — "execução sem erro = 1×" e "execução com erro = k×" —, um para **tokens por execução** e outro para **ActionSteps por execução**, com **uma estatística só na figura: a mediana** (decisão do Rafael, 15/10: robusta à cauda longa — 1% das execuções leva 21% do gasto; o que ele achou confuso foi o desenho, não a mediana; o "Como ler" a define em palavras: "a execução do meio — metade custa menos, metade custa mais"); a média e o p90 vão para o CSV e são citados no texto se contarem história diferente; título "a execução típica com erro usa k× os tokens e j× os passos da típica sem erro". Antes de fixar o número: calcular **dentro de cada papel** (as contagens têm papel e execução) para saber quanto do k é mistura (#37). **Duas leituras que já saem dos totais, sem mediana:** (1) os erros são **10,6% dos passos e 15,9% dos tokens**; (2) um **passo com erro custa ≈ 19,7 mil tokens e um passo sem erro ≈ 12,4 mil — 1,6×** (global, ainda com mistura de papéis). **Complemento (não migrado do §8.3 da esteira, a confirmar com uma contagem):** "quantas trajetórias terminam num passo com erro" — o `recovery_signal = NO_NEXT_ACTION` da v2 marca o erro que é o último passo do papel | Reescrever `figuras_taxas.custo_execucao` no desenho acima; calcular a mediana (e a média, para o CSV) por papel com e sem erro; "Como ler" em palavras; eixo de passos só com inteiros | [ ] |
  | 5 | Concentração (Lorenz) | **Os números batem** (10% mais caras = 64% do gasto; 1% = 21%). **Reavaliado em 15/10 — a primeira nota ("sem defeito") estava incompleta.** (a) Erro de texto no título: "as 10% execuções mais caras" → "as 10% mais caras das execuções"; (b) **o nome**: a curva soma da mais cara para a mais barata e fica **acima** da diagonal — é uma curva de concentração (Lorenz invertida), não a de Lorenz (que soma da mais barata e fica abaixo); a esteira da base 1 também a chama de Lorenz, então nota no "Como ler" em vez de renomear; (c) o rótulo "1% mais caras" cruza a diagonal tracejada; (d) o rótulo do eixo x não aparece na figura (pode estar cortado; conferir); (e) a limitação não diz que "execução" = execução + agente somando os papéis e que o planejamento não entra; (f) a curva começa em 1/n, não em 0 (efeito visual). **Complemento — o que liga o gráfico à pergunta da pesquisa (contagem direta, sem hipótese):** hoje diz que o custo é concentrado, mas não se as execuções caras são as **com erro** — entre as 10% e as 1% mais caras, que % tem pelo menos um erro estruturado? (as contagens têm execução e erros) | Corrigir o título; nota do nome no "Como ler"; afastar o rótulo da diagonal; começar em (0, 0); limitação completa; escrever nos dois pontos "dessas, X% têm erro"; (opcional) coeficiente de Gini no título | [ ] |
  | 6 | Custo mensal por execução | **Os números batem** (n por mês: 71, 449, 997, 943, 883, 1.173, 2.543, 10.736, 24.824, 29.262 = 71.881). **Correção de uma afirmação minha (15/10):** eu havia escrito que "a queda não é aprendizado: a taxa de erro não caiu junto" — **errado**. Custo e taxa de erro **andaram juntos**: de dez/jan a junho a taxa foi de 16,4% a 4,1% e a mediana por execução de ≈ 48 mil a 10 mil (média de 161–195 mil a 34 mil); de junho a agosto a taxa subiu a 15,7% e o custo subiu (mediana +52%, média +64%). Correlação nos 10 meses: 0,67 (mediana) e 0,45 (média) — n = 10, sugestivo, não prova. Duas leituras, **ambas hipóteses**: o erro encarece a execução, ou uma causa comum (mistura de papéis, mudança de prompt) mexe nos dois. O custo por **passo** caiu de ≈ 29 mil (jan) a ≈ 8,5 mil (jun) enquanto os passos por execução foram de 6,6 a 4,0: a queda é sobretudo de custo por passo. **Para a tese:** o teste do §3.6 da esteira ("se o custo caísse sozinho, bastaria esperar") não é respondido por este gráfico — o custo **caiu** (≈ 80% de janeiro a junho) e **subiu**; ele mostra o que o sistema faz sem memória (oscila com o erro e a mistura), não que o custo não cai. **Leitura do Rafael (15/10), confirmada com os totais:** o que caiu foi a razão tokens por execução, **não o gasto** — de maio para junho as execuções foram de 2.543 a 10.736 (×4,2), a mediana de 29.593 a 9.964 e os **tokens totais subiram 82%** (203 mi → 370 mi; 890 mi em julho; 1,66 bi em agosto); os **erros absolutos também não caíram** (1.086 em jan, 1.797 em jun, 17.485 em ago) — a taxa caiu porque o volume cresceu mais que os erros. **Diluição ou mistura de papéis está mais bem sustentada que aprendizado** (aprendizado apareceria como menos erros num mesmo papel com volume parecido); **continua hipótese** até o #37. "Na casa de 10 mil" vale para junho e julho (9.964 e 11.292); agosto sobe a 15.114 (+34% sobre julho), com a taxa de erro de 4,1% (jun) a 15,7%. Ajustes: (a) título "de 18.324 (2025-11) a 15.114 (2026-08)" sugere estabilidade, e novembro tem 71 execuções; (b) **estatística: a mediana fica (decisão do Rafael, 15/10)**; a média por mês (195 mil em jan, 34 mil em jun, 57 mil em ago) vai para o CSV; (c) eixo sem separador de milhar (60000); (d) não separa mistura de papéis (#37) | Título "pico de 50.672 em abril, 9.964 em junho e 15.114 em agosto"; mediana, como no gráfico 4; separador de milhar; segunda linha com a taxa de erro do mês no mesmo eixo de meses, para ver o par; mistura de papéis no #37 | [ ] |
  | 7 | Entrada × saída | **Os totais batem** (saída 4,6% em todos os passos, 9,0% nos passos com erro; entrada + saída = 3.729 mi). **Leitura errada minha, já corrigida no relatório §7.3:** o 9,0% × 4,6% é sobretudo **composição** — 59% dos tokens de erro são do ContestacaoCivel (saída ≈ 11–12%) e o total é dominado pelo OBFCivel (≈ 1%); ponderando papel a papel (valores lidos da figura, aproximados) a diferença dentro dos papéis é ≈ 1,5 ponto de 4,4, e a mistura ≈ 2,9. Reavaliado em 15/10: (a) **o título usa os valores globais (4,6% e 9,0%), que não são as médias dos 10 papéis desenhados**, e convida a ler "o erro gera o dobro"; (b) **a figura responde a pergunta errada**: o subtítulo pergunta se o custo do erro vem da entrada ou da saída, mas o gráfico mostra a fatia de saída; a resposta direta está nos mesmos dados — **em todos os 10 papéis ≥ 85% dos tokens do passo com erro são de entrada** (a maior saída é a do RespostaBacen, ≈ 14,2%); (c) **"entrada" não prova "contexto acumulado"** (a entrada inclui o prompt do sistema, fixo, e o histórico, que cresce): hipótese até medir, com `step_number` e `input_tokens` dos passos com erro da v2, se a entrada cresce com a posição do passo (#13); (d) dentro de cada papel a diferença é pequena na maioria: em 8 dos 10 a laranja é maior, mas só o OBFCivel (≈ 1,3% → 4,6%) e o RoteadorCivel (≈ 5,1% → 8,6%) têm salto relevante, e o CadastroTrabalhista tem o contrário (≈ 2,6% → 1,6%); (e) os 10 papéis são os de mais tokens **no total**, mas a pergunta é sobre erros — usar os 10 com mais tokens **em erros**; (f) faltam rótulos de valor nas barras e o número de passos com erro de cada papel (poucos erros → laranja instável); (g) **leitura do Rafael (15/10) e o que ela mostra:** OBFCivel (saída ≈ 1,3% → 4,7%, ≈ 3,5×) e RoteadorCivel (≈ 5,1% → 8,6%, ≈ 1,7×) têm relativamente mais geração no passo com erro; ContestacaoCivel e RespostaBacen têm as barras quase iguais (o passo com erro tem a composição do típico). **O que não se sustenta:** (i) "a diferença é os tokens consumidos nos erros" — os tokens do erro são a barra inteira; a diferença é só a fatia de saída (no OBFCivel, 95% do passo com erro ainda é entrada, e os erros são 2,4% do orçamento do papel); (ii) "o custo é de contexto" nos papéis de barras iguais — a entrada domina em todos os papéis (≥ 85%), não só nesses; (iii) "erro de saída" no RoteadorCivel é **hipótese** (algumas unidades são geradoras: resposta sem bloco de código, texto solto, texto longo em literal) — medir a fatia de saída por unidade (#13); (g2) **o leitor não sabe o que são a barra azul e a laranja (pergunta do Rafael, 15/10)**: "entrada" (o que o modelo lê: prompt, histórico, retorno das ferramentas) e "saída" (o que escreve: raciocínio e código) não estão definidas; o comprimento da barra é só a **fração de saída** (não o número de tokens nem de erros); azul = todos os ActionSteps do papel, laranja = só os com erro estruturado, e isso só aparece na legenda, fora da área visível — a figura nova deve trazer as definições no "Como ler" e a legenda dentro; (g3) **a figura induz uma leitura invertida (Rafael, 15/10):** uma fatia de saída alta (≈ 11% no ContestacaoCivel, "≈ 89% de leitura") foi lida como "papel com mais contexto"; é o contrário — fatia de saída alta é papel que **escreve** relativamente mais (o OBFCivel, com ≈ 98,7% de leitura, é o mais "leitor"); o contexto em termos absolutos só aparece em tokens por passo (ContestacaoCivel ≈ 25 mil, OBFCivel ≈ 19 mil, aproximado); e a diferença laranja − azul não é "o erro" nem o custo dele, é quanto a composição do passo que falhou se afasta da do típico; uma diferença grande **aponta onde olhar** (hipóteses: erros geradores — resposta sem bloco de código, texto solto, texto longo em literal; erro cedo no trajeto com pouco contexto; resposta longa rejeitada), não a causa; (h) **a fatia de saída depende de quanto contexto o passo tem** (saída ÷ entrada + saída): os erros do `try/except` são todos do primeiro passo, com pouco contexto, o que eleva a fatia sem o agente gerar mais — **medir tokens absolutos por passo, entrada e saída separadas**; globalmente (aproximado, mistura papéis): passo com erro ≈ 17,9 mil de entrada e ≈ 1,8 mil de saída, passo sem erro ≈ 11,9 mil e ≈ 0,46 mil (≈ 1,5× e ≈ 3,9×) | Título "em todos os papéis, ≥ 85% dos tokens do passo com erro são de entrada" (calculado dos dados); a conta de composição no "Como ler" (dentro dos papéis ≈ 1,5 ponto; mistura ≈ 2,9); papéis ordenados por tokens em erros; rótulo de valor em cada barra e "n passos com erro" por papel; medir a entrada dos passos com erro por posição do passo (#13) antes de afirmar "contexto acumulado"; **trocar a figura por dois painéis em tokens absolutos por passo — entrada e saída —, passo típico × passo com erro, por papel**. **Pergunta que a figura nova responde (Rafael, 15/10):** quanto um passo com erro gasta a mais que o passo típico do mesmo papel, e onde (entrada ou saída)? **Duas medidas, as duas na figura:** (1) o **gasto do passo com erro** (tudo o que ele gastou — o "desperdício", pois o passo é descartado; global 592,9 mi = 15,9% dos tokens); (2) o **excesso sobre o típico** (o que gastou a mais do que um passo típico gastaria; global aproximado: ≈ 19,7 mil − 12,4 mil ≈ 7,3 mil por passo, ≈ 220 mi no total; mistura papéis, por isso a comparação é dentro de cada papel). Não inclui o custo dos passos de recuperação que vêm depois (cascata, #15) (as contagens dão os tokens do papel e os passos; a fonte dá os do passo com erro) | [ ] |
  | 8 | Taxa por unidade e mês | **Os números batem** (cinco células = contagem do painel ÷ ActionSteps do mês). **Leitura errada minha:** "o campo inexistente cai de verdade" não se sustenta: o denominador é o mês inteiro (todos os papéis), e o sistema cresceu ≈ 13× de janeiro a julho; só a **contagem** caiu (234–476 → 25 e 54); se foi correção ou o RespostaBacen rodou menos, só a taxa do próprio papel decide (#37). **Diferença para o gráfico "Erros por unidade e mês" da parte 1 (pergunta do Rafael, 15/10):** a mesma grade (unidade × mês, cor relativa ao pico da linha), mas a célula é a **contagem** na parte 1 e a **taxa por 1.000 ActionSteps do mês** aqui; o que muda é o **mês de pico**: argumento nomeado, jul (1.810) → dez (61,8); campo inexistente, mai (476) → fev (51,0); texto solto, jul (59) → **nov (20,2)**; texto longo em literal, ago (49) → **nov (15,7)**. Ajustes: (a) o **pico de novembro é amplificado por amostra pequena** — o texto solto "pica" com 20,2 por 1.000, mas são **9 erros em 446 passos**, e a cor é relativa ao pico da linha, então um mês de poucos passos domina; sinalizar (ou tirar do cálculo da cor) os meses com poucos passos (nov: 446; dez: 2.769); (b) **célula vazia (nenhum erro) e "0,0" (teve erro, arredonda a zero) parecem iguais** — mostrar "<0,1"; (c) **a limitação da parte 1 ficou desatualizada** ("sem denominador mensal não dá para separar"): agora há denominador, na parte 2 — apontar para este gráfico; (d) as duas figuras ficam longe no relatório (uma em cada parte): **uma figura só com dois painéis lado a lado (contagem e taxa)**, mesmas linhas e meses; (e) o aviso do denominador (o mês inteiro, todos os papéis) e a base (por 1.000 ou %, ver transversais); (f0) **a figura mistura três réguas sem avisar (Rafael, 15/10: "meio confuso... deixar claro essas réguas")**: o que a célula mede (erros por 1.000 passos, só no texto), a cor (relativa ao pico de **cada linha**: duas células de mesma cor podem valer 0,3 e 72) e o denominador (todos os passos do mês, de todos os papéis; não aparece); correção: (1) título com a unidade ("erros a cada 100 passos do sistema no mês (%)"); (2) **uma régua de cor só para o gráfico**, com barra de cores com valores — as células têm a mesma base e se comparam; a cor por linha foi herdada do gráfico de contagem e esconde quais unidades pesam mais; (3) uma **coluna à direita com o pico de cada linha** ("72,0 (jan)"), que substitui o que a cor relativa dava; (4) uma **linha no topo com o denominador de cada mês** (446, 2.769, 6.611…), meses com poucos passos em cinza; (5) uma **linha no pé com o total do mês** e uma "sem unidade (pendentes)" — a coluna soma a taxa total do mês e fecha com o gráfico 2 (agosto 15,7%); (6) **exemplo resolvido** no "Como ler" ("janeiro, retorno-string: 476 ÷ 6.611 = 7,2%"); (f) **a célula em porcentagem (Rafael inclina a %, 15/10)**: a taxa em % dos passos é a mesma informação do "por 1.000" dividida por 10 (50,9 por 1.000 = 5,09%); quase metade das células fica abaixo de 0,1% e mostraria "0,0%", então escrever "<0,1%" (a cor, relativa ao pico da linha, preserva o padrão) | Dois painéis lado a lado (contagem | taxa); meses com poucos passos sinalizados e fora da escala de cor; "<0,1"; aviso do denominador no título; limitação da parte 1 apontando para a figura; usar o denominador do papel dominante da unidade, quando houver (#37) | [ ] |
  | 9 | Orçamento de cada papel | **Defeito de código (confirmado em 15/10).** A figura separa os tokens de cada papel por destino lendo a `triagem_por_papel.csv`, que **só inclui unidades de memória** (factuais e de estratégia): o filtro está em `mineracao_observada.py:135` (`if por_papel and kind not in (FACT, ESTR): continue`). As unidades `H_*` (resposta sem bloco de código, timeout, falha do LLM), as `X_*` (resíduo), a `C_limite_passos` e os pendentes não entram; os tokens delas caem na conta do "resto", pintada de roxo e rotulada "resíduo, crítico ou pendente", e **a faixa de harness / infra nunca é desenhada** (nenhuma barra tem cinza). O total de cada barra está certo; a divisão por destino, mal rotulada — e é este o gráfico que, pela decisão de 15/10, **carrega sozinho a separação por destino**. **Hipótese a conferir:** o roxo do ContestacaoCivel mede ≈ 3 pontos de orçamento ≈ 27 a 29 mi de tokens, quase o `H_timeout_ferramenta` (28,9 mi, 1 papel) — se o timeout for desse papel, o roxo dele é infra rotulada como resíduo (contagem por unidade e papel). A legenda fica fora da área visível. **A correção que eu havia registrado aqui não funciona:** a `consolidacao_unidade_papel_mes.csv` tem todas as unidades observáveis mas **não tem tokens** (só erros e ocorrências, `mineracao_observada.py:222`); só a `consolidacao_pendencias_papel_mes.csv` tem. **Leitura do Rafael (15/10) e o que ela sustenta:** só as faixas **azul (candidatas) e laranja (sinal de harness)** são confiáveis hoje; a roxa mistura resíduo com infra. Certo: na maioria dos papéis a maior fatia dos tokens em erro é de candidatas (ContestacaoCivel ≈ 23 de 39 pontos ≈ 210 mi, lido da figura; RespostaBacen ≈ 19 de 22; CalculoTrabalhista ≈ 12 de 16), e o sinal de harness pesa no ContestacaoCivel (112 mi = 12,5% do orçamento do papel, ≈ um terço dos 352 mi de erro dele) com **destino diferente** (conserto no prompt, não memória). **A hipótese da economia deve ser escrita como teto, não como previsão:** se uma memória evitasse todos os erros das candidatas, o limite seriam os 387 mi delas = **10,4% dos 3,73 bi** do sistema (o sinal de harness corrigido no prompt: 112 mi = 3,0%); ressalvas — (i) o teto **não desconta o custo da memória** (injetar memória aumenta os tokens de entrada de todos os passos); (ii) **candidata = recorrente o suficiente para minerar, não memória aprovada** — algumas têm destino harness em outras bases (ex.: o campo inexistente); (iii) a figura mede o passo que falhou, **não a recuperação** (#15). **Resíduo:** 565 erros, 21,9 mi (3,7% dos tokens em erro) — só terá faixa própria depois da correção. **Saídas:** (A) uma tabela nova na rodada, com tokens por unidade × papel (e os pendentes como "sem unidade") — os números da análise não mudam, mas o código da rodada muda: id novo e novo `analisar`; **aprovada pelo Rafael em 15/10** (método de trabalho: uma mudança por vez, com aprovação); **o código só muda quando a auditoria dos gráficos fechar**; (B) recalcular dentro do `taxas.py` — duplica a lógica de classificação, não recomendada | **A (aprovada em 15/10):** tabela `consolidacao_unidade_papel_tokens.csv` (unidade, papel, erros, tokens, tokens ausentes) na rodada, **de todas as unidades — sem o filtro de unidades de memória** — e com os pendentes como "sem unidade"; ela também alimenta o gráfico 4 da parte 1 (#40) e o registro da linha de base (#39); **conferência antes de usar:** a rodada nova deve ter os mesmos CSVs de erros, cobertura e triagem que a `609c…` (só a tabela nova a mais) — por teste e comparando os hashes; a soma da tabela por unidade = a triagem, e por papel = os tokens de erro do papel na fonte; a figura lê dela e desenha as quatro faixas (candidata, sinal de harness, harness/infra, resíduo/crítico/pendente, cada uma com cor própria e distinta da infra); legenda dentro da área; **linhas de referência em 15,9% (sistema todo) e 8,5% (sem o ContestacaoCivel), como no gráfico 10**; teste com a soma das faixas = tokens do papel na fonte; **o teto de economia por memória (pedido do Rafael, 15/10 — [racionais §7](01-racionais.md#7--o-teto-de-economia-e-o-teste-de-compensação-da-memória)):** na faixa das candidatas de cada papel, o rótulo "teto de economia por memória: X mi (Y% do orçamento do papel)", e um quadro com os totais do sistema — candidatas **387,0 mi = 10,4%** do gasto total (3.729,3 mi), sinal de harness 112,0 mi = 3,0% (outra cor: conserto no prompt), infra 64,2 mi = 1,7%, resíduo 21,9 mi = 0,6% — e o **orçamento de injeção** (≈ 1.363 tokens por passo do sistema para todas as candidatas; por papel, o teto ÷ os passos do papel); sempre rotulado **"hipótese: teto, sem o custo de injetar a memória"** | [ ] |
  | 10 | Prioridade por critério | **Os números batem** (os dois rankings coincidem com o gráfico 9: 39,3% e 351,8 mi do ContestacaoCivel; fatia × gasto = tokens em erro). **Reavaliado em 15/10 — a primeira nota ("sem defeito") foi precipitada.** (a) **O tamanho some:** os rankings usam o mesmo espaço entre posições (à direita, o 1º tem 351,8 mi e o 10º 1,3 mi: 270×); (b) **o ranking da esquerda é truncado**: os 10 papéis entram pelos tokens **absolutos** e depois são ordenados por % do orçamento, então papéis pequenos de percentual possivelmente alto (AnaliseProcessual e AgenteProcuracoes têm taxas de 25% e 44%) ficam de fora — a esquerda é "o ranking por % entre os 10 maiores em tokens"; (c) **o laranja só marca uma linha** (o 1º de cada ranking é sempre o ContestacaoCivel); o que interessa são as mudanças de posição: OBFCivel 10º → 4º, RoteadorCivel 9º → 5º, CalculoCivel 3º → 7º, CalculoTrabalhista 5º → 2º, CadastroCivel 7º → 10º; (d) **a cauda é ruído**: 6 papéis concentram 96,6% dos tokens em erro (572,6 de 592,9 mi) e os 4 últimos têm de 2,4 a 1,3 mi; (e) o rótulo "39,3%" não diz de quê (do orçamento de 896 mi do papel; o gráfico 9 traz isso); (e2) **falta uma linha de referência (Rafael, 15/10, ao ler o CalculoTrabalhista):** o sistema gasta **15,9%** dos tokens em passos com erro (592,9 de 3.729,3 mi); o CalculoTrabalhista (15,8%) está **na média** e é o 2º em valor porque o papel é grande (716,6 mi), não por ser ineficiente; o ContestacaoCivel (39,3%) está 2,5× acima; o OBFCivel (2,4%), muito abaixo — a linha "média do sistema 15,9%" separa "papel grande com proporção comum" de "papel com proporção alta"; (e3) **o 15,9% não é a mediana** (Rafael perguntou, 15/10): é a proporção do sistema inteiro (592,9 ÷ 3.729,3 mi); a mediana dos 10 papéis seria ≈ 14%; e é uma **referência, não uma meta** ("dentro do orçamento esperado" não existe); "mais eficiente que o RespostaBacen" só vale no sentido estreito de perder uma fatia menor do próprio gasto (15,8% × 22,4%). **O CalculoTrabalhista gasta muito por custo por passo, não por mais passos nem por gerar muito:** ≈ 13 mil passos (posição no gráfico 3, eixo log — aproximado) e saída ≈ 0,5% (gráfico 7), logo ≈ 716,6 mi ÷ 13 mil ≈ **56 mil tokens por passo** (sistema: 13,1 mil; ContestacaoCivel ≈ 26 mil, OBFCivel ≈ 19 mil, RespostaBacen ≈ 11 mil, RoteadorCivel ≈ 3 mil). **Hipótese:** contexto grande por passo (documentos ou retornos grandes); confirmar em `taxas/taxas_por_papel.csv` (`actionsteps`, `tokens_total`) e na entrada por passo do gráfico 7 novo; (f) **"prioridade" tem dois sentidos**: este gráfico usa todos os tokens em erro (inclui o sinal de harness e a infra); para **prioridade de memória** o critério é o **teto de economia** (só as candidatas), que só existe depois da correção do gráfico 9 | **Trocar por um gráfico de pontos:** % do orçamento no eixo x, tokens em erro (escala log) no y, um ponto por papel com rótulo — mostra tamanho e percentual juntos, sem truncar; papéis que cobrem ≈ 95% dos tokens em erro, o resto agrupado; destacar quem mais muda de posição; rótulo "39,3% de 896 mi"; **duas linhas de referência** — "sistema todo 15,9%" e "sistema sem o ContestacaoCivel 8,5%" (a primeira é puxada pelo papel maior, que tem 59% dos tokens em erro: o CadastroCivel, 10,7%, está **abaixo** de 15,9% e **acima** de 8,5%; o CalculoTrabalhista, 15,8%, está na média do sistema e quase no dobro dos demais) — e em cada papel o **fator sobre a referência** ("2,5× a média" no ContestacaoCivel; "1,3× os demais" no CadastroCivel); no "Como ler": referência, não meta; título dizendo qual prioridade ("para reduzir erros") e, depois do gráfico 9 corrigido, um segundo critério com o teto de economia ("para memória") | [ ] |

  **Gráfico 4, segunda versão (21/10, código; falta rodar no ambiente da base):** as barras passam a mostrar os valores reais — mediana
  de tokens (43.774 × 10.074) e de passos inteiros (4 × 3) — com a razão (4,3× e 1,3×) escrita ao lado, a média e o n de
  cada grupo; o eixo normalizado ("× a execução típica sem erro") e as duas escalas independentes saíram. A estatística
  continua a mediana (decisão de 15/10) → `decisoes.md` 21/10.

  **Aplicação em lote (15/10, código; falta rodar no ambiente da base):** `execucao/taxas.py` e `execucao/figuras_taxas.py`
  reescritos com as correções da tabela acima — 1 funil (rótulos, linhas de ligação, limitação certa, nota das suspeitas);
  2 sem a linha "sem o sinal de harness" (e sem `taxa_sem_harness`/`erros_sinal_harness` no CSV), título com a mensagem,
  rótulos sem colisão, milhar; 3 título com a mensagem, rótulo em todo papel com ≥ 20 execuções (sem sobreposição),
  "taxa global", legenda de tamanho; 4 redesenhado (mediana normalizada, sem erro = 1×; a razão dentro de cada papel no
  "Como ler" e `taxas_custo_por_papel.csv` com mediana, média e p90); 5 título, começa em (0,0), rótulos fora da diagonal,
  "dessas, X% têm erro", nota do nome, limitação; 6 título pico/mínimo/último, linha da taxa do mês no eixo da direita,
  média no CSV; 7 trocado por dois painéis em tokens absolutos por passo (entrada | saída; passo sem erro × com erro, por
  papel ordenado por tokens em erro), gasto do passo com erro e excesso sobre o típico, composição dentro × mistura
  calculada; 8 dois painéis (contagem | taxa por 1.000), uma régua de cor log por painel com barra, denominador embaixo
  de cada mês, linha "sem unidade (pendentes)" e "total do mês", pico de cada linha, "<0,1", exemplo resolvido; 9 lê a
  tabela nova e desenha as quatro faixas, linhas de referência (sistema todo; sem o papel que mais gasta em erro), teto
  por papel, quadro do sistema e orçamento de injeção, conferência da soma das faixas na limitação; 10 gráfico de pontos
  (% × tokens em erro, log), papéis até 95% dos tokens em erro, fator sobre a referência, quem mais muda de posição,
  exemplo da troca de ordem. "Orçamento" virou "gasto total do papel"; acima de 1.000 mi, "bi"; mapa de exibição do nome
  do papel. Conferido numa rodada de teste (a base 1 pela porta da query, com contagens montadas do trace dela), figura a
  figura; 183 testes. **Ficou de fora, à espera do Rafael:** a faixa de incerteza do gráfico 2 (hoje cinza abaixo de 20
  execuções); a régua do gráfico 8 (% ou por 1.000; e o limiar de "mês com poucos passos", provisório em 1.000); o Gini do
  gráfico 5; o segundo critério ("para memória", o teto) no gráfico 10; a contagem da composição dos papéis pequenos de taxa
  alta (gráfico 3) e o "quantas trajetórias terminam num passo com erro" (gráfico 4), que são contagens, não figura.

  **Princípio (decisão de 15/10, [`decisoes.md`](../../decisoes.md)): nos gráficos de volume, taxa e custo, erro é erro** — sem linha, marcador ou cor por destino; o destino mora no gráfico 9 e no #38. **Também a corrigir (transversais):** (a0) **"orçamento" e "tokens de erro" se confundem nos gráficos 9 e 10 (pergunta do Rafael, 15/10: "o próprio orçamento de erros seriam os tokens?")** — não: orçamento = **todos** os tokens do papel (em todos os ActionSteps, com ou sem erro; ContestacaoCivel 896,1 mi); tokens em erro = só os dos passos que terminaram em erro (351,8 mi); "% do próprio orçamento em erros" = tokens em erro ÷ orçamento (39,3%); "absoluto" = o número de tokens, não a porcentagem. Corrigir os rótulos: **"gasto total do papel"** no lugar de "orçamento", e "porcentagem do gasto total do papel que foi para passos com erro"; no "Como ler", o exemplo RespostaBacen (22,4% de 154,4 mi = 34,6 mi) × CalculoTrabalhista (15,8% de 716,6 mi = 113,0 mi), que mostra por que a ordem muda entre as duas colunas; (a) números acima de 1.000 mi em bilhões ("3,73 bi", não "3.729,3 mi"), no
  resumo e nos rótulos; (a2) **a base da taxa não está definida nos gráficos** e muda entre eles (pergunta do Rafael,
  15/10): os gráficos 2 e 3 usam % ("a cada 100 passos", implícito no rótulo "% dos ActionSteps") e o 8 usa "por 1.000
  ActionSteps" (escolhido porque as taxas por unidade são pequenas). **Confirmado como confusão real (Rafael, 15/10): perguntou se o "71,9" da célula é porcentagem ou número absoluto** — é número de erros a cada 1.000 passos (71,9 por 1.000 = 7,19%); a coluna de um mês soma a taxa total do mês em milésimos (agosto: células ≈ 153 por 1.000 + pendentes 4,1 = 157 = os 15,7% do gráfico 2), e isso deve estar no "Como ler". Regra: a base escrita no eixo e no "Como ler" de
  todo gráfico de taxa ("erros a cada 100 passos (%)"; "erros a cada 1.000 passos do mês") e, se possível, uma base só no
  relatório (% com uma casa a mais no 8) — ou, mantendo 1.000 no 8, a frase "≈ 10 vezes o valor em %"; (b) o funil dá 20.442 execuções com erro estruturado e o parquet de erros, 20.986: a diferença
  (544) deve ser de execuções só com suspeita — **hipótese**, fechar com uma contagem no `conferir_contagens.py`
  (execuções com suspeita e sem erro estruturado); (c) o nome do papel aparece como `ontestacaoCivel` nos dados
  (já anotado no relatório §7.8; é o ContestacaoCivel). **Complementações pedidas pelo auditor:** (acrescentar aqui,
  uma linha por pedido, com a data).
  **Fechado em 16/10:** correções aplicadas (`51a9d15`), as seis escolhas de 16/10 (`b56204c`, #41), lidas pelo Rafael na rodada `observada_96958e65cb7e615a` (16/10) e ajustadas (`762527f`: funil, legenda de tamanho, custo só com o fator, concentração em contagem de execuções, correlação do custo mensal, entrada × saída com o achado no título, prioridade em barras). O que sobrou e não é desenho foi para o #45.

- [x] **#41 · Decisões D1–D6 antes da rodada nova** (16/10): fechadas com o Rafael e aplicadas → `b56204c`,
  [`decisoes.md`](../../decisoes.md) (16/10) e o [Plano de evolução, Etapa 1](#etapa-1--as-decisões-antes-de-rodar-o-relatório-novo-41).

- [x] **#35 · O que são os valores longos que começam com `{` e dão erro de string** (14/10): **o retorno da petição
  inicial chegando como texto JSON**, que o agente indexa como dict. Evidência, nas duas bases que têm o caso:
  - **Base 3** (`validacao/historico/contar_mensagens_longas.py`, nas 849 "Could not index" longas do retorno-string): a aspa
    depois do `{` é `{"` em 845 (4 outros) — no sandbox, `{"` é o que um texto JSON dá; dict e repr Python dão `{'`
    (`testar_sandbox_indexar.py`); a variável indexada vem de `get_peticao_inicial_from_pasta` (727) e
    `ingestao_peticao_inicial` (106) (6 atribuídas em outro passo, 3 de `json.loads`, 2 de `draft_resposta`, 1 de
    `coerce_to_obj`); no passo seguinte o agente desserializa (`json.loads`/`literal_eval`) em 789 (93%), e 382 (45%)
    ficam sem erro.
  - **Base 2, trace completo** (`validacao/historico/indexar_string_trace.py --trace <base 2>`): 78 "Could not index"; 38 com
    erro de string; **11 com valor `{` — todos `{"`, todos do ContestacaoCivel, 10 de `get_peticao_inicial_from_pasta`
    e 1 de `ingestao_peticao_inicial`, 10 desserializam no passo seguinte**; 0 retorno-dict.
  - **Base 1** não tem o caso (0 valores `{` com erro de string; não tem o ContestacaoCivel).
  **Para a mineração do retorno-string (#7):** o grosso da unidade na base 3 é uma ferramenta e um papel; o agente
  quase sempre conserta desserializando, e mais da metade erra de novo — a lição tem um alvo concreto. Os
  identificadores ficam no ambiente de cada base (`--evidencia` no script da base 2; a base 3 conta direto do parquet).

- [x] **#34 · Por que o retorno-dict não voltou na v2** (14/10): **não estava escondido pelo corte.** Evidência:
  (1) a regra do dict casa `KeyError: <número>` no fim da mensagem; nas 1.009 mensagens que a v1 cortava (> 20.000
  caracteres, contadas na v2 por `validacao/historico/contar_mensagens_longas.py`), esse fim aparece **0** vezes, nenhuma o tem
  fora do fim e nenhuma traz os dois padrões juntos; na base inteira, 2 vezes. (2) Pela regra real, 1.002 das 1.009
  vão para o retorno-string (849 por `string indices must be integers`, 151 por objeto sem o atributo, 2 por formato
  inválido), 3 para campo inexistente, 3 sem regra, 1 código mal escrito; 847 são do ContestacaoCivel. (3) No sandbox
  (`validacao/historico/testar_sandbox_indexar.py`, smolagents 1.26.0), um dict indexado nunca dá o erro de string — só texto
  dá; um dict indexado com `0` dá `KeyError: 0`. (4) Na base 1 (trace completo, `validacao/historico/indexar_string_trace.py`):
  88 retorno-dict (81 longos, valor `{'`, a `get_available_documents` onde a origem foi lida) e 37 erros de string —
  valor `[` (9) ou texto (28), **nenhum começando com `{`**; 13 dos 37 desserializam no passo seguinte. **O que não está
  provado:** que os 848 valores longos da base 3 que começam com `{` sejam JSON → #35. (A primeira versão do relatório
  e deste item afirmou "JSON chegando como texto" sem essa evidência; corrigido.)
- [x] **#14 · Contrato da fonte (e0): o corte de texto** (14/10) — perdeu o objeto com a v2: o
  `inspecionar_parquet.py` mostra que nenhuma coluna de texto da v2 tem valores no corte da v1 além de 1 ou 2
  coincidências, e a maior mensagem tem 833.507 caracteres; as 1.009 mensagens que a v1 cortava estão inteiras
  (`conferir_contagens.py`, #26). Quantos "Could not index" perderam o `KeyError` na v1 vira a pergunta do #34.

- [x] **#33 · Relatório na rodada da v2** (14/10): painel da `observada_609c947b15295c84` gerado e lido; [`02`](02-relatorio-achados.md)
  §1–7.7 refeito de uma vez (§7.8–7.10, de 13/10, ficam como estão), conferido contra a triagem e a cobertura: as 18
  linhas por mês somam o total de cada unidade, os papéis somam 17.308, os destinos 30.141, e os pendentes por mês
  (contagens menos observáveis) fecham em 749. Entrou a primeira taxa (agosto 15,7% × julho 6,7%, §7.5). O `03` marca a
  v2 como fonte e as limitações 1, 2 e 6 como resolvida, atendida e sem efeito.

- [x] **#31 · Rodada na v2** (14/10): `observada_609c947b15295c84`, a primeira depois do Ajuste 18, **conferida (46
  verificações**, 10 candidatas, 10 perfis, fonte inalterada). Comparada com a `3f9c…` (v1):

  | Medida | `3f9c…` (v1) | `609c…` (v2) |
  |---|---:|---:|
  | Erros estruturados / suspeitas / tokens | 30.141 / 1.280 / 592,9 mi | iguais |
  | Mensagem limitada | 1.009 | **0** |
  | Observáveis | 28.338 (94,0%) | **29.392 (97,5%)** |
  | Pendentes | 1.803 (6,0%) | **749 (2,5%)** |
  | Resíduo (causa + sintoma) | 538 (1,8%) | 565 (1,9%) |
  | Candidatas | 10 | 10 (as mesmas) |

  **Para onde foram os 1.055 que saíram da pendência** (1.009 de mensagem cortada + 46 de linha rejeitada; o histórico
  insuficiente foi de 14 para 15): retorno-string +1.002 (4.317 → 5.319 erros, 169,9 → 207,0 mi), causa não
  identificada +26, texto em literal +11, explicação solta +10, campo inexistente +3, retorno colado +1, sintoma não
  reconhecido +1. Ficam pendentes 514 (primeiro passo sem a assinatura), 215 (timeout: a regra pede o prompt), 15
  (histórico) e 5 (numeração). As demais unidades não mudam. **O retorno-dict não voltou** (2 erros) → #34. As 10
  candidatas somam 17.308 erros e 387,1 mi de tokens (65% dos tokens dos erros). As somas fecham: 29.392 + 749 =
  30.141; tokens 587,7 + 5,1 = 592,8 mi (arredondamento).

- [x] **#26 · Os dois parquets novos conferidos** (14/10), com `validacao/historico/inspecionar_parquet.py` (schema e agregados)
  e `validacao/conferir_contagens.py` (junção), sem nenhum valor de célula:
  - **`base_erros_minerados_full_v2.parquet` é a v1 sem o corte de texto:** as mesmas 31.421 linhas (30.141 erros +
    1.280 suspeitas, 20.986 execuções) e 69 colunas; nenhuma linha só numa das duas; `error_type` e `total_tokens`
    iguais em todas; a mensagem da v1 é o começo da da v2 em 31.421 de 31.421; as 1.009 mensagens no corte de 20.000
    são mais longas na v2 (a maior tem 833.507 caracteres).
  - **`base_contagens.parquet` é o pedido A:** 71.894 linhas, chave (execução, agente, papel) sem duplicata; 71.882
    execuções; `status_memoria` = OK em 71.893 e `JSON_INVALIDO` em 1 (a linha com quantidades nulas); 6 linhas com 0
    ActionSteps; 15 ActionSteps sem tokens. **Junção exata:** as 20.986 chaves da v2 existem nas contagens, com 0
    diferenças de erros, 0 de suspeitas e 0 casos de tokens dos erros acima dos do papel.
  - **Uma execução tem um agente só** (0 de 20.986 e 0 de 71.882 com mais de um): a limitação 6 não age nesta base.
    **A versão quase não varia** (`cod_vers_aget` = 1 em 85 linhas de erro e em 147 de 71.894 nas contagens).
  - **Globais:** 30.141 erros em 283.925 ActionSteps (10,62%); os erros estruturados gastam 592.858.874 de 3.729.280.264
    tokens (15,90%, o mesmo total da rodada `3f9c…`); 13.135 tokens por ActionStep, 19.670 por ActionStep com erro; a
    saída é 4,55% dos tokens no total e 9,01% nos passos com erro.
  - **Por mês** (soma igual aos totais):

    | Mês | Execuções | ActionSteps | Erros | Erro por ActionStep | ActionSteps por execução | Tokens |
    |---|---:|---:|---:|---:|---:|---:|
    | 2025-11 | 71 | 446 | 32 | 7,2% | 6,28 | 13.088.561 |
    | 2025-12 | 449 | 2.769 | 454 | 16,4% | 6,17 | 72.341.379 |
    | 2026-01 | 997 | 6.611 | 1.086 | 16,4% | 6,63 | 194.793.326 |
    | 2026-02 | 943 | 4.584 | 663 | 14,5% | 4,86 | 111.465.566 |
    | 2026-03 | 883 | 4.452 | 656 | 14,7% | 5,04 | 84.836.441 |
    | 2026-04 | 1.173 | 8.011 | 821 | 10,2% | 6,83 | 131.782.617 |
    | 2026-05 | 2.543 | 14.014 | 1.234 | 8,8% | 5,51 | 203.480.945 |
    | 2026-06 | 10.736 | 43.358 | 1.797 | 4,1% | 4,04 | 370.202.980 |
    | 2026-07 | 24.824 | 88.307 | 5.913 | 6,7% | 3,56 | 890.416.053 |
    | 2026-08 | 29.263 | 111.373 | 17.485 | 15,7% | 3,81 | 1.656.872.396 |

    **Agosto teve mais execuções e mais erro por ActionStep:** 18% mais execuções que julho, mas 2,96 vezes os erros;
    a taxa vai de 6,7% para 15,7%. Sem os erros do `try/except NameError` (5.667 em agosto, 95 em julho), fica 10,6%
    contra 6,6% — o sinal de harness explica parte do salto, não todo. Em agosto, 29.275 linhas para 29.263 execuções:
    12 execuções com dois papéis.

- [x] **#27 · Gerar o painel de novo no ambiente da base**, com `execucao/figuras_painel.py` corrigido (14/10): Rafael gerou o painel
  depois da correção (a figura de destinos descartava os 5.764 erros do sinal de harness e agora tem a faixa e uma trava)
  → commit `a4bd5f4`. **Ressalva:** a figura nova ainda não foi conferida; o que o relatório §7.2 cita sai da triagem
  e da cobertura, não da figura. Ver as barras (30.141 erros, 592,9 mi) fecha a conferência.

- [x] **#1 · Investigar os 5.818 erros de nome não definido sem passo anterior identificado** (13–14/10): os 5.818 são todos o
  primeiro ActionStep do papel, um erro por execução, 98% em agosto; a causa é uma instrução do system prompt do
  ContestacaoCivel (`try/except NameError`) que o interpretador do sandbox não captura — vista no trace inteiro da base 2
  (3 casos lidos), reproduzida no smolagents 1.26.0 e contada na base 3 (5.764 de 7.178 erros de nome); 460 estavam
  em estado perdido e nome inventado só pela posição → [`02` §7.8–7.10](02-relatorio-achados.md#78--o-nome-não-definido-no-primeiro-passo-contagens-de-1310),
  commits `ed06865`, `9fd032b` e `d975621`.
- [x] **#30 · Ajuste 17 aplicado e conferido** (13–14/10): a assinatura na linha que falhou decide antes da posição;
  `U_verificacao_try_nameerror`, destino harness nas bases 2 e 3; base 1 sem mudança (498 de 498); 169 testes; kit 0.7.0;
  pipeline da base 2 replicado (`validar`: 10 de 10 iguais); rodada `observada_3f9c2806cac9cd4d` conferida (46
  verificações), com 28.338 observáveis e 1.803 pendentes, como a simulação → [livro-razão, Ajuste 17](../../pipeline-entre-bases.md),
  commits `d975621`, `0e55110` e `e7c6cc1`; painel lido e §7.1–7.7 refeito → `a4bd5f4`.

- [x] **#10 · Relatório com as leituras do painel** (09/10): [`02` §7](02-relatorio-achados.md#7--leituras-do-painel) — onde estão
  os pendentes, destino de erros e tokens, custo por erro × frequência, concentração por papel, o padrão no tempo e o
  que vem depois do erro; cada número conferido com as tabelas das seções 2 e 3 (os valores por mês e por papel somam
  os totais). Ressalva escrita: sem denominador, não se sabe se agosto teve mais execuções ou mais erro por execução.
- [x] **#9 · Painel novo rodado** (09/10): rodada `observada_b4fcc7711a9ec8a6` no ambiente da base; contagens iguais às da
  `0d23103afd4fc0f4` (30.141, 23.034, 7.107, 17 unidades, 10 candidatas, 538 no resíduo) e os 7 gráficos de leitura
  gerados, sem a seção "gráficos não gerados". **Resto:** a suíte lá rodou 162 testes em vez de 164 — dois arquivos de
  teste estão na versão antiga (`test_comandos_third.py` e `test_mineracao_observada_base3.py`); copiar da `main`.
- [x] **#8 · Painel** (08–09/10): `executar.py painel` gera `<rodada>/painel/` com `painel.md` (resumo, cobertura,
  triagem), as figuras da rodada, a figura de cobertura e 7 gráficos de leitura, cada um com pergunta, como ler e
  limitação. Tudo calculado dos CSVs da rodada, com o hash de cada um conferido. Rodado na versão só com as tabelas;
  a versão completa é o item 9.
- [x] **#25 · Documentação da base 3, do zero** (08–09/10): [`01`](01-racionais.md) racionais, [`02`](02-relatorio-achados.md)
  relatório, [`03`](03-procedimento-validacao.md) procedimento e limitações, este roadmap, [`05`](05-pedido-queries.md)
  pedido de dados. Os documentos de análises anteriores (07/10) estão em [`historico/`](historico/README.md).
- [x] **#23 · Teste com resposta conhecida** (08/10): a base 1 pela mesma query da base 3 — 498 de 498 erros com par, 415 na
  mesma unidade, 83 pendentes, 0 em unidade errada. Ver [procedimento §3](03-procedimento-validacao.md#3--teste-com-resposta-conhecida-a-base-1-pela-mesma-query).
- [x] **#24 · Rodada oficial** (08/10): `observada_0d23103afd4fc0f4`, igual à de 07/10; 46 verificações.
- [x] **#22 · Adaptação do pipeline à base 3** (08/10): orquestração só em Python (`executar.py`, sem notebooks), 164 testes,
  validação sem depender de resultados antigos. Ver [procedimento §2](03-procedimento-validacao.md#2--o-que-foi-conferido).
- [x] **#21 · Leitura do parquet** (antigo 4.10 do plano) — leitor único `analysis/leitor_trace.py`, que abre CSV ou um único
  parquet → `bd3db6b`; `analysis/README.md` (intake).
- [x] **#20 · O `plano-atual.md`** — decidido em 09/10: vira o schema dos roadmaps (o mesmo para todas as análises); as
  decisões vão para `decisoes.md`, o que atravessa as bases para `roadmap-transversal.md`, e cada base ganha o seu
  roadmap em checkboxes; a base 2 ganhou pasta → `analysis/plano-atual.md`; `analysis/2026-09-trace-law-flow-second/`.
