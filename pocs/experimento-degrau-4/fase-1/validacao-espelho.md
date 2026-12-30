# Fase 1 — validação do agente espelho e do acesso às bases de consulta

[Checklist](checklist.md) · [Passo 1](passo-1-ficha.md) · [Passo 2](passo-2-entradas.md) · [Roadmap](roadmap.md)

**A pergunta:** o agente espelho se comporta como o JoogleAnalytics de produção? E quais perguntas ele consegue rodar com o acesso que temos?

**Por que antes do passo 2:** o experimento roda no espelho. Se ele não reproduz o de produção, o resultado não vale para a produção. E uma pergunta sobre uma base sem acesso é recusada: o agente não escreve o código em que o erro do `pandas` aparece.

**Estado (29/12/2026):** ensaio em andamento; falta rodar uma pergunta no espelho e trazer o trace. A validação é feita com 20 perguntas da base completa, de ~586 execuções, pedida ao tutor.

**O que o ensaio mostrou** (`extrair`, `conferir` e `acesso` no ambiente da base, bases 1 e 2):

- **11 execuções** do JoogleAnalytics (1 e 10), com 16 chamadas e **10 perguntas**: 3 liberadas, 5 sem acesso (tabela trabalhista), 1 a conferir (`tb_pco_bi_hist_decisao_adj`) e 1 indefinida. A 11ª execução só tem a menção ao agente, sem pergunta.
- **As 5 chamadas sem pergunta lida são continuações** da mesma execução (da 2ª chamada em diante, em 2 execuções). Dependem do que veio antes, então não servem de entrada sozinhas: usa-se só a primeira pergunta.
- **O prompt de sistema é um só** nas 16 chamadas, e o modelo é o `gpt-4.1-2025-04-14` nas 11 em que ele está registrado.
- **O texto da tarefa mudou ao longo do tempo:** 6 versões em 11 execuções. As diferenças vão de 1 linha a 43 (26 a menos e 17 a mais), nas regras de acesso, no fluxo de trabalho, nas dicas e nas regras de ouro. O espelho só pode ser igual a uma delas: a mais recente.
- O erro do `pandas` aparece em 6 das 16 chamadas, e o do `json`, em 3.

## As etapas

**Ensaio, com as bases 1 e 2:** `extrair`, `conferir`, `acesso`, rodar uma pergunta de `para_testar.jsonl` (as liberadas e as a conferir) no espelho, exportar o trace e rodar o `ler_langfuse.py`. Já dá para conferir a configuração.

**Validação, quando a base completa chegar:**

| # | O que fazer | Sai com |
|---|---|---|
| 1 | `extrair` na base completa | as perguntas, as tabelas usadas e o perfil da produção |
| 2 | `acesso`, com os domínios do usuário do espelho: `civel`, `analytics`, `civelingestao`, `teste_dimensoes`, `cobranca` (informados em 29/12/2026) | cada pergunta como liberada, sem acesso, a conferir ou indefinida |
| 3 | `sortear`: tira as quase iguais e separa, por sorteio, 20 perguntas para a validação | `validacao.jsonl` e `experimento.jsonl`, sem pergunta em comum, com hash |
| 4 | Rodar as 20 no espelho, uma vez cada, em conversa nova, com o mesmo texto | um trace por execução, exportado do Langfuse para [`traces-espelho/`](../entradas/traces-espelho/README.md) |
| 5 | [`ler_langfuse.py`](../entradas/ler_langfuse.py): lê os traces do espelho e chama o `comparar` | o resultado das duas óticas |
| 6 | Se o espelho servir, `experimento.jsonl` segue para o [passo 2](passo-2-entradas.md) | a reserva do experimento |

São precisas pelo menos **86 perguntas** liberadas e distintas (66 do experimento e 20 da validação). Se houver menos, quem encolhe é a validação. O `sortear` só junta perguntas que mudam em número, data, acento ou pontuação: troca de palavra ("por mês" × "mensal") precisa de leitura.

Script: [`validar_espelho.py`](../entradas/validar_espelho.py) ([testes](../../../analysis/tests/test_validar_espelho.py)). Os arquivos gerados têm a pergunta do usuário: ficam fora do repositório e não saem do ambiente. Na tela saem só contagens, nomes e hashes.

## O que se compara

