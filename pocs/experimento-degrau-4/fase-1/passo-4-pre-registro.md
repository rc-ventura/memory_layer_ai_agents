# Fase 1 — passo 4: pré-registro (as regras, antes do piloto)

[Checklist](checklist.md) · [Visão geral](visao-geral.md) · [Metodologia](metodologia.md) · [Roadmap](roadmap.md)

> **Desde 21/12/2026.** Este passo era a sonda, retirada nessa data (para onde foi cada peça: [roadmap](roadmap.md#a-sonda-retirada-em-21122026)). O pré-registro passou a ter dois momentos: **as regras, aqui, antes do piloto**, e **o tamanho, no [passo 6](passo-6-tamanho.md), depois dele**.

**Por que antes do piloto:** o piloto é a primeira parte do experimento e as execuções dele contam no resultado ([passo 5](passo-5-piloto.md)). Uma regra escrita depois de ver o piloto poderia ser escolhida para dar o veredito; por isso tudo o que o piloto não precisa medir congela antes dele.

**Pronto quando:** o documento está aprovado, com hash, antes da primeira execução do piloto.

## O que congela aqui (por hash)

```
hipótese e teste       → memória < sem memória e memória < placebo, pareados por entrada (Miller, Eq. 7);
                         o p do par é o maior dos dois (interseção-união)
erro principal         → no JoogleAnalytics, o do pandas; o do json é só informativo
efeito da Eq. 9        → uma queda de 1/4 da taxa sem memória (δ = π/4): acima do e_min mais caro (22%, com π = 35%;
                         com 13% a faixa sobe e o argumento está em revisão, ver o roadmap)
reserva da queda       → se a conta para 1/4 não couber no orçamento, mira-se 1/3 (δ = π/3); depende só
                         da taxa sem memória e do orçamento, nunca do efeito visto no piloto
se nem 1/3 couber      → roda-se o teto de 1.000 mesmo assim, declarando antes a menor queda visível com ele
                         (Eq. 10, só com a taxa sem memória e o ruído do piloto)
orçamento              → no máximo 1.000 execuções no experimento inteiro, somando os 3 braços (o piloto conta)
desenho                → fixo, uma olhada só no fim; inconclusivo = resposta final para o par (com o teto,
                         um experimento novo do mesmo tamanho teria a mesma limitação)
confiança              → 5% de sinal à toa, 80% de poder (um agente só: sem divisão entre pares)
piloto                 → 20 entradas × 5 repetições × 3 braços, entradas sorteadas, na ordem da reserva
regras do piloto       → o piloto não decide nada pelo efeito; o recálculo usa só o ruído e a taxa sem memória;
                         o total nunca abaixo de 20; zero erros sem memória = "não testável hoje"
script do piloto       → imprime só a taxa sem memória, o ruído (separado por comparação) e o custo;
                         os resultados por braço ficam fechados até o passo 8
conferência            → a análise roda também sem as 20 entradas do piloto; o veredito é da que tem todas
classificador          → ~30 "errou"; das "não errou", todas com outra mensagem de erro (teto a fixar) + ~10 limpas;
                         dos três braços juntos, dois agentes de leitura cegos (só os passos do agente, sem o prompt),
                         o pesquisador nas discordâncias; sensibilidade e precisão ≥ 90%, senão corrige e refaz
textos                 → memória, placebo, formato da injeção
lista de entradas      → a ordem sorteada da reserva de entradas, com hash
reporte                → média (erro-padrão) e n; comparações com diferença, erro-padrão, intervalo e correlação
```

⚠️ Ainda a decidir antes deste passo fechar: o limite da fração de entradas que pioram, e a leitura de Berger e Hsu (1996) ([roadmap](roadmap.md#passo-4--pré-registro-antes-do-piloto)).
