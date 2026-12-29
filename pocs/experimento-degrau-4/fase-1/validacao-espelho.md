# Fase 1 — validação do agente espelho e do acesso às bases de consulta

[Checklist](checklist.md) · [Passo 1](passo-1-ficha.md) · [Passo 2](passo-2-entradas.md) · [Roadmap](roadmap.md)

**A pergunta:** o agente espelho se comporta como o JoogleAnalytics de produção? E quais perguntas ele consegue rodar com o acesso que temos?

**Por que antes do passo 2:** o experimento roda no espelho. Se ele não reproduz o de produção, o resultado não vale para a produção. E uma pergunta sobre uma base sem acesso é recusada: o agente não escreve o código em que o erro do `pandas` aparece.

**Estado (29/12/2026):** script pronto e testado na base 1. Falta rodar no ambiente da base. O Rafael contou 9 entradas do JoogleAnalytics nas bases 1 e 2 (a base 1 tem 1, conferida pelo script). As ~586 execuções com trace completo foram pedidas ao tutor.

## As etapas

| # | O que fazer | Sai com |
|---|---|---|
| 1 | `extrair` nas bases 1 e 2 | as perguntas, as tabelas usadas e o perfil da produção |
| 2 | `acesso`, com os domínios do usuário do espelho: `civel`, `analytics`, `civelingestao`, `teste_dimensoes`, `cobranca` (informados em 29/12/2026) | cada pergunta como liberada, sem acesso, a conferir ou indefinida |
| 3 | Rodar cada pergunta no espelho, em conversa nova, com o mesmo texto | um trace completo por execução, exportado do Langfuse para [`traces-espelho/`](../entradas/traces-espelho/README.md) |
| 4 | `extrair` no trace do espelho, e `comparar` | produção e espelho lado a lado |
| 5 | Quando as ~586 chegarem: `extrair` nelas e `acesso` | as perguntas liberadas, que alimentam a reserva do [passo 2](passo-2-entradas.md) |

Script: [`validar_espelho.py`](../entradas/validar_espelho.py) ([testes](../../../analysis/tests/test_validar_espelho.py)). Os arquivos gerados têm a pergunta do usuário: ficam fora do repositório e não saem do ambiente. Na tela saem só contagens, nomes e hashes.

## O que se compara

| Medida | Para quê |
|---|---|
| **fluxo**: consultou, só procurou a base, ou não consultou | é o mínimo: sem consulta não há o comportamento que queremos observar |
| **tabelas** citadas no SQL | o espelho foi buscar o dado no mesmo lugar? |
| **ferramentas disponíveis** (as declaradas no prompt) e **ferramentas chamadas** | o espelho tem as mesmas ferramentas, e usa as mesmas? |
| passos, consultas, erros e o erro do `pandas` | o nível de dificuldade é parecido? |
| **consulta vazia** no espelho | a base de dev é pequena: um filtro pode não achar nada e mudar o caminho do agente |
| modelo, texto da tarefa, prompt de sistema, domínios liberados | **explicam** uma diferença: se algum deles mudou, não é o mesmo agente sendo comparado |

**O que não se compara: os valores e o número de linhas.** A base de produção é muito maior que a de dev, então o resultado da consulta será outro. O que tem de bater é o caminho: as ferramentas, as tabelas e a dificuldade. Quando a diferença vier de uma consulta vazia, ela é da base, e não do agente, mas conta contra o espelho como substituto naquela pergunta.

## Há dois controles de acesso, e eles falham de jeitos diferentes

1. **No prompt.** A tarefa traz a lista `Allowed domains` do usuário e manda o agente parar se a pergunta pedir um domínio fora dela. Quem decide é o modelo. No trace aparece como "não consultou" ou "só procurou a base".
2. **Na consulta.** O Athena nega a tabela. Aparece como "acesso negado".

A lista de domínios é a **de quem perguntou**. No espelho ela será a do nosso usuário, então a mesma pergunta pode ter outro desfecho sem que o agente seja diferente. Por isso o `comparar` mostra se os domínios são os mesmos e separa as perguntas por acesso: **recusa por falta de acesso não conta como diferença de comportamento**.

Cuidado ao ler o trace: o Athena escreve "or requester is not authorized" também quando a **coluna não existe** (visto na base 1). O script não conta isso como acesso negado.

**Como o filtro decide.** O trace não diz a que domínio cada tabela pertence. O script usa a área escrita no nome da tabela (`…_trabalhista`, `…_civel…`): é uma pista. Tabela sem área no nome sai como "a conferir"; depois de conferida, entra num arquivo passado em `--tabelas-liberadas`. A prova final é a consulta rodar no espelho. Falta confirmar se `cobranca` (nosso) e `cobrancaingestao` (visto na produção) dão acesso às mesmas tabelas.

*Já se sabe:* a única pergunta da base 1 usa uma tabela trabalhista, e fica fora do experimento. Ela ainda serve para ver se o espelho recusa quando deve.

## O que esta validação não prova

- **São 9 perguntas, uma execução de produção em cada.** O agente varia de uma execução para outra. Isso revela uma diferença grosseira (o espelho não consulta, usa outra tabela, tem outro prompt), mas não prova que os dois são iguais. As ~586 dão a comparação de verdade.
- **Produção é de meses atrás.** Uma diferença pode vir do modelo ou do prompt que mudou, e não do espelho.
- **Pergunta "indefinida"** é a que a produção não chegou a consultar: não se sabe de que tabela ela precisa. Fica fora das liberadas até ser lida.
- **Filtrar pelo acesso muda a população.** O resultado do experimento passa a valer só para perguntas sobre as bases liberadas, e isso entra no [escopo da conclusão](passo-9-julgar.md#11-o-escopo-do-que-se-conclui).

## Em aberto

- [ ] **O critério de "parecido", antes de olhar o resultado.** O objetivo (Rafael, 29/12/2026) é o espelho imitar a produção quase 100%: mesmas tabelas, mesmas ferramentas disponíveis e chamadas, dificuldade semelhante. Falta o número. Proposta (não decidida), em duas partes: o que é **configuração** (ferramentas, texto da tarefa, prompt de sistema, modelo) tem de ser igual, sem tolerância; o que é **comportamento** (fluxo, tabelas, ferramentas chamadas) tem de bater em pelo menos 4 de 5 repetições de cada pergunta liberada. O erro do `pandas` fica só informativo: com 9 perguntas a taxa não diz nada.
- [ ] **Quantas vezes rodar cada pergunta no espelho.** Proposta: 5, o mesmo número de repetições do piloto (no máximo 45 execuções).
- [ ] **O adaptador do Langfuse.** O trace do espelho vem do Langfuse (decidido em 29/12/2026), e o script lê o formato da produção (`txt_etap_memo`). O adaptador se escreve com o primeiro trace exportado na mão, para não adivinhar o formato.
- [ ] **Se estas execuções contam no teto de 1.000** do experimento. Proposta: não, porque são anteriores e sem memória, mas o tutor precisa saber.
