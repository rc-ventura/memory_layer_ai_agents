# Fase 1 — passo 9: julgar e alcance da conclusão

[Checklist](checklist.md) · [Visão geral](visao-geral.md) · [Metodologia](metodologia.md) · [Roadmap](roadmap.md)

**Julgar.**
*Como:* eficácia estimada contra o `e_min` congelado no [passo 6](passo-6-tamanho.md) + custo medido contra a previsão + guardas ([passo 8](passo-8-medir.md)):

| Desfecho | Critério |
|---|---|
| **mitiga e compensa** | redução real (vence os dois controles, passo 8) + estimada > `e_min` + custo líquido confirma + guardas limpas |
| **mitiga, compensação incerta** | redução real e estimada > `e_min`, mas o IC inclui valores abaixo dele |
| **mitiga, mas não compensa** | erro cai, mas `e_min` era alto demais (erro raro / memória cara) |
| **não mitiga** | IC da redução **exclui** `e_min` |
| **piora** | erro sobe, ou cresce migração/outro erro (o limite da fração de entradas que pioram ainda está em aberto, [roadmap](roadmap.md#passo-4--pré-registro-antes-do-piloto)) |
| **não testável hoje** | erro não apareceu no braço sem memória do piloto — memória não foi julgada |
| **inconclusivo** | IC ainda inclui efeitos acima de `e_min` — amostra insuficiente para o efeito que existe |

**Se der inconclusivo (decidido em 21/12/2026):** não se acrescentam entradas a este experimento para testar de novo. Olhar o resultado e decidir continuar porque não deu é o mesmo vício de "parar no primeiro erro": com duas olhadas a 5% cada, o sinal à toa total sobe para 8,3% ([`contas/duas_olhadas.py`](../contas/duas_olhadas.py)). **Com o teto de 1.000 execuções, o inconclusivo é a resposta final para o par** (decidido em 22/12/2026): um experimento novo do mesmo tamanho teria a mesma limitação e, sem somar, daria inconclusivo de novo. O relatório diz o que os dados permitem ("com 1.000 execuções e a taxa de hoje, não dá para afirmar quedas menores que X") e o que o intervalo exclui ("se houver redução, ela é menor que Y"). Testar **outra unidade** depois é outra pergunta, não uma segunda tentativa deste par. O experimento foi dimensionado para enxergar uma queda de 1/4, ou 1/3, ou a menor queda que as 1.000 execuções enxergam, a que tiver sido declarada no [passo 6](passo-6-tamanho.md) ([metodologia](metodologia.md#o-tamanho-do-experimento-pela-eq-9)); uma queda menor pode passar sem ser vista.

*Sai:* **um desfecho por par**, válido só para aquele agente, modelo, versão de prompt e família de inputs (§11).

**Proposta a discutir (não está no doc):** rodar em **duas levas** — primeiro a eficácia ("mitiga?"), e a medida completa de custo só se houver mitigação. Sem mitigação, a pergunta do custo morre junto e o sorteado inteiro é poupado. *Desde 21/12/2026 a proposta parece sem objeto: só com entradas sorteadas, o custo sai das mesmas execuções que medem a eficácia (a confirmar; [roadmap](roadmap.md#passo-4--pré-registro-antes-do-piloto)).*

## 11. O escopo do que se conclui

Cada desfecho vale para **aquele agente, aquele modelo, aquela versão do prompt e aquela família de inputs** — nada mais. O experimento de agora roda **um agente só, o JoogleAnalytics** (decidido em 21/12/2026), com as duas memórias juntas: o resultado vale para o par de memórias, não para cada uma sozinha. Nada se conclui sobre outros agentes ou outros modelos. E se o efeito da memória mudar muito de uma entrada para outra (o `ω²` alto, [metodologia](metodologia.md#o-tamanho-do-experimento-pela-eq-9)), o escopo estreita mais: "mitiga" passa a valer só para os tipos de entrada em que ela funciona.
