# Diário de Campo — Rafael Coelho Ventura

## Semana de 14/12 a 18/12/2026

Projeto: Mecanismo de atualização de memória para agentes de IA generativa aplicado a fluxos jurídicos ([PROGRAMA-FOMENTO], Nº [ANONIMIZADO])

*Registro pessoal de pesquisa, testes, leituras e decisões. Camada episódica (entradas diárias); a camada semântica é o digest mensal em `summarization/`. Uso: memória de trabalho pessoal + acompanhamento do coordenador + rastreabilidade para os Entregáveis do Plano de Trabalho.*

---

## 16/12/2026

**Tipo:** implementação — **Sub-atividade:** transversal / 2.2 — **Canal:** pessoal

**Registro objetivo:** Fase 1 do experimento do degrau 4, passo 4 (a sonda: o erro ainda existe no agente de hoje?). Reescrevi a sonda com **número fixo de execuções**, escolhido antes de rodar, em vez de rodar até o erro aparecer: parar no primeiro erro infla a estimativa (numa simulação, uma taxa real de 10% saiu como 26%). O número vem da menor taxa de reprodução que o experimento final consegue medir (`p_mín`, 10% provisório, o que dá 30 execuções por par). Escrevi o replay de passo (reenviar ao modelo as mensagens do passo que errou, sem rodar o agente), com até 3 passos por par, 20 reenvios por versão, e a regra de sinal: queda de 3 a cada 20 respostas. A metodologia ganhou a mecânica do replay e as tabelas. Trabalho feito com apoio de um agente (sem provider definido).

**Decisão/próximo passo:** Fechar o formato da injeção no passo 0, que trava o replay com memória, e escrever o script do replay e o detector do erro.

**Tags:** degrau-4, fase-1, passo-4, sonda, replay, p_min, sem-atividade

### 16/12/2026

**Tipo:** leitura — **Sub-atividade:** 2.1 — **Canal:** pessoal

**Registro objetivo:** Triagem por busca de literatura sobre onde a memória injetada fica no prompt e como é apresentada. Nota em `pocs/literature/`, em nível de achado por busca (nenhum PDF lido). A busca, feita por um agente (sem provider definido), não achou estudo que isole o lugar da memória (sistema, usuário ou fim do prompt) medindo o acerto; só evidência indireta sobre posição no contexto, papel da mensagem, formato e rótulo, e prática de provedores. O que mais se aproxima de "como apresentar" é o trabalho sobre rótulos de papel de discurso em volta do conteúdo injetado. Leitura por agente, não por mim. O item 18 da fila de leitura (`2606.05976`) não foi encontrado por busca e precisa de conferência.

**Decisão/próximo passo:** A literatura achada não decide o lugar nem o rótulo da memória; isso fica como pergunta do formato da injeção (passo 0).

**Tags:** literatura, posicao-da-memoria, formato-da-injecao, prompt, sub-2.1

## 17/12/2026

**Tipo:** decisão — **Sub-atividade:** transversal / 2.2 — **Canal:** pessoal

**Registro objetivo:** Passos 4 e 5 da fase 1. Decidi que **a sonda não é piloto**: as execuções dela não entram na medida do piloto (o piloto refaz as suas), e as entradas dela podem voltar no experimento final. Sonda e piloto pegam as primeiras entradas da fila congelada, e antes de rodar se conta o estoque do gatilho (piloto mais final). Reescrevi o teto (o que zero erros ainda diz), a origem do 30 e a regra "qualquer erro, segue", com a tabela das duas regras e o custo de cada erro da sonda na metodologia. O checklist do passo 5 foi simplificado em ações curtas. Trabalho feito com apoio de um agente (sem provider definido).

**Reflexão:** A tabela do corte de 3 a cada 20 partia de taxas inventadas (80% e 50%), e isso fazia parecer que o corte "detecta melhor". Passei a apoiá-lo no que vale para qualquer taxa real: o pior caso do sinal à toa (falso positivo, uns 21,5% com um passo) e a menor queda que o replay enxerga com 80% de verdadeiro positivo (uns 25 pontos percentuais). O 3 é uma escolha de risco, não um resultado. A conta ficou explicada na metodologia em um mundo pequeno (2 respostas, 16 combinações), com o código que reproduz as tabelas.

**Decisão/próximo passo:** Passo 5 em aberto: tamanho do piloto (e revisão do `p_mín` da sonda), braço com memória (a lacuna do Miller, ligada à conferência do injetor), `π` do erro raro e validação do classificador.

**Tags:** degrau-4, fase-1, passo-4, passo-5, sonda, replay, falso-positivo, verdadeiro-positivo, piloto, sem-atividade
