# Fase 1 — passo 5: piloto

[Checklist](checklist.md) · [Visão geral](visao-geral.md) · [Metodologia](metodologia.md) · [Roadmap](roadmap.md)

> **Reescrito em 21/12/2026.** Sem a sonda, o piloto é a **primeira parte do próprio experimento**: roda os **três braços** (sem memória, placebo, com memória) e as execuções dele **contam no resultado final** (piloto interno). Decisões de 21/12 no [roadmap](roadmap.md#decidido).

## 9. Estágio 1 — o piloto (a primeira parte do experimento)

**A premissa de tudo:** antes do piloto só temos números **históricos** (a volumetria, §7). Desde então o modelo pode ter trocado e o prompt pode ter mudado — *exemplo, unidade sandbox:* num agente, um erro caiu de 49% para 13% de um mês para o outro ([relatório da volumetria](../04-relatorio-volumetria.md)). Então **nenhum número histórico entra na régua do veredito**: eles escolheram *onde olhar*, mas o experimento é dimensionado com o agente **de hoje**. O piloto é essa medição.

**O que o piloto é (decidido em 21/12/2026):**

- **três braços**, nas **mesmas entradas**: sem memória, placebo e com memória. O braço com memória é preciso porque a conta do tamanho (Eq. 9 do Miller, [metodologia](metodologia.md#o-tamanho-do-experimento-pela-eq-9)) pede o quanto o efeito da memória muda de uma entrada para outra, e isso só aparece rodando os dois braços nas mesmas entradas;
- **entradas sorteadas** da produção ([passo 2](passo-2-entradas.md)): no experimento de agora, o JoogleAnalytics, não se usa gatilho;
- **tamanho fixo, decidido antes de rodar:** **20 entradas diferentes × 5 repetições = 100 execuções por braço, 300 no total**;
- **as execuções contam no experimento final** (piloto interno, Wittes & Brittain 1990): no fim do piloto calcula-se quantas entradas o experimento precisa no total, e rodam-se só as que faltam.

### De onde vêm o 20 e o 5

A fórmula é do Miller; os números saem dela com hipóteses nossas. O Miller **não** dá o tamanho de um piloto.

- **5 repetições (`K`).** O Miller pede que os dados que estimam as variâncias tenham `K` "muito maior que 1" (apêndice C, p. 13–14), sem dar número; com `K` = 1 não dá para separar a oscilação dentro da entrada da diferença entre entradas (ele divide por `K − 1`). O 5 é escolha nossa, dentro desse pedido.
- **100 execuções por braço.** Foi escolhido como o tamanho do experimento inteiro no melhor caso, quando o efeito a enxergar era "cortar pela metade" (com o erro em 35%, ~19 entradas × 5 = ~95 por braço). Como o piloto conta no final, ele não deve passar do menor final possível. Com a queda de 1/4 decidida depois, no mesmo dia, o final fica maior (~373 por braço com 35%; [metodologia](metodologia.md#o-tamanho-do-experimento-pela-eq-9)), e o piloto continua abaixo de qualquer final: é a primeira parte dele.
- **20 entradas.** É a divisão: 100 ÷ 5.

### O tamanho do experimento sai no fim do piloto

| Quando | O que acontece |
|---|---|
| **1. piloto** | 20 entradas × 5 repetições × 3 braços |
| **2. fim do piloto** | com o ruído medido, a Eq. 9 dá **quantas entradas o experimento precisa no total**; o número é congelado no [passo 6](passo-6-tamanho.md) |
| **3. o resto** | rodam-se as entradas que faltam, com as mesmas 5 repetições nos 3 braços; a análise final usa todas, as do piloto e as novas |

*Exemplos (queda de 1/4, ruído suposto):* com o erro em 35%, a conta dá ~75 entradas → faltam 55; com 13%, dá ~257 → faltam 237, e se isso não couber no orçamento entra a reserva de 1/3 (~144 entradas).

**As regras do piloto interno (decididas em 21/12/2026), para o tamanho não virar escolha a dedo:**

1. **O piloto não decide se o par segue olhando se a memória funcionou.** Só pode barrar o par por não haver erro no braço sem memória (abaixo). Seguir só com os pares que "mostraram queda" no piloto quase dobra o sinal à toa (simulação: de 5% para 9%; [`contas/reuso_piloto.py`](../contas/reuso_piloto.py));
2. **o recálculo usa só o ruído e a taxa sem memória** medidos no piloto; o efeito continua sendo a queda de 1/4 escolhida antes (ou 1/3, pela reserva, se não couber no orçamento), nunca o efeito visto no piloto;
3. **o total nunca fica abaixo** das 20 entradas do piloto.

⚠️ **Falta decidir como garantir a regra 1 na prática** (proposta: o script do piloto imprime só o ruído e a taxa sem memória, e não a diferença entre os braços; [roadmap](roadmap.md#passo-4--pré-registro-antes-do-piloto)).

### O que o piloto mede

**1 — a taxa de erro de hoje (`π`), no braço sem memória.**
*Por quê:* é dela que depende o `e_min`, a eficácia mínima para a memória se pagar (`e_min = c ÷ (π·s)`, §4), e é ela que dá o efeito da Eq. 9 (1/4 de `π`). Como `π` está no denominador do `e_min`, **se o erro hoje é metade do histórico, o `e_min` dobra**.
*Como:* nas 20 entradas × 5 repetições do braço sem memória. Cada entrada vira a média das suas 5 execuções, e o erro-padrão se calcula **sobre as 20 entradas**, não sobre as 100 execuções empilhadas (Miller, p. 5; [metodologia](metodologia.md#a-estatística-pelo-miller)). Reporta-se a média com o erro-padrão entre parênteses e o `n` ao lado.
*Se não houver nenhum erro:* o par fica **"não testável hoje"** (a função da sonda retirada; [roadmap](roadmap.md#a-sonda-retirada-em-21122026)). Se houver erros mas a conta do total não couber no orçamento, quem decide é o pesquisador ([passo 6](passo-6-tamanho.md)).

**2 — o ruído, e daí o tamanho do experimento.**
*Por quê:* a Eq. 9 pede três números que ninguém tem antes de rodar: o quanto a mesma entrada oscila em cada braço (`σ²`, sem e com memória) e o quanto o efeito da memória muda de uma entrada para outra (`ω²`).
*Como:* com as 5 repetições de cada entrada nos braços sem memória e com memória (apêndice C do Miller; a conta está na [metodologia](metodologia.md#o-tamanho-do-experimento-pela-eq-9)). O mesmo para a comparação memória × placebo.
*Resultado:* o número total de entradas, congelado no pré-registro.

**3 — o custo: o da execução e o do passo que errou (o `s` de hoje).**
*Por quê:* o custo da execução alimenta o orçamento e é a referência do custo líquido. O `s` de hoje entra no `e_min` — pela P1, nenhum número histórico entra na régua, e o custo de um passo também muda quando mudam o modelo ou o prompt. Como o `s` está no denominador do `e_min`, errar nele desloca a régua na mesma proporção.
*Como:* tokens (entrada+saída) e segundos de cada execução do piloto → média, mediana, p90; e a **taxa de falhas de infraestrutura** — execuções que morrem por motivo que não é do agente —, que diz quantas execuções a mais prever para reposição, fora da nota. O **`s` de hoje** sai das execuções **sem memória** que tiveram o erro-alvo: lê-se no trace os tokens do passo em que o erro aconteceu — a mesma conta do `volumetria_custo_passo.py`, agora sobre o trace novo — e resume-se em mediana e p90. O `s` da volumetria vira **conferência**: se os dois saem parecidos, ótimo; se divergem muito, é achado.
*A regra dos dois `s`:* o `e_min` é calculado **com os dois** — o histórico e o de hoje. Se a conclusão sobre o par é a mesma nos dois casos, o `s` não importa. Se muda, vale o de hoje. **No pré-registro congela-se um número só: o `e_min` com o `s` de hoje** (coerente com a P1); o do `s` histórico vai ao lado, só como referência. **O `s` que entra no `e_min` é a mediana**, a mesma estatística do `s` histórico: é estável com poucos erros e, quando a cauda é longa, subestima a economia — a régua sai mais exigente, o erro fica do lado conservador. A média, que é a conta da soma, fica no custo líquido do [passo 8](passo-8-medir.md).

**4 — validar o classificador (o instrumento de medida).**
*Por quê:* quem decide, em cada execução, se o erro aconteceu não é uma pessoa — é uma **regra determinística**, a mesma da mineração da unidade, sem LLM. Esse rótulo é **toda** a medida do experimento. E a regra foi escrita para o trace histórico; se ela lê errado o agente de hoje, todos os números que vêm depois carregam o vício. Então antes de confiar nela, mede-se **o próprio instrumento**.
*Como:* (1) o classificador etiqueta as execuções do piloto; (2) sorteia-se uma amostra **estratificada pelo rótulo que ele deu** — ~30 que ele marcou "errou" + ~30 que ele marcou "não errou"; (3) **dois leitores** — os agentes de leitura do kit de mineração, ou humanos — rotulam essas execuções **sem ver o rótulo do programa nem o braço**, e um **gate humano** julga as discordâncias e confere uma amostra dos acordos; (4) do confronto saem **sensibilidade** (dos erros de verdade, quantos a regra pegou), **precisão** (do que ela marcou, quanto era erro mesmo) e a concordância **entre os leitores** (o kappa → [metodologia](metodologia.md#o-que-este-documento-deve-conter-lista-do-12), a escrever); (5) a regra é corrigida **somente aqui** e congela por hash. Como as execuções do piloto contam no final, **todas** são rotuladas de novo com a versão congelada.
⚠️ Com a taxa de hoje perto dos 13%, os braços sem memória e placebo do piloto dão uns 26 erros, abaixo dos ~30 da amostra ([roadmap](roadmap.md#passo-3--classificador)).

**5 — conferir o injetor.**
O braço com memória roda no piloto, então a conferência sai das próprias execuções: vê-se no trace se o texto chegou ao modelo no lugar e no formato fechados no [passo 0](passo-0-ambiente.md). Isso resolve a pendência de 16/12 (a sonda não conferia o injetor).

## O que precisa estar pronto antes do piloto

Como o piloto já roda os três braços, **a memória, o placebo e o injetor têm de estar prontos antes dele**, e não depois:

- o **formato da injeção** fechado ([passo 0](passo-0-ambiente.md));
- o **placebo** escrito: texto verdadeiro, mesmo tamanho (±10%) do da memória, sem relação com a tarefa, no **mesmo invólucro da memória** — a diferença entre memória e placebo fica só no conteúdo, nunca na forma. O texto é aprovado pelo pesquisador e congelado por hash;
- o **texto da memória**: no JoogleAnalytics, as duas memórias juntas (a do `pandas` e a dos imports), decidido em 21/12/2026 ([passo 1](passo-1-ficha.md#memória-texto-literal));
- o **pré-registro das regras** (hipótese, teste, efeito da Eq. 9 e as regras do piloto interno; [passo 4](passo-4-pre-registro.md)).
