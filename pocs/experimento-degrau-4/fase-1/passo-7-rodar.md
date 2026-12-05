# Fase 1 — passo 7: rodar o experimento

[Checklist](checklist.md) · [Visão geral](visao-geral.md) · [Metodologia](metodologia.md) · [Roadmap](roadmap.md)

## 10. Estágio 2 — o confirmatório (o experimento de verdade)

**A premissa:** até aqui tudo foi preparação — a sonda provou que existe o que testar, o piloto mediu os números e congelou a régua. O confirmatório é a partida: a hipótese, o tamanho da amostra, os textos e o critério de sucesso já estão no pré-registro, e **nada pode mudar no meio do caminho**. O veredito só vale porque a régua não pôde ser ajustada depois de ver o resultado.

**Passo 2 — rodar os braços.**
*Por quê:* a comparação tem que isolar a memória — mesmo input, mesmas condições, só muda o que está no invólucro da memória.
*Como:* com `N` e `K` já congelados no pré-registro, cada input roda `K` vezes em **cada um dos 3 braços** (sem memória, placebo, com memória). "Rodar junto" aqui quer dizer **intercalado, em ordem sorteada, dentro da mesma janela** — não três chamadas simultâneas: se um braço rodasse de manhã e outro à tarde, a deriva do gateway/modelo ao longo do dia contaminaria um braço só; com a fila embaralhada, a deriva cai igual nos três e o pareamento input a input fica limpo.
*Sai:* `N × K` execuções por braço, pareadas input a input.

**Passo 3 — rotular as execuções.**
*Por quê:* tudo que o experimento mede é derivado dos rótulos que saem daqui — a eficácia (Passo 4) e as guardas (Passo 7) leem a mesma tabela. A regra já está validada e congelada no piloto, então aqui ela **só se aplica** — não se ajusta mais.
*Como:* o classificador lê execução por execução e grava, para cada uma:

1. **erro-alvo sim/não** — o desfecho medido; é dele que sai a taxa por braço;
2. **erros da unidade fora do padrão-alvo** — a unidade é maior que o padrão que a regra reconhece: se a memória desloca o erro para um padrão-irmão, ele aparece aqui, como **deslocamento** e não como cura (é o único lugar onde a migração é visível — quem olha só o rótulo-alvo declararia vitória falsa);
3. **qualquer outro erro** — a memória pode criar problema novo fora da unidade;
4. **se chegou ao ponto do erro** — o denominador da taxa *por oportunidade* (conferida na guarda 4 do Passo 7); e as **falhas de infraestrutura** — execução morta por causa externa (gateway, ferramenta) é reposta, não conta em taxa nenhuma.

E a leitura humana do Passo 5 do piloto volta aqui, agora **cega ao braço**: uma amostra das execuções é rotulada sem saber de que braço veio, conferindo se a regra congelada continua acertando no material do próprio experimento — se desafinou, é achado para investigar, não ajuste (a régua não muda mais).
*Sai:* a tabela de rótulos por execução — a matéria-prima de toda a análise.
