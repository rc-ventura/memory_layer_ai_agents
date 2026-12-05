# Fase 1 — passo 2: montar as entradas

[Checklist](checklist.md) · [Visão geral](visao-geral.md) · [Metodologia](metodologia.md) · [Roadmap](roadmap.md)

*Com o que o agente vai rodar?* Por que há dois conjuntos: [gatilho e sorteado](visao-geral.md#L38).

**Passo 1 — montar os conjuntos de inputs.**
*Por quê:* o experimento precisa decidir quais inputs vai rodar — e existem dois tipos de conjunto com funções diferentes. O **gatilho** reúne inputs recuperados das execuções que já erraram: é onde a memória tem o que fazer, e só nele dá para medir eficácia no erro raro. O **sorteado** é uma amostra aleatória dos inputs reais de produção: é a população que paga `c` em toda execução, e é dela que saem o `π` e o custo líquido de verdade.
*Como:* a frequência do erro decide se um conjunto resolve ou se precisam dois **em paralelo**. Erro **frequente** (*exemplo:* um agente com o erro em ~35% das execuções): o sorteado sozinho já vem cheio de erros — o mesmo conjunto mede eficácia e custo. Erro **raro** (*exemplo:* ~2%): o sorteado só colheria ~2 erros a cada 100 execuções — então rodam **dois conjuntos de uma vez**: no **gatilho** se mede a eficácia (único lugar com erro suficiente); no **sorteado** se medem o `π` e o custo — a população inteira que vai pagar `c` a cada execução (no gatilho não dá para medir `π` — todo mundo ali já errou uma vez, então a taxa que sai é a de **reincidência**, o `p` de novo; e o custo mediria só inputs problemáticos, não o fluxo real).
*Sai:* os conjuntos fechados (com hash), distintos dos usados no piloto.

**Inputs por estágio (referência rápida):** estágio 0 usa só **gatilho**; estágio 1 usa **os dois** (sorteado para `π`, gatilho para `p`, repetições nos dois para `ρ`); estágio 2 depende do erro — frequente usa sorteado para as duas medidas, raro usa gatilho (eficácia) + sorteado (`π` e custo).
