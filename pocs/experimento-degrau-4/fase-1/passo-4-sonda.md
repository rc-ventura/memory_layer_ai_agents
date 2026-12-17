# Fase 1 — passo 4: a sonda

[Checklist](checklist.md) · [Visão geral](visao-geral.md) · [Metodologia](metodologia.md) · [Roadmap](roadmap.md)

**O que se faz neste passo:** rodar o agente de hoje, **sem memória**, nas entradas do gatilho, para ver se o erro ainda existe e com que frequência volta. É a triagem barata antes de montar o resto.

**O que este documento é:** a regra que vale para qualquer par. Números e agentes citados como exemplo são **inventados**.

**Pronto quando:** cada par está como **"segue"**, **"adiado"** ou **"não testável hoje"**, com o número de execuções fixado antes de rodar e o resultado anotado.

## Por que

O agente de hoje pode não ser o do histórico: modelo e prompt mudam. *Exemplo (unidade sandbox):* num agente, o erro "usar `pandas` sem importar" caiu de 49% para 13% de um mês para o outro. Descobrir aqui que não há o que testar custa poucas execuções; descobrir depois custaria o experimento inteiro.

## O que a sonda faz

Pega entradas que **já fizeram o agente errar** ([gatilho](passo-2-entradas.md#os-dois-conjuntos)) e roda de novo, **sem memória**. Conta em quantas execuções o erro voltou. Isso mede a **taxa de reprodução** (`p`): a chance de uma entrada que já errou errar de novo.

É **um braço só** (gatilho, sem memória), e as execuções valem **por par**: com 4 pares, são 4 sondas. Não há braço com memória na sonda.

**A sonda não é piloto** (decidido em 17/12/2026): ela só responde se o erro existe e com que ordem de grandeza volta. As execuções dela **não entram na medida do piloto**, e as entradas dela **podem voltar no experimento final**. O piloto mede por conta própria ([passo 5](passo-5-piloto.md)).

**Quais entradas:** as **primeiras do gatilho na reserva congelada**, na ordem dela ([passo 2](passo-2-entradas.md#qual-conjunto-em-cada-estágio)), nunca à escolha de quem roda. Isso vale também para a leva de até 30 execuções com poucas entradas distintas.

Duas perguntas: **quantas vezes rodar** e **o que concluir**.

## Quantas execuções

**Número fixo, escolhido antes de rodar.** Não se roda "até o erro aparecer".

### Por que número fixo não distorce a estimativa

Imagine que, na verdade, o erro volta em **1 de cada 10 execuções** (10%), e que ninguém sabe disso.

**Regra A: rodar até o erro aparecer e parar.**

| Em qual execução o erro apareceu | A conta | Estimativa |
|---|---|---:|
| na 1ª | 1 erro em 1 | 100% |
| na 3ª | 1 erro em 3 | 33% |
| na 10ª | 1 erro em 10 | 10% |

Para-se sempre no momento em que acabou de aparecer um erro. A conta, por isso, tem sempre pelo menos 1 erro, e a estimativa sai alta.

**Regra B: rodar sempre o mesmo número (30) e contar.**

Esperam-se uns 3 erros. Às vezes vêm 1, às vezes 5, variando para os dois lados; em média dá 3 em 30, ou 10%. Como o número foi decidido **antes** e não depende do que apareceu, a estimativa não puxa para nenhum lado.

*Simulação (16/12/2026, 60 mil experimentos de até 30 execuções), com taxa verdadeira de 10%:* número fixo → média das estimativas **10%**; parar no primeiro erro → **26%**. Com taxa de 30%, a segunda regra dá 52%.

### O teto: o que zero erros ainda diz

Rodou-se 30 vezes e **nenhuma execução teve o erro**. Ele sumiu, ou só não apareceu por azar?

**1. E se o erro ainda voltasse 10% das vezes?** Cada execução teria 90% de chance de sair limpa. Para as 30 saírem **todas limpas**, esses 90% teriam de acontecer 30 vezes seguidas: 0,9 × 0,9 × ... (30 vezes), que dá **uns 4%**. É raro: 1 chance em 25.

**2. O que concluir.** Viu-se algo que só aconteceria 4% das vezes **se** o erro voltasse 10%. Há duas explicações: o erro volta 10% e houve muito azar (4% de chance), ou o erro volta **menos** que 10% e ver 30 limpas é normal. A segunda é bem mais provável. Por isso se diz: "é muito provável que o erro volte **menos** que 10% das vezes".

**3. O teto** é essa frase: o valor acima do qual a explicação do azar fica implausível. Ele **não é a taxa do erro**, só um limite de cima:

| Taxa real do erro | Combina com 30 execuções limpas? |
|---:|---|
| 10% | só com muito azar (uns 4%) |
| 3% | sim, é o esperado |
| 0% (o erro sumiu) | sim |

A sonda não distingue entre os dois últimos. Diz só que a taxa está **abaixo de 10%**.

**4. Quanto mais execuções limpas, mais baixo o teto**, porque o azar fica mais difícil. Em cada linha, a chance de a sonda sair toda limpa, se a taxa fosse exatamente o teto, é de uns 3% a 5%:

| Execuções sem nenhum erro | Teto da taxa |
|---:|---:|
| 10 | menor que 30% |
| 30 | menor que 10% |
| 60 | menor que 5% |

Com 10 execuções, "menor que 30%" informa pouco. Com 60, já é "menor que 5%".

A conta está na [metodologia](metodologia.md#tamanho-de-amostra-da-sonda-confiança-de-desenho): é `n ≈ 3 ÷ p`, e o teto é a mesma conta ao contrário (`p < 3 ÷ n`). O 95% é uma **meta de planejamento**, escolhida antes de rodar, e não a margem de incerteza de uma medida.

### De onde vem o 30: a menor frequência que vale medir

O 30 sai de quatro passos.

**1. Existe uma taxa abaixo da qual não vale montar o experimento.** No experimento final se compara **com** e **sem** memória. Se o erro volta pouquíssimo, os dois lados quase não têm erro para contar, e o acaso engole a diferença. *Exemplo inventado:* o erro volta 1% das vezes; em 100 execuções saem 1 erro sem memória e 0 com memória, e não há como saber se foi a memória ou sorte. Essa taxa mínima é o **`p_mín`**: a menor taxa de reprodução que o experimento ainda consegue medir.

**2. O `p_mín` é uma escolha, e ela tem custo.** Quanto menor o `p_mín` aceito, mais execuções o experimento final pede. *Ordem de grandeza (fórmula padrão para comparar duas taxas, para uma memória que corta o erro pela metade; ignora pareamento, repetições e `ρ`, que o [passo 5](passo-5-piloto.md#tamanho-do-piloto-a-definir) ainda define):*

| `p_mín` | Sonda (execuções) | Experimento final, por braço (aprox.) |
|---:|---:|---:|
| 30% | 9 | ~120 |
| 20% | 15 | ~200 |
| 10% | 30 | ~430 |
| 5% | 60 | ~900 |

**3. Do `p_mín` ao número de execuções da sonda.** Quer-se que a sonda responda: "o erro volta **menos** que o `p_mín`, ou não?". Pela conta do teto (acima), uma sonda com `n` execuções limpas diz que o erro está abaixo de `3 ÷ n`. Para esse limite coincidir com o `p_mín`: `3 ÷ n = p_mín`, logo **`n = 3 ÷ p_mín`**. Com `p_mín` = 10%, `n` = 30. A sonda é barata para qualquer valor; o que muda é o experimento final.

**4. O que acontece no fim.** Se a sonda de 30 vem **limpa**, o erro, se existe, volta menos que o `p_mín`, ou seja, menos do que o experimento consegue medir. O par fecha como **"não testável hoje"**. Se aparece algum erro, ele existe e o par segue (regra abaixo).

**Decidido em 16/12/2026:** `p_mín` = **10%** como valor **provisório**, ou seja, **30 execuções** por par. Ele é revisto quando o tamanho do piloto for definido no [passo 5](passo-5-piloto.md#tamanho-do-piloto-a-definir), porque o que se aceita rodar no experimento final é o que o sustenta.

### A regra: qualquer erro, segue

**Em uma frase:** se a sonda de 30 vê **um erro ou mais**, o par segue; se vê **nenhum**, é "não testável hoje".

| Resultado nas 30 | Desfecho |
|---|---|
| **nenhum erro** | **não testável hoje**: a taxa está abaixo do `p_mín` (com menos de 15 entradas distintas, [com ressalva](#quando-o-gatilho-tem-poucas-entradas-distintas)) |
| **um ou mais erros** | **segue**: o erro existe, e uma taxa de `p_mín` ou mais **ainda não está excluída** |

**Por que a regra é frouxa.** A sonda pode errar de dois jeitos, e eles não custam o mesmo:

- **Barrar um par bom:** o par é perdido e ninguém o reexamina.
- **Deixar passar um par fraco:** gasta-se o piloto, que vem de qualquer forma e é quem mede a taxa direito.

Como o primeiro erro é o pior, a regra aceita que alguns pares fracos passem para não perder pares bons.

**Com 1 ou 2 erros,** a taxa estimada (3% ou 7%) é imprecisa, e pode estar **abaixo** do `p_mín`: o par segue porque, com tão poucas execuções, uma taxa de 10% ou mais ainda cabe (1 erro em 30 é compatível com taxas de uns 1% a 17%). O par segue anotado como **"taxa incerta, confirmar no piloto"**, para ninguém tratar o número como medida firme. Se a taxa basta, quem decide é o piloto.

**A alternativa descartada** era exigir 3 erros em 30 (que seria 10%, o `p_mín`). Ela barraria por azar muitos pares bons: 4 de cada 10 dos pares com taxa de exatamente 10%. A tabela, com a conta dos dois tipos de erro, está na [metodologia](metodologia.md#por-que-qualquer-erro-segue).

**Decidido em 16/12/2026.**

### Um exemplo (inventado)

Um par, com 30 execuções do gatilho, sem memória:

| O que apareceu nas 30 | Estimativa da taxa | Leitura |
|---|---|---|
| **0 erros** | menor que 10% (o teto) | volta pouco demais para medir: **"não testável hoje"** |
| **9 erros** | 30% (9 ÷ 30) | o erro existe e volta bastante: **segue**; o piloto afina a taxa |
| **2 erros** | 7% (2 ÷ 30), podendo ser de cerca de 2% a 21% | o erro existe, mas a estimativa é larga: **segue**, anotado como "taxa incerta, confirmar no piloto" |

### Quando o gatilho tem poucas entradas distintas

Decidido em 16/12/2026. O gatilho pode ter menos entradas distintas que as 30 execuções (por exemplo 10, rodadas 3 vezes cada).

1. **Antes de rodar, procurar mais entradas** (por exemplo, um período maior do histórico), até chegar perto de 30 distintas ([passo 2](passo-2-entradas.md)).
2. Se não houver, **repetir por igual** as entradas disponíveis e **anotar quantas eram distintas**.
3. **Apareceu erro:** vale como está. O erro existe, qualquer que seja o número de entradas.
4. **Zero erros com poucas entradas** (referência: menos de **15 distintas**): o par fica **"não testável hoje, com ressalva"**. O teto de "menos de 10%" é otimista, porque as mesmas entradas repetidas podem não representar o resto do gatilho. O **pesquisador decide**: aceitar, procurar mais entradas ou rodar mais.

Por que: se o erro se concentra em certas entradas, as 10 que se tem podem ser justamente as que não o repetem, e rodá-las de novo não ajuda. Isso é uma **hipótese**, não um fato: se todas as entradas se comportarem parecido, repetir é tão bom quanto rodar entradas diferentes. Quem mede é o piloto. As tabelas estão na [metodologia](metodologia.md#entradas-repetidas-na-sonda).

## O replay de passo

O trace grava as mensagens exatas que o modelo recebeu em cada passo. O **replay** é um script que reenvia ao **modelo**, direto, as mensagens do passo `t` que errou: **uma chamada por repetição, sem ferramentas e sem rodar o agente**. Depois lê o código da resposta, sem executá-lo, para ver se o erro voltou. A mecânica passo a passo, o que o smolagents oferece e por que 20 repetições estão na [metodologia](metodologia.md#mecânica-do-replay-de-passo).

Ele vem **depois** da execução inteira da sonda, em cima do trace que ela produziu, e tem duas levas sobre o mesmo passo:

| Leva | Pergunta |
|---|---|
| 20 reenvios **sem** memória | o erro volta nesse contexto congelado? É a conferência com a execução real |
| 20 reenvios **com** memória | a memória muda a resposta ali? (volta em 16 de 20 sem e em 4 de 20 com: faz diferença) |

O **20** por leva (decidido em 16/12/2026) é escolha, não conta de poder: uma repetição só não prova nada (o modelo varia), 20 contra 20 custam 40 chamadas por passo e enxergam mais efeitos que 10 contra 10 ([metodologia](metodologia.md#mecânica-do-replay-de-passo)).

**O que o replay entrega:** um **sinal direcional**, não um veredito. Ele só mede aquele passo, naquele contexto congelado; ficam de fora as ferramentas respondendo, a cascata depois do erro, os tokens e o tempo. O replay **nunca** diz que a memória mitiga.

**O que é o sinal.** Conta-se em quantas das respostas o erro apareceu, **sem** e **com** memória. Há **sinal** quando, com a memória, o erro **cai em 3 a cada 20 respostas ou mais** (*exemplo:* 16 erros em 20 sem memória e 13 ou menos com ela). Menos que isso é **sem sinal**. A regra completa, com a tabela, está [mais abaixo](#quando-há-sinal-uma-regra-de-referência); o corte é de referência, e quem decide é o pesquisador.

**O que muda para o par:** **com sinal, segue** para a execução inteira; **sem sinal, é adiado**.

**Onde o texto da memória entra no pacote** é o formato da injeção, **definido no [passo 0](passo-0-ambiente.md)**. O replay **com memória só roda depois de esse formato estar fechado** (decidido em 16/12/2026), para o sinal valer para o formato do experimento. A execução inteira da sonda e o replay **sem** memória não esperam por isso. A sonda **não confere o injetor**: ela roda sem memória; essa conferência fica para o piloto.

### Quantos passos se reenviam

**Até 3 passos por par** (decidido em 16/12/2026), com 20 reenvios sem memória e 20 com memória em cada um (120 chamadas por par, no máximo).

- **Um passo por execução**: o primeiro com erro, para os passos não serem redundantes.
- Se a sonda deu mais de 3, escolhem-se **pela ordem já congelada** das reservas ([passo 2](passo-2-entradas.md#como-montar-na-prática-)), e não à mão, para ninguém escolher os passos que favorecem a memória.
- Se deu menos de 3, usam-se todos; com 1 ou 2, o resultado é anotado como **frágil**.
- Somam-se as respostas dos passos e **grava-se também o resultado de cada passo**, para o pesquisador ver se o efeito aparece em todos ou só em um.

A comparação das opções (um passo, somar, contar passo a passo) está na [metodologia](metodologia.md#quantos-passos-se-reenviam-no-replay).

### Quando há sinal: uma regra de referência

Do replay saem duas contagens: erros **sem** memória e erros **com** memória. A diferença é `sem − com`. *Exemplo com um passo, 20 respostas de cada lado:*

| Sem memória | Com memória | Diferença | Leitura |
|---:|---:|---:|---|
| 16 | 4 | 12 | caiu muito |
| 16 | 10 | 6 | caiu um pouco |
| 16 | 13 | 3 | no limite: **sinal** |
| 16 | 15 | 1 | quase igual: sem sinal |
| 16 | 16 | 0 | igual: sem sinal |

**Referência (16/12/2026):** há **sinal** se, somando os passos reenviados, o erro cair **3 a cada 20 respostas ou mais** com a memória (um passo: 3 em 20; dois: 6 em 40; três: 9 em 60); abaixo disso, **sem sinal**, e o par é adiado. O 3 é uma **escolha de quanto risco aceitar**, e não sai de um dado. O corte é **frouxo de propósito**: aceita **até uns 21% de sinal à toa** (falso positivo) com um passo (o pior caso, para qualquer taxa de erro; uns 6% com três passos somados), porque sinal à toa só custa o piloto, que pega a memória que não faz nada. Em troca, o replay tem **80% de verdadeiro positivo** (a memória funciona e o replay dá sinal) para quedas de uns **25 pontos percentuais** com um passo (de 50% para 25%, por exemplo), e uns 22 com três; uma queda menor passa só às vezes. As contas e as tabelas estão na [metodologia](metodologia.md#a-regra-de-referência-do-sem-sinal). Ele serve para pegar o que funciona bem, não o que funciona pouco. Quem quiser menos sinal à toa pode subir para 4 em 20 (pior caso de uns 13%), ao custo de só enxergar quedas de uns 30 pontos.

Qualquer queda com a memória já é um **indício a favor**: vale anotar e, se for o caso, prosseguir com cautela. Mas a regra de referência continua sendo a de **3 a cada 20**, porque uma queda menor ainda pode ser sorte.

**Isto não é uma regra fechada: quem decide se o par passa é o pesquisador,** que anota o motivo. O corte de 3 a cada 20 marca o que, com tão poucas respostas (20 por passo), se distingue de sorte, e não o que é importante. Uma queda de 1 em 20 pode ser sorte; uma queda equivalente em 1000 execuções (50 a menos) já é confiável. Se a memória se paga, quem diz é o `e_min` ([passo 1](passo-1-ficha.md#eficácia-mínima-e_min-o-teste-de-viabilidade)), não o replay. A tabela do que cada corte deixa passar está na [metodologia](metodologia.md#a-regra-de-referência-do-sem-sinal).

**O erro que não volta nem sem memória** (por exemplo 0 em 20 sem memória) **não é "sem sinal"**: é uma discordância entre replay e execução real, e se investiga antes de decidir (abaixo).

**Se replay e execução discordarem** (um diz que o erro volta, o outro que não), investiga-se antes de gastar. Suspeitos usuais: o erro depende de algo que o contexto congelado não tem (estado de ferramenta, passos anteriores); o erro acontece em **outro passo** na execução real; ou o agente erra o passo mas se recupera depois.

## O que sai

| Saída | Conteúdo |
|---|---|
| resposta | o erro existe no agente de hoje: sim ou não |
| taxa de reprodução | a primeira estimativa (ou o teto, se zero erros) |
| conferências | o [classificador](passo-3-classificador.md) reconhece o erro no trace novo; replay e execução contam a mesma história |
| desfecho do par | **segue**, **adiado** ou **não testável hoje** |

**Quando não aparece erro,** antes de fechar confere-se que a sonda não falhou: as execuções terminaram? chegaram ao ponto onde o erro aconteceria? Se não, **refaz-se a sonda**; se sim, **não testável hoje** (a memória fica monitorada, não julgada).

## Em aberto ⚠️

([roadmap](roadmap.md#passo-4--sonda))

- escrever o script do replay e o detector do erro no código (um por unidade), com testes; depende do trace completo e do classificador do [passo 3](passo-3-classificador.md);
- rever o `p_mín` de 10% depois que o tamanho do piloto for definido (passo 5).
