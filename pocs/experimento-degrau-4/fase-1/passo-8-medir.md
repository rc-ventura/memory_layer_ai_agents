# Fase 1 — passo 8: medir

[Checklist](checklist.md) · [Visão geral](visao-geral.md) · [Metodologia](metodologia.md) · [Roadmap](roadmap.md)

**Passo 4 — medir a eficácia.**
*Por quê:* responde a pergunta 1.
*Como:* taxa de erro por braço; a comparação é **pareada** — o que entra na estatística é a diferença entre braços dentro de cada input, não a média solta (é isso que dá poder ao teste). Eficácia = `1 − taxa_com ÷ taxa_sem`, com intervalo.
*Sai:* a redução estimada, com incerteza.

**Passo 5 — testar significância e especificidade.**
*Por quê:* "o erro caiu" precisa provar duas coisas ao mesmo tempo: que a queda não é sorte (vs. sem memória) e que veio do conteúdo da lição, não de um prompt maior (vs. placebo). Se uma das duas falha, "a memória mitiga" não se sustenta.
*Como:* duas comparações por par, e a afirmação só vale se **as duas** passam — o `p` do par é o maior dos dois; entre os pares que chegarem ao confirmatório, o α de 5% é repartido (o menor `p` enfrenta 5% ÷ número de pares; por exemplo, com três pares: 1,7% / 2,5% / 5%, parando na primeira falha). *Os nomes e o porquê dessa contabilidade — interseção-união, Holm — ficam na [metodologia](metodologia.md#L139), não aqui.*
*Sai:* para cada par, "redução real e específica" ou não.

**Passo 6 — medir o custo líquido.**
*Por quê:* responde a pergunta 2 — e confere a previsão do `e_min`.
*Como:* `com − sem` = o que se paga de fato; `com − placebo` = a economia dos passos poupados; média, mediana, p90, intervalo por bootstrap (→ [metodologia](metodologia.md#L16), a escrever).
*Sai:* o custo real por execução — o número que a decisão de produção vai usar.

**Passo 7 — conferir as guardas.**
*Por quê:* a eficácia pode mentir de três jeitos: o erro **migrou** para um padrão que a regra não reconhece (a memória deslocou, não curou); a memória **criou outro problema** (outros erros subiram, ou a resposta final piorou — o agente evitou a situação do erro e entregou trabalho pior); ou o efeito só existe **numa parte** dos inputs.
*Como:* cinco conferências — (1) a **migração na unidade** (erros da unidade fora do padrão-alvo) não cresceu no braço com memória; (2) a taxa de **qualquer outro erro** não subiu; (3) a redução **se repete** nas duas metades dos inputs; (4) a taxa **por oportunidade** confere — se a memória faz o agente falhar antes de chegar ao ponto do erro, isso é piora, não cura; (5) **leitura de execuções** — uma execução inteira de cada braço é lida para pegar o que nenhuma regra prevê, e uma amostra das respostas finais é avaliada **cega ao braço** (o avaliador não sabe se tinha memória): mede se a qualidade não piorou, a guarda de dano pré-registrada.
*Sai:* deslocamento, dano ou fragilidade sinalizados — ou via limpa para o julgamento.
