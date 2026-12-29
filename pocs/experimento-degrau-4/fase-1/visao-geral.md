# Fase 1 — o desenho do experimento (resumo de trabalho)

[Checklist](checklist.md) · [Visão geral](visao-geral.md) · [Metodologia](metodologia.md) · [Roadmap](roadmap.md)


> **Status:** notas do Rafael, validadas em conversa (14/11/2026). Não é documento oficial. **Em fechamento (04/12/2026):** vai virar a visão geral da fase 1; o que falta está no [roadmap](roadmap.md#fechar-o-desenho).
> Fonte: `02-fase-1-mitiga-erro.md` + `04-relatorio-volumetria.md` + `01-plano-geral.md` (§8.2) + `03-conceitos.md`, branch `2026-11-11-pocs-experimentos-design` (PR #44).
> **Como ler:** premissas → linha do tempo → cada estágio em passos, e cada passo com *por quê → como → o que sai*. Os conceitos profundos (a matemática por trás) ficam no documento de **[metodologia](metodologia.md)** — aqui só se diz o que cada um decide; a seção final lista o que vai para lá.
> Destino provável: este texto vira o documento de **descrição do desenho**; a metodologia estende o `03-conceitos.md`.

## 0. A pergunta (duas partes)

> **A memória que já temos mitiga o erro que ela descreve, quando injetada num agente real? E a que custo?**

- "mitiga?" → medida: **eficácia** (redução relativa da taxa de erro)
- "a que custo?" → medida: **custo líquido** em tokens
- a régua **`e_min`** liga as duas

## 1. As premissas (o que o desenho assume, e por que cada uma dirige uma peça)

| # | Premissa | Consequência no desenho |
|---|---|---|
| P1 | **O agente de hoje ≠ o agente do histórico** (modelo/prompt podem ter trocado; *exemplo:* um erro já caiu 49%→13% em um mês) | números históricos só escolhem *onde olhar*; a régua usa números **de hoje**, medidos no piloto |
| P2 | **O agente é estocástico** — o mesmo input erra hoje e acerta amanhã | unidade de inferência = **input**; repetições `K` do mesmo input; pareamento por input |
| P3 | **O erro tem mecanismo** — dispara quando certas condições se encontram | o erro **concentra** em inputs, não é loteria uniforme → existe o gatilho (inputs que já erraram), usado só quando o erro é raro |
| P4 | **Quem define o erro também o mede** (mesma regra) | a medida pode errar ou ser deslocada → guardas: migração na unidade, leitores cegos, regra congelada |
| P5 | **A observação é a execução** (binária: erro aconteceu?) — passos da mesma execução não são independentes | taxa por execução, não por passo |
| P6 | **"Compensa" é conta de população** — injeção paga `c` em 100% das execuções, economiza `s` só nas `π` que errariam | precisa de amostra da população (sorteado), não só de inputs que erram |

E o porquê de cada uma:

*Antes de tudo, uma palavra:* **input** = a tarefa que o usuário dá ao agente (o documento a analisar, a petição a responder, o caso a rotear). Cada vez que o agente roda um input, gera uma **execução** — o trace completo daquela rodada.

**P1 — o agente de hoje não é o do histórico.** Modelo e prompt mudam sob nossos pés (*exemplo, unidade sandbox:* num agente, um erro caiu de 49% para 13% em um único mês). Consequência: os dois números históricos que a volumetria mediu — `π` (a taxa de erro: em quantas execuções ele aparece) e `s` (o custo em tokens do passo que errou) — servem só para *escolher onde olhar* (triagem). Todos os números que entram na régua do veredito — `π`, o ruído da Eq. 9 do Miller e o próprio `s` — são medidos no agente de hoje, no piloto.

**P2 — o agente é estocástico.** O mesmo input, rodado hoje e amanhã, dá resultados diferentes — o erro não é determinístico. Consequência: o experimento não roda nem "um input só muitas vezes" nem "inputs diferentes uma vez só" — roda **`N` inputs distintos, cada um `K` vezes** (cada repetição = uma execução nova, com seu próprio trace). E a comparação entre braços é feita **dentro de cada input** (pareada) — assim a "dificuldade" do input sai da conta e só sobra o efeito da memória (Miller 2024, Eq. 7). `K` = 5; `N` sai da Eq. 9 do Miller no fim do piloto ([passo 5](passo-5-piloto.md)).

**P3 — o erro tem mecanismo, e é isso que cria o gatilho.** O erro não é uma loteria uniforme: ele dispara quando certas condições do input se encontram — é esse padrão identificável, com gatilho claro, que a lição da memória tenta ensinar o agente a evitar (a memória só existe porque a mineração achou esse padrão). Daí vem a ideia do gatilho: um input que já produziu o erro carrega a condição, então tende a errar de novo — essa chance é a **taxa de reprodução `p`**. Se `p` for muito maior que `π` — o erro concentrado em poucos inputs —, procurar o erro onde ele já aconteceu custa ordens de grandeza menos execuções do que sortear inputs da população. É também por isso que não dá para congelar **um** input aleatório qualquer e rodá-lo cem vezes: ele provavelmente não carrega a condição do mecanismo, nunca erra, e o experimento nasce morto (`0 × 0 × 0` erros nos três braços). **Corolário (decidido em 21/12/2026):** o padrão é o **sorteado** (amostra aleatória da produção: a população real, de onde saem a eficácia, `π` e o custo líquido); o **gatilho** (inputs que já erraram) só entra quando o erro é raro demais para o sorteado. O experimento de agora roda um agente só, o JoogleAnalytics, só com sorteadas ([passo 2](passo-2-entradas.md)).

**P4 — quem define o erro também o mede.** A mesma regra (a assinatura da unidade) que classificou os erros na mineração é a que rotula as execuções do experimento. Isso é bom (consistência) e perigoso (se a regra erra, erra em todo lugar — e a memória pode só *deslocar* o erro para um padrão que ela não reconhece). Por isso existem as guardas: migração na unidade, leitores cegos, regra congelada por hash.

**P5 — a observação é a execução.** O alternativo seria contar por passo: cada ActionStep seria uma observação, e a amostra pareceria muito maior. O problema é que os passos **não são independentes**: o que o passo 3 fez muda o contexto do passo 7 — o erro contamina a cascata que vem depois dele. Contar por passo fingiria ter várias observações quando há uma só decisão (e inflaria a confiança do teste). Então o rótulo é por execução inteira: o erro-alvo aconteceu pelo menos uma vez, sim ou não.

**P6 — "compensa" é conta de população.** Os símbolos do `e_min` (detalhados no §4): `c` = o custo da injeção por execução (o tamanho da memória em tokens — pago **sempre**, erre o agente ou não); `π` = a fração das execuções que teriam o erro; `s` = os tokens gastos no passo que errou (a economia quando o erro é evitado). Como a economia só acontece na fração `π` e o custo acontece em 100%, a pergunta "compensa?" só se responde numa amostra da população — o **sorteado**, que vem naturalmente cheio de inputs típicos (sem erro) mais os que erram — e não só no gatilho, que é artificialmente 100% casos de erro.

## 2. As medidas

| Medida | Resumo |
|---|---|
| **erro-alvo por execução** | sim/não — o classificador procura a **causa (mecanismo)** do erro; regras = submecanismos |
| **taxa por braço** | fração de execuções com "sim" |
| **eficácia** | `1 − (taxa_com_memória ÷ taxa_sem_memória)` — a redução relativa do erro |
| **custo líquido** | `média tokens(com_memória) − média tokens(sem_memória)` — o que se paga (ou economiza) de fato |
| **tempo** | segundos da execução inteira — só reportado, nunca é régua |
| **guardas** | migração na unidade, oportunidade, outros erros, classificador, leitura humana — proteção do veredito |

E o porquê de cada uma:

**Erro-alvo por execução — o rótulo de tudo.** Cada execução recebe um "sim/não": o erro-alvo aconteceu ao menos uma vez? Quem decide é o **classificador** — um programa determinístico (sem LLM julgando) que procura na execução a **causa (mecanismo)** do erro-alvo, a mesma que a memória descreve. Dentro da unidade, cada regra da mineração cobre um **submecanismo**, e a classificação é parametrizada pela unidade-alvo do par (*exemplo, unidade sandbox:* `funcao_proibida`, `import_bloqueado`, `modulo_ausente`, em `mineracao_U_sandbox.py`).

**Taxa por braço — a contagem simples.** Fração de execuções do braço que vieram com "sim". É o número bruto do qual a eficácia sai.

**Eficácia — a medida da pergunta 1** ("a memória mitiga o erro?", §0). `1 − (taxa_com_memória ÷ taxa_sem_memória)`: se sem memória o erro sai em 40% e com memória em 20%, a eficácia é 50% — *metade* dos erros foi evitada, não "20 pontos a menos". A diferença absoluta (20 pontos) vai ao lado, porque as duas leituras respondem coisas diferentes: a relativa diz o tamanho do efeito, a absoluta diz quanto ele vale na prática.

**Custo líquido — a medida da pergunta 2** ("a que custo?", §0). Cada execução soma os tokens de **todas** as chamadas de modelo (entrada + saída). Três contrastes:
- `média(com_memória) − média(sem_memória)` = **o que a memória custa de fato por execução** — pode sair positivo (pagou `c` e não economizou) ou negativo (os passos poupados pagaram a injeção com troco);
- `média(com_memória) − média(placebo)` = **a economia dos passos evitados** — como memória e placebo incham o prompt igual, a diferença entre eles é o que o *conteúdo útil* economizou;
- `média(placebo) − média(sem_memória)` = **o custo puro da injeção** — deve dar ≈ `c`, e é o cheque de que o placebo incha o prompt como a memória.

Sobre a "distribuição": cada execução tem seu custo — umas gastam 5 mil tokens, outras 200 mil — e essa pilha de valores é o que se resume em três estatísticas: **média** (o orçamento é aditivo — o que se paga no fim do mês é a soma), **mediana** (a execução típica) e **p90** (a cauda longa, onde a economia mora). A incerteza da **média** sai pelo TCL, sobre as diferenças por input, como no Miller; a da **mediana e do p90**, por bootstrap que re-sorteia inputs (→ [metodologia](metodologia.md#a-estatística-pelo-miller)).

**Tempo — reportado, nunca régua.** Mede-se os segundos da execução inteira (do primeiro ao último passo), mas ele **não entra em nenhum critério de sucesso**: depende da fila e da carga do gateway, não da memória. Dinheiro, na prática, é `tokens × preço do gateway`.

**Guardas — como a eficácia pode mentir.** Três frentes, cada uma contra uma forma de enganar a si mesmo:

**1. A régua mede direito?** O classificador é toda a medida — se ele rotula errado, o experimento mede uma ilusão com precisão linda. No piloto, dois agentes de leitura rotulam uma amostra de execuções, cegos ao braço e ao rótulo do script, e o pesquisador julga as discordâncias; esse é o gabarito, e a regra é comparada com ele (mínimo de 90% em cada medida, [passo 5](passo-5-piloto.md#o-que-o-piloto-mede)): **sensibilidade** (dos erros de verdade, quantos ela achou) e **precisão** (dos marcados, quantos eram erro). Depois disso ela congela por hash.

**2. O erro mudou de endereço?** A unidade agrupa os padrões de erro da mesma causa; o alvo é um padrão só. Se a memória cura o padrão-alvo mas o agente passa a errar pelo submecanismo vizinho, o alvo zera e a migração sobe — **deslocou, não mitigou**. Mede-se contando, por execução e por braço, os erros **da unidade fora do padrão-alvo** — que é também o que a comparação regra estrita × ampla faria, então uma guarda só cobre as duas. (Atenção ao nome: no pipeline, "resíduo" é o balde dos erros que não casam com **nenhuma** unidade — outra coisa.)

**3. Nada piorou em volta?** Checagens baratas (a lista completa, com as duas metades das entradas e a avaliação das respostas finais cega ao braço, está no [passo 8](passo-8-medir.md)):
- **outros erros** — a taxa de erros fora da unidade-alvo não pode subir no braço com memória (a memória não pode custar erros novos);
- **oportunidade** — a fração de execuções que **chega ao ponto** onde o erro podia acontecer tem que ser parecida entre braços: se a memória faz o agente falhar antes, o erro-alvo não acontece e a taxa crua parece melhor — piora disfarçada de cura;
- **leitura humana** — uma execução inteira de cada braço é lida para pegar o que nenhuma regra prevê.

## 3. Os braços

| Braço | Invólucro da memória (nome a confirmar — §6) | Função |
|---|---|---|
| **sem memória** | nada (agente de produção) | referência — dá o `π` e o custo base |
| **placebo** | texto **verdadeiro**, mesmo invólucro, mesmo tamanho (±10%), **sem relação com a tarefa** — NÃO é aleatório | separa "memória mitiga" de "mexer no prompt mitiga" |
| **com memória** | a lição revisada | eficácia + custo líquido |

E o porquê de cada um:

**Sem memória — a régua do mundo sem intervenção.** É o agente de produção rodando como roda hoje. Dele saem os dois números de referência: a taxa de erro base (sem ela não existe "redução") e o custo de tokens de uma execução normal (sem ele não existe "custo líquido"). Toda comparação é contra ele.

**Placebo — o controle do tamanho do prompt.** Se o braço com memória melhorar, pode não ser a lição — pode ser qualquer texto extra ali (o prompt maior já muda o comportamento do modelo). O placebo é o antídoto: um texto **verdadeiro**, no mesmo invólucro da memória (o que a plataforma usar — §6), com tamanho igual (±10%), mas **sem relação com a tarefa** — não é texto aleatório nem besteira, é conteúdo plausível de outro domínio. Se a memória vencer o placebo, o efeito é do *conteúdo da lição*, não de "prompt inchado".

**Com memória — o tratamento.** A lição revisada, injetada no invólucro que a plataforma reservar para isso (§6). É o braço que responde a pergunta — sua taxa de erro contra as outras duas dá a eficácia; seus tokens contra os outros dois dão o custo líquido.

**Braço autogerado em espera (decidido em 21/12/2026).** O braço em que o próprio agente escreve a memória (decidido em 13/11 como quarto braço exploratório) fica **fora do experimento principal**, para simplificar o desenho. Ele continua existindo: pode rodar depois como **experimento alternativo**, à parte, comparando a memória revisada com a que o agente escreve sozinho. **Antes, falta uma peça:** hoje o pipeline que produz a memória é todo determinístico, e o braço autogerado precisa que uma LLM escreva a lição a partir do erro ([experimentos alternativos](roadmap.md#experimentos-alternativos-depois-do-experimento-principal)).

Duas comparações por par (memória > sem; memória > placebo) — como o veredito usa as duas está no [passo 8](passo-8-medir.md) (o `p` do par é o maior dos dois). Placebo × sem é só descritivo (sanity check).

## 4. A régua `e_min` (calculada, não medida)

```
e_min = c / (π · s)
```

- `c` = tokens que a injeção custa por execução (tamanho da memória × passos; o tamanho é **estimado** até ser medido)
- `π` = taxa de erro **de hoje** (piloto)
- `s` = custo **mediano** do passo com erro **de hoje** (piloto, [passo 5](passo-5-piloto.md#o-que-o-piloto-mede), item 3; o da volumetria só serve à triagem e vira conferência)

Derivação: a memória economiza `e·π·s` por execução (evita a fração `e` dos erros, que aconteceriam em `π` das execuções e custariam `s` cada) e custa `c` sempre; compensa quando `e·π·s ≥ c`. Break-even por valor esperado — auditável com 3 números, não vem de artigo. É a mesma ideia do ponto de equilíbrio `c/(c+s)` do plano geral §8.2.

**`e_min` já contém o custo:** eficácia > `e_min` = "mitiga E compensa *na previsão*". O custo líquido **medido** é a conferência empírica — se a eficácia passa da barra mas o custo sai positivo, alguma premissa furou (`s` estimado com poucos erros, cauda, canais do modelo). `e_min` decide se a aposta valia a pena; o custo líquido diz se ela se pagou. **Na triagem (passo 1)**, o `e_min` com `π` histórico é o único teste de viabilidade: abaixo de 100%, o par segue para o piloto ([passo 1](passo-1-ficha.md)).

## 5. A linha do tempo (ordem dos estágios)

```
PREPARAÇÃO → ambiente fechado, código lido, aprovações
   ↓
VOLUMETRIA (trace histórico) → π + s → teste de viabilidade (e_min inicial)
   ↓
ENTRADAS + CLASSIFICADOR   → reserva sorteada e congelada; script que rotula, testado
   ↓
PRÉ-REGISTRO (1ª parte)    → congela hipótese, teste, teto de 1.000 execuções, efeito (1/4, reserva 1/3), regras do piloto, script do piloto,
                             conferência do classificador, textos (memória, placebo, injeção)
   ↓
PILOTO                     → 3 braços × 20 inputs sorteados × 5 repetições; mede π, ruído, s, custo, classificador
                             (o efeito fica fechado até a medição)
   ↓
PRÉ-REGISTRO (2ª parte)    → congela e_min, classificador e o total de inputs (Eq. 9 do Miller); se nem 1/3
                             cabe no teto, roda o teto e declara a menor queda visível (Eq. 10)
   ↓
O RESTO DO EXPERIMENTO     → 3 braços × os inputs que faltam × 5
   ↓
MEDIR E JULGAR             → análise com piloto + resto (e a conferência sem o piloto) → 1 dos 7 desfechos (inconclusivo é resposta final)
```

A sonda (o antigo estágio 0) e o replay de passo **saíram em 21/12/2026**; o piloto passou a ser a primeira parte do experimento e as execuções dele contam ([roadmap](roadmap.md#a-sonda-retirada-em-21122026), [passo 5](passo-5-piloto.md)).

**O teto (decidido em 22/12/2026):** no máximo 1.000 execuções nos 3 braços, piloto incluído (cerca de 66 entradas × 5 × 3). A taxa de erro de hoje escolhe o efeito: a queda de 1/4 se couber, senão a reserva de 1/3; se nem ela couber, roda-se o teto mesmo assim, declarando antes a menor queda que ele enxerga ([passo 6](passo-6-tamanho.md)). Com o teto, **o inconclusivo é a resposta final para o par**: não se acrescentam entradas depois de ver o resultado ([passo 9](passo-9-julgar.md)).

## Onde está cada seção

Os números de seção (§) do texto original foram mantidos.

| Seção | Arquivo |
|---|---|
| §0 a §5 | este arquivo |
| §6 | [passo 0](passo-0-ambiente.md) |
| §7 e §15 | [passo 1](passo-1-ficha.md) |
| §8 | a sonda, retirada em 21/12/2026 ([roadmap](roadmap.md#a-sonda-retirada-em-21122026)); o passo 4 passou a ser o [pré-registro das regras](passo-4-pre-registro.md) |
| §9 | [passo 5](passo-5-piloto.md), com o que congela antes ([passo 4](passo-4-pre-registro.md)) e depois ([passo 6](passo-6-tamanho.md)) |
| §10 | [passo 2](passo-2-entradas.md), [passo 7](passo-7-rodar.md), [passo 8](passo-8-medir.md) e [passo 9](passo-9-julgar.md) |
| §11 | [passo 9](passo-9-julgar.md) |
| §12 | [metodologia](metodologia.md) |
| §13 | [literatura](literatura.md) |
| §14 | [roadmap](roadmap.md#em-aberto-no-texto-original) |
| (estudo, fora da numeração) | [quiz de estudo](quiz-estudo.md): perguntas e respostas para entender o desenho; não é decisão |
