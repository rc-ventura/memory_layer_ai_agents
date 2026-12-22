# Fase 1 — passo 2: montar as entradas

[Checklist](checklist.md) · [Visão geral](visao-geral.md) · [Metodologia](metodologia.md) · [Roadmap](roadmap.md)

**O que se faz neste passo:** montar a lista de entradas com que o agente vai rodar. **Nada é executado nem medido aqui**; as medidas acontecem nos passos 5 e 7.

**O que este documento é:** a regra que vale para qualquer par. Números e agentes citados são **exemplos**.

**Pronto quando:** a reserva de entradas sorteadas está ordenada e congelada com hash, dentro do ambiente.

> **Decidido em 21/12/2026:** a regra do desenho é **sorteadas por padrão; gatilho só quando o erro for raro**. O experimento de agora roda **um agente só, o JoogleAnalytics, só com entradas sorteadas**; os pares de erro raro (e com eles o gatilho) ficam para depois ([roadmap](roadmap.md#experimentos-alternativos-depois-do-experimento-principal)).

## O que é uma entrada

A **entrada** (input) é a tarefa que chega ao agente, como na produção: o documento a analisar, o pedido a responder. Ela tem de ser **real**, recuperada do banco de traces, porque com tarefa inventada o erro pode nem aparecer, ou aparecer com outra frequência. As entradas não saem do ambiente; de lá só saem contagens.

## Os dois conjuntos

| Conjunto | Como se monta | Quando se usa |
|---|---|---|
| **sorteado** | amostra aleatória das entradas da produção, **sem olhar** se erraram | **por padrão**: mede a eficácia, a taxa de hoje (`π`), o custo e o dano na população real |
| **gatilho** | entradas cuja execução original **teve** o erro | **só no erro raro**, quando o sorteado não teria erro suficiente para comparar (fora do experimento de agora) |

**Sorteado não quer dizer "sem erro":** a amostra é tirada sem filtrar e vai conter alguns erros. Sem eles, o `π` daria perto de zero e o custo não representaria o dia a dia.

**Por que o sorteado é o padrão.** Ele mede a memória na mesma população em que se calcula se ela se paga (o `π` do `e_min`), numa lista só e sem viés de seleção. O gatilho é um conjunto escolhido por ter errado: o efeito medido nele vale para as entradas que já erraram, e o dano nas entradas que não erram não aparece.

**Quando o gatilho é preciso.** Quando o erro é raro, as sorteadas quase não erram e o experimento ficaria enorme. *Conta de 21/12/2026, feita quando o efeito a enxergar ainda era "cortar pela metade"* (Eq. 9 do Miller, hipóteses; com a queda de 1/4 decidida depois, os números sobem, [metodologia](metodologia.md#o-tamanho-do-experimento-pela-eq-9); [`contas/miller_eq9.py`](../contas/miller_eq9.py)):

| Par | Erro na produção (jul–ago) | Só sorteadas, execuções por braço | Com o gatilho |
|---|---:|---:|---|
| JoogleAnalytics · `pandas` | 13% a 35% | ~95 a 430 (com a queda de 1/4: ~373 a ~1.284) | não precisa |
| ContestacaoCivel | 1,9% | ~2.200 a 3.250 | ~55 a 260 |
| CalculoTrabalhista | 2,9% | ~1.400 a 2.100 | ~55 a 260, mas só há 41 entradas que erraram no histórico |

(Os números do ContestacaoCivel e do CalculoTrabalhista supõem os três pares no experimento, com o limite de 5% dividido por 3.)

⚠️ **O corte entre frequente e raro** deixa de ser um número de taxa: o gatilho entra quando a Eq. 9 nas sorteadas não cabe no orçamento ([roadmap](roadmap.md#passo-2--entradas)). Fica para quando os pares raros voltarem.

## O cuidado com o gatilho: o erro que veio por azar

Vale para quando o gatilho voltar. Parte das entradas do gatilho errou por azar e não erraria de novo. Se a comparação fosse entre a execução original (que errou) e a nova (com memória), a memória levaria o crédito desse azar (regressão à média).

**Regra:** roda-se de novo **sem memória** nas mesmas entradas, e a comparação é entre as execuções novas, **nunca entre antes e depois**.

## Regras de higiene

1. **As entradas do piloto contam no experimento final** (decidido em 21/12/2026: piloto interno, [passo 5](passo-5-piloto.md)). O resto do experimento pega as entradas seguintes da reserva.
2. **Sem entradas quase iguais**, para uma não repetir a informação da outra. Entradas de produção também se repetem: o mesmo pedido reenviado depois de um erro, pedidos de modelo pronto que só mudam a data, rotinas que rodam todo dia. A mesma tarefa contada duas vezes conta como duas provas quando é uma (o erro-padrão sai pequeno demais; Miller, p. 5), e os reenvios se concentram justamente nas que erraram. Por isso os 584 do histórico são execuções, não tarefas distintas.
3. As **mesmas entradas rodam em todos os braços** (comparação pareada).
4. A reserva é **congelada por hash** antes do piloto.

**Alcance do resultado:** a conclusão vale só para os tipos de tarefa presentes na lista. *Exemplo:* se só há pedidos de cálculo, nada se afirma sobre pedidos de resumo ([passo 9](passo-9-julgar.md#11-o-escopo-do-que-se-conclui)).

## Qual conjunto em cada estágio

| Estágio | Conjunto |
|---|---|
| [piloto](passo-5-piloto.md) | as **primeiras 20** entradas sorteadas da reserva, na ordem congelada |
| [o resto do experimento](passo-7-rodar.md) | as entradas sorteadas **seguintes**, quantas a conta do fim do piloto pedir |

Nunca à escolha de quem roda: com a ordem congelada, ninguém escolhe entradas depois de ver resultados.

## Como montar na prática ⚠️

1. **Obter os identificadores** de todas as execuções do agente no período.
2. **Recuperar a entrada original** de cada uma no banco de traces: a mensagem que chegou ao agente, e não o trace inteiro.
3. **Tirar as quase iguais.**
4. **Ordenar ao acaso**, formando uma reserva.
5. **Congelar** a ordem com hash, antes de qualquer execução.

Faz-se uma reserva, e não uma lista de tamanho fechado, porque o tamanho total só sai no fim do piloto: as primeiras 20 entradas vão para o piloto, e o resto pega as seguintes, quantas precisar.

Antes de montar tudo, recuperar uma ou duas entradas do agente e conferir se dá para rodá-las de novo.

Ainda em aberto ([roadmap](roadmap.md#passo-2--entradas)):

- conferir se as entradas antigas do agente podem ser recuperadas;
- como detectar entradas quase iguais;
- o que é um tipo (família) de entrada no agente — se as entradas vêm em famílias, o erro-padrão é **agrupado** por família (Miller, §2.2 e Eq. 8);
- o que fazer quando os dados que as ferramentas devolviam mudaram.

## Quantas entradas

| Estágio | Quantas | Situação |
|---|---|---|
| piloto | 20 entradas × 5 repetições × 3 braços (100 execuções por braço) | definido em 21/12/2026 ([passo 5](passo-5-piloto.md)) |
| experimento inteiro | o total que a Eq. 9 der no fim do piloto, para uma queda de 1/4 (reserva de 1/3), nunca menos que 20 | sai no fim do piloto |

**Antes de rodar, conta-se o estoque:** as entradas sorteadas distintas da reserva têm de cobrir o total provável. No JoogleAnalytics, com a queda de 1/4: ~75 entradas se a taxa de hoje for 35%, ~257 se for 13% (~144 com a reserva de 1/3). O histórico tem 584 execuções do papel; tiradas as quase iguais, falta conferir quantas sobram. **O estoque pode limitar antes do orçamento:** um "inconclusivo" pede um experimento novo, com entradas **ainda não usadas**, e se o primeiro gastar quase todo o estoque não sobra para o segundo. Por isso a contagem vem antes de fechar o orçamento.
