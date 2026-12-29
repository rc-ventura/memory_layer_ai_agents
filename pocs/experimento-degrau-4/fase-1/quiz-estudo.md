# Fase 1 — quiz de estudo: entender o experimento a fundo

[Checklist](checklist.md) · [Visão geral](visao-geral.md) · [Metodologia](metodologia.md) · [Roadmap](roadmap.md)

**Para que serve.** Material de estudo, não decisão de projeto: dez perguntas, na ordem do experimento, cada uma com a resposta esperada, o erro comum e o lugar onde a coisa está definida. Nada aqui muda o desenho; o que vale é o que está nos passos, na [visão geral](visao-geral.md) e na [metodologia](metodologia.md). Se algum texto daqui divergir deles, o outro vale.

**Como usar.** Leia a pergunta, responda com as suas palavras (em voz alta, como se fosse explicar ao tutor) e só depois abra a resposta esperada. Os números marcados como *exemplo inventado* servem só para a conta; os demais vêm dos documentos linkados.

**Escopo do que se afirma:** um agente (JoogleAnalytics), o erro "pandas sem importar", as duas memórias injetadas juntas (a do `pandas` e a dos imports), entradas sorteadas, três braços. Escrito em 22/12/2026.

---

## Pergunta 1 — O que o experimento responde, e até onde vale

Suponha que o experimento terminou e o resultado foi "a memória mitiga e compensa". O tutor pergunta: "então essa memória funciona?". Qual é a pergunta que o experimento respondeu (ela tem duas partes)? Até onde vale esse "funciona"?

**Resposta esperada.**
- **As duas partes:** (1) a memória, injetada, **reduz o erro**? (2) a redução **paga o custo** de injetá-la, isto é, os tokens que ela economiza superam os que ela gasta (o custo líquido, em tokens)?
- **Os limites do "funciona":** vale para (a) **este agente**; (b) **este erro**; (c) **as duas memórias juntas**, e não cada uma sozinha; (d) **este modelo** e (e) **esta versão do prompt**; (f) **esta forma de entrega e este texto** (outras formas, origens e textos são a fase 2); (g) **a família de entradas e a taxa de hoje**.

**Erro comum.** Parar em "este agente e este erro". Em agosto a taxa do `pandas` no JoogleAnalytics caiu de 49% para 13%; se o modelo ou o prompt mudarem, o resultado precisa ser refeito.

