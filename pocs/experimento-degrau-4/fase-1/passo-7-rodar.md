# Fase 1 — passo 7: rodar o resto do experimento

[Checklist](checklist.md) · [Visão geral](visao-geral.md) · [Metodologia](metodologia.md) · [Roadmap](roadmap.md)

## 10. O resto do experimento (depois do piloto)

**A premissa:** o experimento começa no piloto (decidido em 21/12/2026: o piloto é a primeira parte do experimento e as execuções dele contam, [passo 5](passo-5-piloto.md)). Este passo roda **o resto**: as entradas que a conta do fim do piloto disse que faltam. A hipótese, o teste e os textos já estão no pré-registro das regras ([passo 4](passo-4-pre-registro.md)), o tamanho total e o `e_min` no [passo 6](passo-6-tamanho.md) (a tabela de desfechos, no [passo 9](passo-9-julgar.md), ainda tem sobreposições a tirar), e **nada pode mudar no meio do caminho**. O veredito só vale porque a régua não pôde ser ajustada depois de ver o resultado. Se a conta disse que o piloto basta, não há o que rodar aqui.

**Rodar os braços.**
*Por quê:* a comparação tem que isolar a memória — mesmo input, mesmas condições, só muda o que está no invólucro da memória.
*Como:* com o total de entradas congelado no [passo 6](passo-6-tamanho.md) e `K` = 5 (o mesmo do piloto), cada entrada nova, tirada da reserva **depois da última do piloto**, roda 5 vezes em **cada um dos 3 braços** (sem memória, placebo, com memória). "Rodar junto" aqui quer dizer **intercalado, em ordem sorteada, dentro da mesma janela** — não três chamadas simultâneas: se um braço rodasse de manhã e outro à tarde, a deriva do gateway/modelo ao longo do dia contaminaria um braço só; com a fila embaralhada, a deriva cai igual nos três e o pareamento input a input fica limpo.
*Sai:* com as do piloto, `total × 5` execuções por braço, pareadas input a input.

**Rotular as execuções.**
*Por quê:* tudo que o experimento mede é derivado dos rótulos que saem daqui — a eficácia e as guardas do [passo 8](passo-8-medir.md) leem a mesma tabela. A regra já está validada e congelada no piloto, então aqui ela **só se aplica** — não se ajusta mais — e também às execuções do piloto, rotuladas de novo com a versão congelada.
*Como:* o classificador lê execução por execução e grava, para cada uma:

1. **erro-alvo sim/não** — o desfecho medido; é dele que sai a taxa por braço;
2. **erros da unidade fora do padrão-alvo** — a unidade é maior que o padrão que a regra reconhece: se a memória desloca o erro para um padrão-irmão, ele aparece aqui, como **deslocamento** e não como cura (é o único lugar onde a migração é visível — quem olha só o rótulo-alvo declararia vitória falsa);
3. **qualquer outro erro** — a memória pode criar problema novo fora da unidade;
4. **se chegou ao ponto do erro** — o denominador da taxa *por oportunidade* (conferida na guarda 4 do passo 8); e as **falhas de infraestrutura** — execução morta por causa externa (gateway, ferramenta) é reposta, não conta em taxa nenhuma.

E a conferência do classificador do piloto ([passo 5](passo-5-piloto.md#o-que-o-piloto-mede)) volta aqui: os mesmos dois agentes de leitura, **cegos ao braço** (recebem só os passos do agente, sem o prompt), rotulam uma amostra das execuções novas, conferindo se a regra congelada continua acertando no material do próprio experimento — se desafinou, é achado para investigar, não ajuste (a régua não muda mais).
*Sai:* a tabela de rótulos por execução — a matéria-prima de toda a análise.
