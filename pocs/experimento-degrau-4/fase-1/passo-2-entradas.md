# Fase 1 — passo 2: montar as entradas

[Checklist](checklist.md) · [Visão geral](visao-geral.md) · [Metodologia](metodologia.md) · [Roadmap](roadmap.md)

**O que se faz neste passo:** decidir e montar as entradas com que o agente vai rodar.

**O que este documento é:** a regra que vale para qualquer par. Números e agentes citados são **exemplos**.

**Pronto quando:** as listas estão fechadas, com hash, dentro do ambiente.

## O que é uma entrada

A **entrada** (input) é a tarefa que chega ao agente, como na produção: o documento a analisar, o pedido a responder. Ela tem de ser **real**, recuperada do banco de traces, porque com tarefa inventada o erro pode nem aparecer, ou aparecer com outra frequência. As entradas não saem do ambiente; de lá só saem contagens.

## Os dois conjuntos

| Conjunto | Como se monta | O que se mede nele |
|---|---|---|
| **sorteado** | amostra aleatória das entradas da produção, **sem olhar** se erraram | a taxa do erro hoje (`π`), o custo e o dano |
| **gatilho** | entradas cuja execução original **teve** o erro | a taxa de reprodução (`p`) e, no erro raro, a [eficácia](passo-1-ficha.md#antes-o-que-é-eficácia) |

- **`π`**: pegando uma entrada qualquer, qual a chance de o erro aparecer.
- **`p`**: pegando uma entrada que já errou e rodando de novo, qual a chance de o erro voltar.

O gatilho não serve para medir `π` nem o custo normal: todas as entradas dele já erraram uma vez.

## Onde se mede a eficácia da memória

Para ver se a memória reduz o erro, ele precisa aparecer nas execuções sem memória.

| Erro | Eficácia | `π` e custo |
|---|---|---|
| **frequente** | no sorteado | no sorteado |
| **raro** | no gatilho | no sorteado, rodado em paralelo |

*Exemplo:* com o erro em ~35% das execuções, 100 entradas sorteadas mostram cerca de 35 erros. Com ~2%, mostram cerca de 2, e não há o que comparar.

⚠️ **Não há um corte definido entre frequente e raro** ([roadmap](roadmap.md#passo-2--entradas)).

## O cuidado com o gatilho: o erro que veio por azar

Parte das entradas do gatilho errou por azar e não erraria de novo. Se a comparação fosse entre a execução original (que errou) e a nova (com memória), a memória levaria o crédito desse azar (regressão à média).

**Regra:** roda-se de novo **sem memória** nas mesmas entradas, e a comparação é entre as duas execuções novas, **nunca entre antes e depois**.

Se o erro quase não volta (`p` baixa), o gatilho não ajuda e o par pode não ser viável.

## Regras de higiene

1. As entradas do **piloto ficam fora do experimento final**: serviram para calibrar.
2. **Sem entradas quase iguais**, para uma não repetir a informação da outra.
3. As **mesmas entradas rodam em todos os braços** (comparação pareada).
4. As listas são **congeladas por hash** antes do experimento final.
5. A conclusão vale para o **tipo de entrada** que o conjunto representa.

## Qual conjunto em cada estágio

| Estágio | Conjunto |
|---|---|
| [sonda](passo-4-sonda.md) | só o **gatilho**, em qualquer par |
| [piloto](passo-5-piloto.md) | os **dois**: sorteado para `π`, gatilho para `p`, repetições nos dois para `ρ` |
| experimento final | erro frequente: o sorteado; erro raro: gatilho e sorteado |

Como a sonda usa o gatilho, ele é montado **mesmo quando o erro é frequente**.

⚠️ O plano prevê, nos dois casos, um **conjunto controle** (sorteado) para custo, dano e taxa de hoje. No erro frequente falta decidir se ele é o próprio sorteado ou um conjunto à parte ([roadmap](roadmap.md#passo-2--entradas)).

## Como montar na prática ⚠️

Ainda em aberto, a resolver ao executar ([roadmap](roadmap.md#passo-2--entradas)):

- recuperar as entradas das execuções antigas;
- detectar entradas quase iguais;
- definir o que é um tipo (família) de entrada em cada agente;
- o que fazer quando os dados que as ferramentas devolviam mudaram;
- conferir se há entradas suficientes no gatilho.

Quantas entradas e quantas repetições se decide no [piloto](passo-5-piloto.md#L27).