**Onde está.** [visão geral §0](visao-geral.md) · [passo 9, o escopo (§11)](passo-9-julgar.md#11-o-escopo-do-que-se-conclui) · [relatório de volumetria](../04-relatorio-volumetria.md).

---

## Pergunta 2 — Por que três braços (o placebo)

Com só dois braços (sem memória e com memória), a memória baixou o erro de 35% para 20%. O que o braço **placebo** acrescenta? Que conclusão errada ele evita?

**Resposta esperada.**
- O placebo é um texto **verdadeiro**, no mesmo invólucro da memória, com tamanho igual (±10%) e **sem relação com a tarefa**. Não é texto aleatório nem lixo.
- Ele separa **"a lição mitiga"** de **"mexer no prompt mitiga"**: só ter mais texto no prompt já pode mudar o comportamento do modelo.
- *Exemplo inventado:* a memória baixa 35% → 20% (15 pontos), mas o placebo baixa 35% → 28% (7 pontos). Só cerca de 8 pontos são do conteúdo da lição. Sem o placebo, os 15 seriam creditados à lição, e a economia real seria superestimada.
- O veredito exige vencer **os dois** contrastes: memória contra sem memória e memória contra placebo. O placebo contra sem memória é só conferência: a diferença deve dar mais ou menos o custo `c`, o que mostra que o placebo incha o prompt como a memória.

**Erro comum.** Dizer que o placebo "evita a sorte". A **sorte** (o ruído do agente) é tratada pelas repetições, pelo sorteio e pelo erro-padrão. O placebo trata **o efeito de ter texto a mais**.

**Onde está.** [visão geral §3, os braços](visao-geral.md) · [passo 8](passo-8-medir.md).

---

## Pergunta 3 — A unidade, a mesma entrada e o K

Há 66 entradas sorteadas, e cada uma roda 5 vezes em cada braço. (1) Por que a **mesma entrada** roda nos três braços? (2) Por que 5 repetições, e por que 5 execuções da mesma entrada **não** valem como 5 entradas diferentes?

**Resposta esperada.**
- **A unidade estatística é a entrada** (no projeto, "unidade" também é o tipo de erro da memória; aqui é a entrada). O erro-padrão se calcula **sobre as entradas**, e elas precisam ser independentes: entradas quase iguais (retentativas, modelos de texto) valem como uma só.
- **O desenho é pareado:** a mesma entrada nos três braços tira a **dificuldade da entrada** da comparação, porque cada braço enfrenta exatamente as mesmas tarefas. Com entradas diferentes por braço, a variação entre entradas entraria como ruído.
- **O papel do K:** repetir a mesma entrada mede o **ruído do agente** (mesma entrada, resultados diferentes). K precisa ser pelo menos 2 para esse ruído poder ser medido; o Miller pede K "muito maior que 1" (p. 13).
- **Por que repetições não são entradas:** a variância do que medimos é `ω² + σ²/K`. O K só divide o `σ²` (o ruído dentro da entrada). O `ω²` é a variação de uma entrada para outra e **não diminui com o K**. Só mais entradas diferentes mostram como a memória se comporta em outras entradas.
- **Por que 5:** não é um valor ótimo; é um compromisso. O total de execuções quase não muda com o K (com a taxa de 35%: K = 1 pede 1.086 execuções e K = 5 pede 1.125), então baixar o K só troca repetições por entradas diferentes, e as entradas são escassas. Com o teto de 1.000: 66 entradas × 5 × 3 braços = 990.
- Exemplo do Miller (p. 10): com `n = 198`, subir K de 1 para 10 baixa o efeito mínimo detectável de 13,2% para 7,5%. *Os parâmetros desse exemplo são inventados pelo artigo.*

**Erro comum.** Achar que K maior sempre resolve. O `ω²` fica de fora. Também: a Eq. 9 não é "K × N"; ela calcula o `n` dado o K.

**Onde está.** [metodologia, a estatística pelo Miller](metodologia.md#a-estatística-pelo-miller) · [o tamanho pela Eq. 9](metodologia.md#o-tamanho-do-experimento-pela-eq-9) · [passo 2](passo-2-entradas.md) · [fichamento do Miller](../../literature/miller-2411.00640.md).

---

## Pergunta 4 — O custo e o e_min

*Exemplo inventado:* a memória custa `c = 100` tokens por execução; cada erro custa `s = 2.000` tokens; o erro ocorre em `π = 5%` das execuções. O que é o `e_min`? Calcule-o (`c / (π · s)`) e refaça a conta com π = 40%.

**Resposta esperada.**
- O `e_min` é a **eficácia mínima**: quanto do erro a memória precisa cortar para pagar o próprio custo em tokens. Serve de **régua do veredito**.
- Com π = 5%: `100 / (0,05 × 2.000) = 1`, ou seja, **100%**. Nem uma memória perfeita faria mais do que empatar.
- Com π = 40%: `100 / (0,40 × 2.000) = 0,125`, ou seja, **12,5%**. Basta uma queda pequena para compensar.
- Um `e_min` de 100% não torna o experimento "inviável": o experimento pode mostrar que a memória mitiga, e o veredito seria "mitiga, mas não compensa". E "compensa" é só em tokens; a gravidade de um erro para o usuário é outra pergunta.
- **O `e_min` e a menor queda visível são réguas diferentes.** O `e_min` diz quanto a memória precisa cortar para compensar. A menor queda visível diz quanto o experimento consegue detectar com as execuções que tem. Com π = 40%, o `e_min` é 12,5%, mas as 1.000 execuções só enxergam quedas de cerca de 24%: uma memória que corte 15% compensa e passa despercebida.
- O `π` é a taxa **de hoje**, sem memória, e muda (49% em julho, 13% em agosto).
- **O que é de quem:** a fórmula do `e_min` é **derivação nossa** (álgebra do custo); o Miller dá a estatística (Eq. 9, Eq. 10, o erro-padrão), e não fala em `e_min`.

**Erro comum.** Atribuir o `e_min` ao artigo, ou tratá-lo como a queda que o experimento precisa enxergar.

**Onde está.** [visão geral §4, a régua e_min](visao-geral.md) · [metodologia, o custo medido × o previsto](metodologia.md#custo-medido--custo-previsto).

---

## Pergunta 5 — O piloto e por que é cego

Antes do experimento de verdade roda um piloto de 300 execuções (20 entradas × 5 repetições × 3 braços). (1) Que números ele mede, e por que não bastam os da volumetria? (2) Por que o script **esconde** a diferença entre os braços?

**Resposta esperada.**
- **O que mede:** a taxa de erro de **hoje** (π); o **custo real** (`c`, que a diferença entre placebo e sem memória deve dar); o **ruído** (a variação dentro da entrada, `σ²`, e entre entradas, `ω²`), que a Eq. 9 precisa para dar o número de entradas; e confere o **classificador** (sensibilidade e precisão de pelo menos 90%) e o **injetor** (memória e placebo entram de fato no prompt). O `e_min` não é medido no piloto: é recalculado no passo 6 com o `π` e o `c` que ele trouxe.
- **Por que a volumetria não basta:** é velha (a base termina em agosto); não mede ruído (em produção cada entrada rodou uma vez, K = 1); e não é o mesmo instrumento (o experimento roda o agente de hoje, em entradas sorteadas, com o nosso classificador).
- **Por que é cego para o efeito:** as 300 execuções **contam no resultado final** (piloto interno). Se o pesquisador visse quem está ganhando e então decidisse o tamanho ou se vale continuar, a decisão dependeria do resultado e o falso positivo subiria. Na simulação: reaproveitar o piloto sem olhar o efeito deu 5,3% de falso positivo; reaproveitar olhando o efeito, 9,2%. Recalcular só com a variância, sem separar os braços, não infla o erro (Kieser & Friede, 2003).
- **A outra cegueira, a dos leitores:** quem confere o classificador recebe só os passos do agente, sem o prompt, porque o trace guarda o texto injetado e quem o lesse descobriria o braço. É uma proteção diferente, por outro motivo.

**Erro comum.** Dizer que o piloto "mede o `e_min`", ou misturar a cegueira do pesquisador com a dos leitores.

**Onde está.** [passo 5](passo-5-piloto.md) · [metodologia, o piloto interno](metodologia.md#o-piloto-interno) · `contas/reuso_piloto.py`.

---

## Pergunta 6 — O tamanho e o teto de 1.000

O tutor fixou o teto: no máximo 1.000 execuções nos três braços, piloto incluído. Depois do piloto, o que se faz com π = 45%? Com π = 30%? Com π = 15%? E se não houve nenhum erro? No caso de π = 15%, por que se declara a menor queda visível **antes** de rodar o resto?

**Resposta esperada.**
- **Os limiares** (pelo ruído suposto, ρ entre 0,2 e 0,5): a queda de **1/4** cabe se π ≥ cerca de 38%; a **reserva de 1/3** cabe se π ≥ cerca de 25%.
- **π = 45%:** cabe a queda de 1/4.
- **π = 30%:** não cabe 1/4, mas cabe a reserva de 1/3.
- **π = 15%:** nem a reserva cabe. **Roda-se o teto mesmo assim**, declarando antes a menor queda visível (cerca de 40% a 45% com essa taxa, pela Eq. 10).
- **Nenhum erro no piloto:** "não testável hoje". **Ainda não decidido:** se a conferência do classificador (a que procura erros que ele deixou passar) vem antes de declarar "não testável hoje". Os documentos não dizem a ordem. O risco é um classificador cego ser lido como "o agente parou de errar".
- **A troca entre os planos depende só de π e do orçamento,** nunca do efeito visto no piloto.
- **Por que declarar antes:** declarar fixa **o que um inconclusivo quer dizer** ("se a memória cortasse X% ou mais, teríamos visto"). Esse X sai só da taxa sem memória e do ruído, sem saber quem está ganhando. Declarado depois, poderia ser ajustado para combinar com o resultado.
- **Menor queda visível** (Eq. 10, ruído suposto): 40% → cerca de 24%; 35% → 26%; 25% → 33%; 20% → 38%; 13% → 49%.

**Erro comum.** Achar que o 25% é o limiar de significância. **Não é:** é a queda para a qual o experimento foi **dimensionado** (80% de chance de enxergá-la, se existir). O que decide o veredito é o intervalo de 95%. Também: rodar o teto não significa que o resultado será inconclusivo; só será inconclusivo se a queda real for menor do que a visível.

**Onde está.** [metodologia, o tamanho pela Eq. 9 e o orçamento](metodologia.md#o-tamanho-do-experimento-pela-eq-9) · [passo 5, o tamanho sai no fim do piloto](passo-5-piloto.md#o-tamanho-do-experimento-sai-no-fim-do-piloto) · [passo 6](passo-6-tamanho.md).

---

## Pergunta 7 — O classificador: sensibilidade e precisão

Defina **sensibilidade** e **precisão** com exemplos deste experimento. Entre 260 execuções marcadas "não errou", 4 erraram de verdade. Sorteando 30 para conferir, o que provavelmente acontece? Por que se conferem as que tiveram **outra mensagem de erro**?

**Resposta esperada.**

| | Pergunta | O erro que pega | Exemplo |
|---|---|---|---|
| **Precisão** | Das marcadas "errou", quantas erraram de verdade? | **falso positivo** (acusa um erro que não existe) | 30 marcadas, os leitores confirmam 28: 28/30 ≈ 93% |
| **Sensibilidade** | Dos erros que existem, quantos ele pegou? | **falso negativo** (o erro existe e ele não vê) | 50 pegos e 4 perdidos: 50/54 ≈ 93% |

- **A amostra de 30:** a chance de **não pegar nenhum** dos 4 perdidos é de cerca de **61%**. Em mais da metade das vezes a sensibilidade sairia 100% sem merecer.
- Simulação: com sensibilidade verdadeira de 95%, a amostra aleatória passa no 90% em 78% das vezes; com 90%, em 61%; com 80%, em 38%; com 70%, ainda em 24%.
- **A saída:** um erro perdido deixa rastro: alguma mensagem de erro na execução (a "fumaça"). Conferem-se **todas** as "não errou" **com outra mensagem de erro**, com um teto, mais cerca de 10 das que rodaram limpas; cada grupo pesa na conta pelo seu tamanho. As "errou" entram com cerca de 30.
- Os leitores (dois agentes cegos, só com os passos do agente) e o pesquisador nas discordâncias; o mínimo é 90% nas duas medidas, senão corrige-se o classificador e refaz-se.

**Erro comum.** Trocar as duas definições. O falso positivo é problema de precisão; a sensibilidade só olha os erros que passaram.

**Onde está.** [passo 3](passo-3-classificador.md) · [passo 5, a conferência do classificador](passo-5-piloto.md).

---

## Pergunta 8 — O julgamento

O `e_min` congelado é 20%. Dê o veredito de cada caso: **(a)** vence os dois controles; eficácia estimada 35%, intervalo de 28% a 42%; custo líquido e guardas limpos. **(b)** vence os dois controles; 30%, intervalo de 12% a 48%. **(c)** intervalo de 0% a 10%. **(d)** vence os dois controles com eficácia alta, mas no braço com memória o agente passa a esquecer o `numpy` no lugar do `pandas`. *(Exemplos inventados.)*

**Resposta esperada.**
- **(a) mitiga e compensa:** vence os dois controles, a estimativa e o intervalo **inteiro** ficam acima do `e_min`, o custo líquido confirma e as guardas estão limpas.
- **(b) mitiga, compensação incerta:** a redução é real e a estimativa passa do `e_min`, mas o intervalo desce abaixo dele (12% < 20%).
- **(c) não mitiga:** o intervalo inteiro fica abaixo do `e_min`. Não quer dizer efeito zero: pode haver uma queda pequena, pequena demais para pagar a memória.
- **(d) piora:** o erro só mudou de forma (**migração**). A guarda existe para não chamar isso de vitória. O limite de quanta piora conta ainda está em aberto.
- Os outros: **mitiga, mas não compensa** (o erro cai, mas o `e_min` era alto demais); **inconclusivo** (o intervalo ainda inclui efeitos acima do `e_min`: a amostra não basta); **não testável hoje** (o erro não apareceu no braço sem memória do piloto).

**Erro comum.** Confundir "compensação incerta" com "inconclusivo". Na primeira a redução está provada; no inconclusivo, nem isso.

**Onde está.** [passo 9](passo-9-julgar.md) · [passo 8](passo-8-medir.md).

---

## Pergunta 9 — O inconclusivo com o teto

O piloto deu π = 15%; rodou-se o teto de 1.000 com a menor queda visível declarada (44%); o resultado foi **inconclusivo**. O tutor diz: "roda mais 500 e vê se fecha". Por que não? O que o relatório diz?

**Resposta esperada.**
- **Por que não:** (1) estoura o **teto** definido pelo tutor; (2) olhar o resultado e continuar porque não deu é o mesmo vício de "parar no primeiro erro": com duas olhadas a 5% cada, o sinal à toa total sobe para **8,3%** (`contas/duas_olhadas.py`); (3) um experimento novo do mesmo tamanho teria a mesma limitação e, sem somar, daria inconclusivo de novo.
- **O que o relatório diz:** o inconclusivo é **a resposta final para o par**, e ele **informa**: "com 1.000 execuções e a taxa de hoje, não dá para afirmar quedas menores que 44%" e "se houver redução, ela é menor que Y". Se a memória cortasse 44% ou mais, teríamos visto, e não vimos. Uma queda menor pode existir, e até compensar, sem ser visível com este tamanho.
- Testar **outra unidade** depois é outra pergunta, não uma segunda tentativa deste par.

**Erro comum.** Dizer só "inconclusivo", sem a declaração do que os dados permitem e excluem.

**Onde está.** [passo 9, se der inconclusivo](passo-9-julgar.md) · [roadmap, decidido em 22/12](roadmap.md#decidido).

---

## Pergunta 10 — A síntese para o tutor

Em até 8 frases: a pergunta; os três braços e o placebo; a unidade e a mesma entrada; o `e_min`; o piloto e a cegueira; o tamanho e o teto; o julgamento; o alcance.

**Resposta esperada** (uma versão possível):

1. O experimento pergunta se uma lição minerada, injetada no agente, reduz um erro específico e se essa redução paga o custo de injetá-la.
2. Há três braços sobre as mesmas entradas: sem memória, placebo (um texto verdadeiro do mesmo tamanho, sem relação com a tarefa) e com memória. O placebo separa o efeito da lição do efeito de mexer no prompt, e a memória precisa vencer os dois.
3. A unidade estatística é a entrada, e a mesma entrada roda nos três braços para que a dificuldade dela saia da comparação. Cada entrada roda 5 vezes para medir o ruído do agente.
4. O `e_min` é a eficácia mínima para a memória se pagar, `c / (π · s)`. É nossa conta e funciona como régua do veredito.
5. Um piloto de 300 execuções mede a taxa de erro de hoje, o ruído e o custo, e confere o classificador. Ele é cego para o efeito, para que ninguém dimensione o experimento depois de ver quem está ganhando.
6. O tutor fixou o teto de 1.000 execuções, que dá cerca de 66 entradas. Se a taxa de hoje não deixar enxergar a queda de 1/4 nem a de 1/3, roda-se o teto assim mesmo, declarando antes a menor queda visível.
7. O veredito compara o intervalo de 95% da eficácia com o `e_min` e confere o custo líquido em tokens e as guardas: mitiga e compensa, compensação incerta, mitiga mas não compensa, não mitiga, piora, inconclusivo ou não testável hoje.
8. O resultado vale para o JoogleAnalytics, com as duas memórias juntas, com este modelo, esta versão do prompt, esta forma de entrega e as entradas de hoje, e não se estende a outros agentes nem a outros erros.

**Onde está.** [visão geral](visao-geral.md) · [passo a passo no draw.io](../../../docs/sources/draw.io/fase1_passo_a_passo.drawio).

---

## Pergunta 11 — A piora (ainda não decidida)

O custo líquido já desconta os tokens de erros novos, porque soma os tokens de **todas** as chamadas de cada execução. Então, para que serve a guarda de piora? E quanta piora conta como "piora"?

**O que se sabe.** O custo líquido não olha o tipo de erro; a guarda existe para o que os tokens não veem: (i) **a gravidade** (um erro novo pode custar poucos tokens e estragar a resposta ao usuário); (ii) **a causa** (a migração do `pandas` para o `numpy` pode dizer que a lição ensinou errado: o problema real é "esquecer imports" em geral); (iii) **as entradas escondidas na média** (a memória pode ajudar 50 entradas e atrapalhar 10 de um tipo).

**O que não está decidido.** O limite da fração de entradas que pioram, e a régua que separa piora real de sorte (com K = 5, uma entrada que passa de 1 para 2 erros em 5 pode ser só ruído). Está em aberto no [roadmap](roadmap.md#passo-4--pré-registro-antes-do-piloto). **Não há resposta esperada** até esta decisão ser tomada.

---

## As cinco confusões mais comuns

| Duas ideias parecidas | A diferença |
|---|---|
| **Sorte × efeito do placebo** | Sorte é ruído (tratado pelas repetições e pela estatística). O placebo trata o efeito de ter texto a mais no prompt. |
| **Sensibilidade × precisão** | Sensibilidade: dos erros que existem, quantos o classificador pegou. Precisão: dos que ele marcou, quantos eram erro. |
| **Eq. 9 × Eq. 10** | A Eq. 9 calcula quantas entradas; a Eq. 10, a inversa, calcula a menor queda visível com o `n` fixo. |
| **O 25% × a significância** | O 25% é a queda para a qual o experimento foi dimensionado. O veredito sai do intervalo de 95% contra o `e_min`. |
| **O que é do artigo × o que é nosso** | A estatística (Eq. 9, Eq. 10, o erro-padrão) é do Miller; o `e_min`, a conta do custo e as escolhas do desenho são nossos. |