| Medida | Para quê |
|---|---|
| **fluxo**: consultou, só procurou a base, ou não consultou | é o mínimo: sem consulta não há o comportamento que queremos observar |
| **tabelas** citadas no SQL, pelo nome e sem o banco | o espelho foi buscar o dado no mesmo lugar? O banco muda de um ambiente para o outro e não é escolha do agente (decidido em 30/12/2026); quando ele difere, a tela mostra o nome completo |
| **ferramentas disponíveis** (as declaradas no prompt) e **ferramentas chamadas** | o espelho tem as mesmas ferramentas, e usa as mesmas? |
| passos, consultas, erros e o erro do `pandas` | o nível de dificuldade é parecido? |
| **consulta vazia** no espelho | a base de dev é pequena: um filtro pode não achar nada e mudar o caminho do agente |
| modelo, texto da tarefa, prompt de sistema, domínios liberados | **explicam** uma diferença: se algum deles mudou, não é o mesmo agente sendo comparado |

**O que não se compara: os valores e o número de linhas da resposta.** A base de produção é muito maior que a de dev, então o resultado da consulta será outro. O que tem de bater é o caminho: as ferramentas, as tabelas e a dificuldade. Quando a diferença vier de uma consulta vazia, ela é da base, e não do agente, mas conta contra o espelho como substituto naquela pergunta.

## As bases de dev e de produção

**1. A tabela existe no espelho?** Ter o domínio liberado não garante que a tabela exista em dev. No fim da tela, o `comparar` lista as tabelas que a produção usou, com quantas perguntas dependem de cada uma:

| Na tela | O que quer dizer | O que fazer |
|---|---|---|
| pedir a cópia | o espelho respondeu que não encontrou a tabela | pedir a cópia da produção para dev |
| conferir se existe | a pergunta rodou no espelho, mas sem usar a tabela | ver no trace, ou com o tutor, se ela existe |
| ainda não testada | nenhum trace do espelho mostra a tabela | rodar uma pergunta que dependa dela |
| existe | respondeu a um `get_schema` ou a uma consulta | nada |
| fora dos seus domínios | tabela trabalhista, por exemplo | depende de acesso; não entra na validação |

A pergunta cuja tabela não existe no espelho fica fora do placar: o agente não tinha como agir igual.

**Candidatas à cópia (preliminar, 30/12/2026, das 11 execuções das bases 1 e 2):**

| Tabela | O que se viu no espelho | Domínio | Perguntas que dependem dela | Falta |
|---|---|---|---|---|
| `tb_pco_bi_hist_decisao_adj` | o `get_schema` respondeu "Base não encontrada, verifique o nome" | a conferir (o nome não diz) | 1 | confirmar o domínio |
| `base_resultado_civel_diaria_warmer` | a pergunta rodou, mas o agente usou `processo_juridico_civel`, com consulta vazia | cível | 1 | confirmar que não existe em dev: é provável, não conferido |

A lista deve crescer com a base completa: o pedido de cópia sai de uma vez, depois dela.

**2. Ela tem os mesmos registros?** Uma base menor pode mudar a dificuldade: menos dado sujo e resultado menor facilitam; filtro que não acha nada atrapalha. O trace não responde, porque só guarda o pedaço do resultado que o agente mostrou. A conferência é um `SELECT COUNT(*)` na mesma tabela, em dev e na produção, e, se der diferente, as colunas, o período e os campos vazios. A comparação com e sem memória continua justa, porque os dois lados rodam na mesma base; o que muda é a frequência do erro e o quanto o resultado vale para a produção.

**Se for preciso copiar da produção para dev:** com autorização de quem responde pela base (são dados reais de processos), só as tabelas que as perguntas usam, e sem atualizar a cópia durante o experimento.

## As duas óticas (decidido em 29/12/2026)

**1. Configuração: é o mesmo agente?** Modelo, texto da tarefa, prompt de sistema e ferramentas disponíveis têm de ser **iguais**. A referência é a execução de produção mais recente da base, porque é na versão de hoje que a memória entraria. Uma execução do espelho basta, e por isso vem primeiro: diferença aqui se corrige antes de rodar o resto. O que for inevitável (o tamanho da base, os domínios) fica escrito na ficha.

**2. Comportamento: ele age igual?** Uma execução bate quando o fluxo, as tabelas e as ferramentas de consulta (`select_databases`, `get_schema`, `run_query`) são os mesmos da produção. Enviar gráfico ou Excel, os passos e os erros só informam.

