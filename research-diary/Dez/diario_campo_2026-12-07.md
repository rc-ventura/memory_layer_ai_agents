# Diário de Campo — Rafael Coelho Ventura

## Semana de 07/12 a 11/12/2026

Projeto: Mecanismo de atualização de memória para agentes de IA generativa aplicado a fluxos jurídicos ([PROGRAMA-FOMENTO], Nº [ANONIMIZADO])

*Registro pessoal de pesquisa, testes, leituras e decisões. Camada episódica (entradas diárias); a camada semântica é o digest mensal em `summarization/`. Uso: memória de trabalho pessoal + acompanhamento do coordenador + rastreabilidade para os Entregáveis do Plano de Trabalho.*

---

## 07/12/2026

**Tipo:** reunião — **Sub-atividade:** 2.4 / 2.5 — **Canal:** pessoal

**Registro objetivo:** Call de 1h40 com um colaborador da área da plataforma, que me ajudou a configurar as chaves e os secrets e tirou algumas dúvidas mais específicas para subir o agente de analytics, principalmente para testá-lo localmente. Ele me passou o desenho de onde posso procurar e de como depurar os meus agentes, e esclareceu dúvidas sobre a infraestrutura da empresa.

**Tags:** ambiente-dev, agente-analytics, chaves, secrets, teste-local, debug, infraestrutura, sub-2.4, sub-2.5

### 07/12/2026

**Tipo:** decisão — **Sub-atividade:** transversal / 2.2 — **Canal:** pessoal

**Registro objetivo:** Fase 1 do experimento do degrau 4, passos 2 e 3. O passo 2 virou documento geral: os dois conjuntos de entradas (gatilho e sorteado), a frequência do erro e a reprodução, e a higiene; o sorteado não é o mesmo que "sem erro", e a reserva é ordenada ao acaso e congelada. O passo 2 só monta listas, e as medidas ficam nos passos 4, 5 e 7. O tamanho do piloto virou pendência do passo 5: as 160 execuções por par do plano foram desconsideradas, porque a parte do gatilho vinha de uma simulação que supõe 40% de erro e a parte sorteada não tinha justificativa escrita. No passo 3, decidi reaproveitar o classificador da análise em vez de construir um novo, e propus que o alvo de cada par saia do catálogo de memórias. Trabalho feito com apoio de um agente (sem provider definido).

**Decisão/próximo passo:** Pendências novas no roadmap: o corte entre erro frequente e raro, o conjunto controle e de onde vem o `π` de hoje no erro raro.

**Tags:** degrau-4, fase-1, passo-2, passo-3, classificador, piloto, sem-atividade

### 07/12/2026

**Tipo:** implementação — **Sub-atividade:** 2.5 / 3.3 / 3.5 — **Canal:** pessoal

**Registro objetivo:** Os commits moveram a aplicação de analytics da pasta `agents/analytics` para a raiz do repositório, integraram a configuração Terraform do serviço ECS e ampliaram e ajustaram os testes do servidor e do agente. No mesmo período, commits de outro autor adicionaram configuração de logs, traces e métricas do Datadog por ambiente e o tracing do Langfuse via JoogleAgents; registro essas mudanças como parte do estado integrado do repositório, e não como autoria minha.

**Tags:** analytics, ecs, terraform, testes, datadog, langfuse, sub-2.5, sub-3.3, sub-3.5

## 08/12/2026

**Tipo:** reunião — **Sub-atividade:** 2.5 / 3.5 — **Canal:** pessoal

**Registro objetivo:** Reunião com outro colaborador da área da plataforma (não o da call de 07/12), que me ajudou a subir o agente de analytics no ambiente de desenvolvimento. O agente tinha problemas para conectar e subir. Fizemos ajustes na configuração do Datadog e na porta 443 do load balancer na AWS. Depois disso o agente subiu em dev sem problemas, e fiz testes com alguns inputs que funcionaram no front-end. Para analisar os logs, o colaborador pediu que eu solicite acesso ao Langfuse, para ver os traces de execução do agente.

**Decisão/próximo passo:** Pedir o acesso ao Langfuse (ainda não pedido) e retestar.

**Tags:** ambiente-dev, agente-analytics, datadog, aws, load-balancer, front-end, langfuse, traces, sub-2.5, sub-3.5

### 08/12/2026

**Tipo:** decisão — **Sub-atividade:** transversal / 2.2 — **Canal:** pessoal

**Registro objetivo:** Fase 1, passo 3 (o classificador do erro). O alvo de cada par passou a sair do catálogo de memórias (decidido). A medição usa um script do próprio experimento, em `pocs/experimento-degrau-4/`, porque o comando do pipeline recusa o trace completo. A regra ampla ("os outros erros") ganhou definição e exemplo, e o documento ganhou um resumo no topo. O critério de pronto do passo é o script rodando. Trabalho feito com apoio de um agente (sem provider definido).

