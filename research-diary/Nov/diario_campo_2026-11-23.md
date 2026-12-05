# Diário de Campo — Rafael Coelho Ventura

## Semana de 23/11 a 27/11/2026

Projeto: Mecanismo de atualização de memória para agentes de IA generativa aplicado a fluxos jurídicos ([PROGRAMA-FOMENTO], Nº [ANONIMIZADO])

*Registro pessoal de pesquisa, testes, leituras e decisões. Camada episódica (entradas diárias); a camada semântica é o digest mensal em `summarization/`. Uso: memória de trabalho pessoal + acompanhamento do coordenador + rastreabilidade para os Entregáveis do Plano de Trabalho.*

---

## 24/11/2026

**Tipo:** observação livre — **Sub-atividade:** 2.5 / transversal — **Canal:** pessoal

**Registro objetivo:** Levantei o estado do trabalho na branch feature/espelho-conversacional do app-agente e organizei a trilha de execução para colocar o agente espelho de analytics para rodar em dev, com foco na sequência de validações que impactam a subida e o teste no front-end da plataforma.

**Decisão/próximo passo:** Avançar no preflight check do analytics gate e, em paralelo, preparar os registros necessários do agente para execução isolada em dev.

**Tags:** app-agente, feature-espelho-conversacional, agente-espelho, analytics, ambiente-dev, front-end, sub-2.5

## 25/11/2026

**Tipo:** implementação — **Sub-atividade:** 2.5 / 3.3 — **Canal:** pessoal

**Registro objetivo:** Implementei o preflight check do analytics gate no app-agente, com ajustes em servidor, adapters, registry e modelos, além de testes automatizados para validar o comportamento esperado antes da execução principal.

**Reflexão:** O preflight reduziu incerteza operacional do gate e ajudou a tornar os diagnósticos mais objetivos quando a configuração de execução não está pronta.

**Decisão/próximo passo:** Pivotamos a ordem de implantação: primeiro subir os agentes no repositório de trabalho como agentes isolados em dev; depois conectar o preflight ao fluxo final.

**Tags:** preflight, analytics-gate, testes, adapters, app-agente, sub-2.5, sub-3.3

## 26/11/2026

**Tipo:** implementação — **Sub-atividade:** 2.5 / 3.5 / transversal — **Canal:** pessoal

**Registro objetivo:** Esmiucei a documentação para criação de agentes na esteira jurídica em ambiente dev. Atuei na liberação de permissões na AWS e no Datadog, validei certificados para requisições HTTP e analisei os repositórios de dependências, MCPs e dos próprios agentes. A documentação de agentes serviu como tutorial prático para entender como subir um agente em modo dev e validar no front-end da plataforma.

**Reflexão:** Os principais empecilhos da semana foram as liberações de acesso, que levaram alguns dias para concluir.

**Decisão/próximo passo:** Considerar, no planejamento, que a preparação completa do ambiente de desenvolvimento pode consumir aproximadamente uma semana de trabalho.

**Tags:** documentacao, esteira-juridica, ambiente-dev, aws, datadog, certificados-http, dependencias, mcps, front-end, sub-2.5, sub-3.5

## 27/11/2026

**Tipo:** decisão — **Sub-atividade:** 2.5 / 3.2 / 3.5 — **Canal:** pessoal

**Registro objetivo:** Definimos pivotar a estratégia do agente espelho de analytics: em vez de integrar o preflight primeiro, o foco imediato passou a ser subir os agentes no repositório de trabalho como agentes isolados em dev. O trabalho ativo ficou em (1) subir o agente espelho, (2) registrar o agente no database, (3) registrar as tools que ele pode usar, (4) analisar traces para mapear as tools realmente usadas e os prompts associados, e (5) garantir que esses elementos estejam devidamente registrados para validar o agente no front-end da plataforma.

**Reflexão:** As liberações e validações de acesso do ambiente consumiram alguns dias e reforçaram que a preparação completa de dev pode ocupar cerca de uma semana de trabalho.

**Decisão/próximo passo:** Depois de subir e validar os agentes em dev com os registros completos (agente, tools, traces e prompts), retomar a integração do preflight no fluxo final.

**Tags:** decisao, pivot, agente-espelho, analytics, preflight, ambiente-dev, database, tools, traces, prompts, front-end, sub-2.5, sub-3.2, sub-3.5
