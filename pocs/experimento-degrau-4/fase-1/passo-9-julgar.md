# Fase 1 — passo 9: julgar e alcance da conclusão

[Checklist](checklist.md) · [Visão geral](visao-geral.md) · [Metodologia](metodologia.md) · [Roadmap](roadmap.md)

**Passo 8 — julgar.**
*Como:* eficácia estimada contra o `e_min` do pré-registro + custo medido contra a previsão + guardas:

| Desfecho | Critério |
|---|---|
| **mitiga e compensa** | redução real (passo 5) + estimada > `e_min` + custo líquido confirma + guardas limpas |
| **mitiga, compensação incerta** | redução real e estimada > `e_min`, mas o IC inclui valores abaixo dele |
| **mitiga, mas não compensa** | erro cai, mas `e_min` era alto demais (erro raro / memória cara) |
| **não mitiga** | IC da redução **exclui** `e_min` |
| **piora** | erro sobe, ou cresce migração/outro erro |
| **não testável hoje** | erro não apareceu no braço sem memória do piloto — memória não foi julgada |
| **inconclusivo** | IC ainda inclui efeitos acima de `e_min` — amostra insuficiente, repetir com mais inputs |

*Sai:* **um desfecho por par**, válido só para aquele agente, modelo, versão de prompt e família de inputs (§11).

**Proposta a discutir (não está no doc):** rodar em **duas levas** — primeiro os passos 1–5 ("mitiga?"), e a medida completa de custo só se houver mitigação. Sem mitigação, a pergunta do custo morre junto e o sorteado inteiro é poupado.

## 11. O escopo do que se conclui

Cada desfecho vale para **aquele agente, aquele modelo, aquela versão do prompt e aquela família de inputs** — nada mais. O experimento de agora roda **um agente só, o JoogleAnalytics** (decidido em 21/12/2026), com as duas memórias juntas: o resultado vale para o par de memórias, não para cada uma sozinha. Nada se conclui sobre outros agentes ou outros modelos. E se o efeito da memória mudar muito de uma entrada para outra (o `ω²` alto, [metodologia](metodologia.md#o-tamanho-do-experimento-pela-eq-9)), o escopo estreita mais: "mitiga" passa a valer só para os tipos de entrada em que ela funciona.