**Tags:** degrau-4, fase-1, passo-3, classificador, catalogo-de-memorias, sem-atividade

### 08/12/2026

**Tipo:** implementação — **Sub-atividade:** 2.2 — **Canal:** pessoal

**Registro objetivo:** Primeiros passos da mineração de `U_tipo_retorno` (retorno que pode chegar como texto) na base 3, em scripts que só imprimem contagens, não mudam a rodada e ficam fora do hash do código. Na rodada `dbd40c0f4d3604b1`: 5356 erros em 3496 execuções. Por forma: texto tratado como dicionário 2685; `json.loads` falhando no primeiro caractere 1367; texto numa conta 451; método em algo que parece lista 338; JSON com caractere de controle 156; resto 359. Nos 2685 de texto tratado como dicionário, 1997 execuções, contei de qual ferramenta veio o texto. Também escrevi a comparação de evidência de memória contra harness no grupo em que a ferramenta promete texto JSON (base 3 por mês; base 2 por versão do prompt) e a comparação, na base 2, do que a versão do prompt que concentra o erro tem de diferente das versões sem erro. Os quatro itens que fecham a hipótese do grupo "promete texto JSON" têm limites aprovados antes de rodar: o item 1 **falhou** (596 falhas de `json.loads` em valor das seis ferramentas, contra um limite de 70), e os itens 2, 3 e 4 foram confirmados (1392 de 1401, 1401 de 1401, 295 de 315). Das 596 falhas, 583 são no retorno direto da ferramenta, 528 delas no primeiro caractere.

**Tags:** base-3, u_tipo_retorno, json-loads, texto-como-dict, memoria-x-harness, hipotese, sub-2.2

### 08/12/2026

**Tipo:** implementação — **Sub-atividade:** 2.5 / 3.5 — **Canal:** pessoal

**Registro objetivo:** Os commits atualizaram os nomes de contexto e do microsserviço para os do projeto e configuraram os nomes dos grupos de logs da AWS com a identificação do projeto nos ambientes dev, hom e prod. Outro commit alinhou a porta da aplicação a 7003 e corrigiu identificadores de infraestrutura.

**Tags:** logs, aws, terraform, dev, hom, prod, nomenclatura, sub-2.5, sub-3.5

## 09/12/2026

**Tipo:** observação livre — **Sub-atividade:** 2.5 / 2.4 — **Canal:** pessoal

**Registro objetivo:** O colaborador com quem me reuni em 08/12 me enviou dois materiais. O primeiro é um script do bastion para configurar o acesso ao banco de dados onde o agente grava o checkpoint, usando o DBeaver; com ele posso analisar o que é gravado durante a execução. O segundo é um notebook para fazer chamadas concorrentes ao agente, sem passar pelo front-end.

**Reflexão:** O notebook é importante porque permite rodar os experimentos em lotes, sem depender do front-end.

**Tags:** bastion, banco-de-dados, checkpoint, dbeaver, notebook, chamadas-concorrentes, experimentos-em-lote, sub-2.5, sub-2.4

### 09/12/2026

**Tipo:** implementação — **Sub-atividade:** 2.2 — **Canal:** pessoal

**Registro objetivo:** Continuação da mineração de `U_tipo_retorno` na base 3. Escrevi o script que classifica o que veio no lugar do JSON no retorno direto das seis ferramentas. Na primeira rodada na base 3, só 20% dos casos imprimiram algo antes, então essa medida não responde, e nenhum impresso começa com bloco markdown. A segunda versão separa "código sem print" de "tem print, log vazio" (assinatura de retorno vazio), com limite de 50% fixado antes de rodar. Escrevi também a análise do que o agente faz e escreve no passo seguinte a um `json.loads` que falhou no primeiro caractere, e as três contas que fecham a hipótese das falhas de `json.loads` (mesma chamada com nova conversão, como a execução termina para quem desiste e para quem tenta de novo, e concentração por dia). Esses dois últimos scripts **ainda não rodaram** na base 3. Rodei 520 testes: 1 falha e 1 erro em `test_mineracao_candidata_base3`, que já aconteciam antes (causa não investigada). PR 45 aberta. Trabalho feito com apoio de um agente (sem provider definido).

**Decisão/próximo passo:** Rodar a análise de recuperação e as três contas na base 3, no ambiente da base.

**Tags:** base-3, u_tipo_retorno, json-loads, recuperacao, retorno-vazio, pr-45, sub-2.2
