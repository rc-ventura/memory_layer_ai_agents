# Fase 1 — passo 8: medir

[Checklist](checklist.md) · [Visão geral](visao-geral.md) · [Metodologia](metodologia.md) · [Roadmap](roadmap.md)

> **A estatística segue o Miller (2024)** (decidido em 21/12/2026; [metodologia](metodologia.md#a-estatística-pelo-miller), [fichamento](../../literature/miller-2411.00640.md)). A análise usa todas as execuções: as do piloto e as do resto.

**Medir a eficácia.**
*Por quê:* responde a pergunta 1.
*Como:* cada entrada vira a **média das suas 5 execuções** em cada braço (uma fração, não um sim/não). A comparação é **pareada**: para cada entrada, a diferença entre braços (sem memória − com memória); a estimativa é a média dessas diferenças, e o erro-padrão se calcula **sobre as entradas** pelo TCL (Miller, Eq. 7), nunca sobre as execuções empilhadas (Miller, p. 5). Como o score de cada entrada é uma fração, não se usa a fórmula de Bernoulli `p(1−p)/n` (Miller, p. 3). A eficácia sai da diferença: `1 − taxa_com ÷ taxa_sem`, com intervalo.
*Sai:* a redução estimada, com incerteza.

**Testar significância e especificidade.**
*Por quê:* "o erro caiu" precisa provar duas coisas ao mesmo tempo: que a queda não é sorte (vs. sem memória) e que veio do conteúdo da lição, não de um prompt maior (vs. placebo). Se uma das duas falha, "a memória mitiga" não se sustenta.
*Como:* duas comparações pareadas, e a afirmação só vale se **as duas** passam — o `p` do par é o maior dos dois (interseção-união; não vem do Miller, [metodologia](metodologia.md#múltiplos-testes-estrutura-do-veredito)). Com um agente só, o limite de 5% não se divide entre pares; a divisão (Holm) volta quando os pares de erro raro voltarem.
*Sai:* "redução real e específica" ou não.

**Conferência sem o piloto** (decidido em 21/12/2026).
*Por quê:* as 20 entradas do piloto contam no resultado; um revisor pode perguntar se elas puxaram o resultado.
*Como:* roda-se o mesmo script de análise uma segunda vez, no mesmo arquivo de resultados, sem as 20 entradas do piloto. Nenhuma execução do agente roda de novo. Compara-se a **queda e o intervalo** das duas análises, não o p-valor: a conferência tem menos entradas (com a taxa de 35%, 55 de 75), e o intervalo mais largo é esperado. *Exemplo inventado:* principal, 75 entradas, queda de 30% (12% a 48%); conferência, 55 entradas, 28% (7% a 49%): o piloto não puxou o resultado.
*Sai:* a conferência ao lado da principal no relatório. **O veredito é sempre da análise com todas as entradas**; se as duas divergirem muito, isso se diz no relatório como alerta, sem mudar o veredito. Considerados e descartados: não fazer a conferência (a resposta ao revisor ficaria só na simulação) e exigir que as duas deem significativo (a conferência tem menos entradas, e isso desfaria, na prática, o reaproveitamento do piloto).

**Medir o custo líquido.**
*Por quê:* responde a pergunta 2 — e confere a previsão do `e_min`.
*Como:* `com − sem` = o que se paga de fato; `com − placebo` = a economia dos passos poupados; `placebo − sem` ≈ `c`, o cheque do placebo. Para a **média**, diferença pareada por entrada com erro-padrão pelo TCL, como na eficácia; para a **mediana e o p90**, bootstrap que re-sorteia entradas (o Miller aceita o bootstrap só para estimador complicado, p. 3).
*Sai:* o custo real por execução — o número que a decisão de produção vai usar.

**Conferir as guardas.**
*Por quê:* a eficácia pode mentir de três jeitos: o erro **migrou** para um padrão que a regra não reconhece (a memória deslocou, não curou); a memória **criou outro problema** (outros erros subiram, ou a resposta final piorou — o agente evitou a situação do erro e entregou trabalho pior); ou o efeito só existe **numa parte** dos inputs.
*Como:* cinco conferências — (1) a **migração na unidade** (erros da unidade fora do padrão-alvo) não cresceu no braço com memória; (2) a taxa de **qualquer outro erro** não subiu; (3) a redução **se repete** nas duas metades dos inputs; (4) a taxa **por oportunidade** confere — se a memória faz o agente falhar antes de chegar ao ponto do erro, isso é piora, não cura; (5) **leitura de execuções** — uma execução inteira de cada braço é lida para pegar o que nenhuma regra prevê, e uma amostra das respostas finais é avaliada **cega ao braço**, com o avaliador recebendo só a resposta e os passos, nunca o prompt com o texto injetado (decidido em 22/12/2026): mede se a qualidade não piorou, a guarda de dano pré-registrada.
*No JoogleAnalytics:* o erro do `json` (a outra memória, que vai junto) entra aqui como medida informativa, sem veredito próprio (decidido em 21/12/2026).
*Sai:* deslocamento, dano ou fragilidade sinalizados — ou via limpa para o julgamento.

**Como reportar (Miller, p. 3 e Tabela 5, p. 8):** toda média com o **erro-padrão entre parênteses** e o **`n` de entradas** ao lado — *exemplo inventado:* taxa sem memória 0,31 (0,04), `n` = 20. Cada comparação pareada numa tabela com **diferença, erro-padrão, intervalo de 95% e a correlação** entre os braços.
