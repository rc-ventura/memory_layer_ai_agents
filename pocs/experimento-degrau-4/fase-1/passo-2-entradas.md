# Fase 1 — passo 2: montar as entradas

[Checklist](checklist.md) · [Visão geral](visao-geral.md) · [Metodologia](metodologia.md) · [Roadmap](roadmap.md)

**O que se faz neste passo:** montar as listas de entradas com que o agente vai rodar. **Nada é executado nem medido aqui**; as medidas acontecem nos passos 4, 5 e 7.

**O que este documento é:** a regra que vale para qualquer par. Números e agentes citados são **exemplos**.

**Pronto quando:** as duas reservas estão ordenadas e congeladas com hash, dentro do ambiente.

## O que é uma entrada

A **entrada** (input) é a tarefa que chega ao agente, como na produção: o documento a analisar, o pedido a responder. Ela tem de ser **real**, recuperada do banco de traces, porque com tarefa inventada o erro pode nem aparecer, ou aparecer com outra frequência. As entradas não saem do ambiente; de lá só saem contagens.

## Os dois conjuntos

| Conjunto | Como se monta | O que será medido nele |
|---|---|---|
| **sorteado** | amostra aleatória das entradas da produção, **sem olhar** se erraram | a taxa do erro hoje (`π`), o custo e o dano |
| **gatilho** | entradas cuja execução original **teve** o erro | a taxa de reprodução (`p`) e, no erro raro, a [eficácia](passo-1-ficha.md#antes-o-que-é-eficácia) |

- **`π`**: pegando uma entrada qualquer, qual a chance de o erro aparecer.
- **`p`**: pegando uma entrada que já errou e rodando de novo, qual a chance de o erro voltar.

**Sorteado não quer dizer "sem erro":** a amostra é tirada sem filtrar e vai conter alguns erros. Sem eles, o `π` daria perto de zero e o custo não representaria o dia a dia.

O gatilho não serve para medir `π` nem o custo normal: todas as entradas dele já erraram uma vez.

**Montar as listas é só separar tarefas antigas; nada é rodado.**

*Exemplo (números inventados):* um agente tem 1.000 execuções no histórico, e 20 tiveram o erro.

| Lista | De onde se tira |
|---|---|
| gatilho | das 20 execuções com o erro |
| sorteado | ao acaso, entre todas as 1.000 |

De cada execução escolhida copia-se a tarefa que chegou ao agente. O passo a passo está em [Como montar na prática](#como-montar-na-prática-).

## Em quais entradas se compara com e sem memória

Para ver se a memória reduz o erro, o agente roda as mesmas entradas sem ela e com ela. Isso só funciona se, sem a memória, o erro acontecer várias vezes.

- **Erro frequente:** entradas sorteadas já bastam.
- **Erro raro:** entradas sorteadas quase não erram; usam-se entradas que já deram erro (gatilho). No mesmo experimento roda também uma segunda lista, de entradas sorteadas, para medir a taxa de hoje (`π`), o custo e o dano.

**Exemplo (números inventados), cada linha com 100 entradas:**

| Erro | Entradas usadas | Com erro, sem memória | Com erro, com memória | Dá para ver o efeito? |
|---|---|---:|---:|---|
| frequente | sorteadas | 35 | 20 | **sim:** 15 erros a menos |
| raro | sorteadas | 2 | 1 | **não:** 1 erro a menos pode ser sorte |
| raro | **gatilho** (já erraram) | 40 | 20 | **sim:** 20 erros a menos |

⚠️ **Não há um corte definido entre frequente e raro** ([roadmap](roadmap.md#passo-2--entradas)).

## O cuidado com o gatilho: o erro que veio por azar

Parte das entradas do gatilho errou por azar e não erraria de novo. Se a comparação fosse entre a execução original (que errou) e a nova (com memória), a memória levaria o crédito desse azar (regressão à média).

**Regra:** roda-se de novo **sem memória** nas mesmas entradas, e a comparação é entre as duas execuções novas, **nunca entre antes e depois**.

Se o erro quase não volta (`p` baixa), o gatilho não ajuda e o par pode não ser viável.

## Regras de higiene

1. As entradas do **piloto ficam fora do experimento final**: serviram para calibrar. **A sonda não conta como piloto:** ela só diz se o erro existe, e as entradas dela podem voltar no final ([passo 4](passo-4-sonda.md#o-que-a-sonda-faz), decidido em 17/12/2026).
2. **Sem entradas quase iguais**, para uma não repetir a informação da outra.
3. As **mesmas entradas rodam em todos os braços** (comparação pareada).
4. As listas são **congeladas por hash** antes do experimento final.

**Alcance do resultado:** a conclusão vale só para os tipos de tarefa presentes nas listas. *Exemplo:* se o gatilho só tem pedidos de cálculo, nada se afirma sobre pedidos de resumo ([passo 9](passo-9-julgar.md#11-o-escopo-do-que-se-conclui)).

## Qual conjunto em cada estágio

| Estágio | Conjunto |
|---|---|
| [sonda](passo-4-sonda.md) | só o **gatilho**, em qualquer par |
| [piloto](passo-5-piloto.md) | os **dois**: sorteado para `π`, gatilho para `p`, repetições nos dois para `ρ` |
| experimento final | erro frequente: o sorteado; erro raro: gatilho e sorteado |

Como a sonda usa o gatilho, ele é montado **mesmo quando o erro é frequente**.

**A sonda também pega as entradas da reserva congelada** (decidido em 17/12/2026): as **primeiras** do gatilho, na ordem congelada, e nunca à escolha de quem roda. O piloto começa pelas mesmas primeiras, com execuções novas, e o final começa **depois da última entrada do piloto**. As entradas da sonda além das do piloto ficam, por isso, no estoque do final.

⚠️ O plano prevê, nos dois casos, um **conjunto controle** (sorteado) para custo, dano e taxa de hoje. No erro frequente falta decidir se ele é o próprio sorteado ou um conjunto à parte ([roadmap](roadmap.md#passo-2--entradas)).

## Como montar na prática ⚠️

1. **Obter os identificadores:** para o gatilho, os das execuções com o erro; para o sorteado, os de todas as execuções do agente.
2. **Recuperar a entrada original** de cada uma no banco de traces: a mensagem que chegou ao agente, e não o trace inteiro.
3. **Tirar as quase iguais.**
4. **Ordenar ao acaso** cada lista, formando uma reserva.
5. **Congelar** a ordem com hash, antes de qualquer execução.

Faz-se uma reserva, e não uma lista de tamanho fechado, porque o tamanho do experimento final ainda não existe: as primeiras entradas vão para o piloto, e o final pega as seguintes, quantas precisar. Com a ordem congelada, ninguém escolhe entradas depois de ver resultados.

Antes de montar tudo, recuperar uma ou duas entradas de um agente e conferir se dá para rodá-las de novo.

Ainda em aberto ([roadmap](roadmap.md#passo-2--entradas)):

- conferir, agente por agente, se as entradas antigas podem ser recuperadas;
- como detectar entradas quase iguais;
- o que é um tipo (família) de entrada em cada agente;
- o que fazer quando os dados que as ferramentas devolviam mudaram.

## Quantas entradas

**Não se define neste passo.** Aqui só se monta a reserva ordenada; quantas entradas e repetições usar se decide no [passo 5](passo-5-piloto.md#tamanho-do-piloto-a-definir):

| Estágio | Quantas | Situação |
|---|---|---|
| sonda | 30 execuções, número fixo `n = 3 ÷ p_mín`, com `p_mín` de 10% provisório ([passo 4](passo-4-sonda.md#quantas-execuções)) | definido |
| piloto | ainda sem número | ⚠️ a definir no passo 5 |
| experimento final | `N` entradas × `K` repetições | só depois do piloto |

**Antes de rodar, conta-se o estoque:** as entradas distintas do gatilho têm de cobrir o piloto e o final (a sonda não entra na conta). Se não cobrirem, procuram-se mais entradas (por exemplo, um período maior do histórico); se não houver, o par fica só monitorado.

⚠️ **Erro raro:** poucas execuções sorteadas não medem o `π` (com o erro em 2%, 60 execuções mostram cerca de 1). Falta decidir de onde vem o `π` de hoje; uma saída é contar no trace de produção recente, se existir ([roadmap](roadmap.md#passo-5--piloto)).