- Bateu na primeira: **passa**.
- Não bateu: repete até completar 5 execuções, contando a primeira, e passa com 4 iguais.
- Com duas diferentes já não dá para chegar a 4: **ler o trace**. Não é reprovação, porque a execução de produção pode ter sido a atípica.

**Quando o espelho serve (decidido em 29/12/2026, antes de rodar):** configuração igual, ou com a diferença declarada na ficha, e pelo menos **18 das 20** perguntas passando no comportamento. O trace das que não passarem é lido. Se a validação ficar com menos de 20 perguntas, o número é refeito antes de rodar.

| Configuração | Comportamento | Leitura |
|---|---|---|
| igual | parecido | o espelho serve para o experimento |
| igual | diferente | investigar a base pequena, o acesso ou a variação normal do agente |
| diferente | parecido | corrigir, ou declarar a diferença na ficha |
| diferente | diferente | corrigir a configuração e rodar de novo |

## Há dois controles de acesso, e eles falham de jeitos diferentes

1. **No prompt.** A tarefa traz a lista `Allowed domains` do usuário e manda o agente parar se a pergunta pedir um domínio fora dela. Quem decide é o modelo. No trace aparece como "não consultou" ou "só procurou a base".
2. **Na consulta.** O Athena nega a tabela. Aparece como "acesso negado".

A lista de domínios é a **de quem perguntou**. No espelho ela será a do nosso usuário, então a mesma pergunta pode ter outro desfecho sem que o agente seja diferente. Por isso o `comparar` mostra se os domínios são os mesmos e separa as perguntas por acesso: **recusa por falta de acesso não conta como diferença de comportamento**.

Cuidado ao ler o trace: o Athena escreve "or requester is not authorized" também quando a **coluna não existe** (visto na base 1). O script não conta isso como acesso negado.

**Como o filtro decide.** O trace não diz a que domínio cada tabela pertence. O script usa a área escrita no nome da tabela (`…_trabalhista`, `…_civel…`): é uma pista. Tabela sem área no nome sai como "a conferir"; depois de conferida, entra num arquivo passado em `--tabelas-liberadas`. A prova final é a consulta rodar no espelho. Falta confirmar se `cobranca` (nosso) e `cobrancaingestao` (visto na produção) dão acesso às mesmas tabelas.

*Já se sabe:* a única pergunta da base 1 usa uma tabela trabalhista, e fica fora do experimento. Ela ainda serve para ver se o espelho recusa quando deve.

## O que esta validação não prova

- **São 20 perguntas, quase todas com uma execução de cada lado.** Isso mostra diferença grosseira, mas não prova que os dois são iguais. Uma pergunta que bateu na primeira pode ter batido por sorte.
- **Produção é de meses atrás.** Uma diferença pode vir do modelo ou do prompt que mudou, e não do espelho.
- **Pergunta "indefinida"** é a que a produção não chegou a consultar: não se sabe de que tabela ela precisa. Fica fora das liberadas até ser lida.
- **Filtrar pelo acesso muda a população.** O resultado do experimento passa a valer só para perguntas sobre as bases liberadas, e isso entra no [escopo da conclusão](passo-9-julgar.md#11-o-escopo-do-que-se-conclui).

## Em aberto

- [ ] **Contar os registros** de `processo_juridico_civel` em dev e na produção, e decidir se a cópia é necessária.
- [ ] **Confirmar com o tutor as duas [candidatas à cópia](#as-bases-de-dev-e-de-produção)**: se existem em dev e, se não, quem autoriza a cópia.
- [ ] **Conferir o adaptador do Langfuse no trace real.** O [`ler_langfuse.py`](../entradas/ler_langfuse.py) foi escrito a partir do formato mostrado pelo [`resumir_trace.py`](../entradas/resumir_trace.py), sem ver o conteúdo. Ele remonta cada passo pelo que aparece no histórico entre uma chamada ao modelo e a seguinte. A tela diz quantas mensagens não conseguiu ler: tem de ser zero.
- [ ] **A versão do modelo no espelho.** O trace do espelho registra `gpt-4.1`; a produção registra `gpt-4.1-2025-04-14`. O nome é o mesmo, mas o trace não mostra para que versão o nome aponta: confirmar com quem mantém o serviço, ou declarar na ficha.
- [ ] **Se estas execuções contam no teto de 1.000** do experimento. Proposta: não, porque são anteriores e sem memória, mas o tutor precisa saber.
