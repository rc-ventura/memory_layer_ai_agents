# Diário de Campo — Rafael Coelho Ventura

## Semana de 30/11 a 04/12/2026

Projeto: Mecanismo de atualização de memória para agentes de IA generativa aplicado a fluxos jurídicos ([PROGRAMA-FOMENTO], Nº [ANONIMIZADO])

*Registro pessoal de pesquisa, testes, leituras e decisões. Camada episódica (entradas diárias); a camada semântica é o digest mensal em `summarization/`. Uso: memória de trabalho pessoal + acompanhamento do coordenador + rastreabilidade para os Entregáveis do Plano de Trabalho.*

---

## 30/11/2026

**Tipo:** implementação — **Sub-atividade:** 2.5 / 3.5 — **Canal:** pessoal

**Registro objetivo:** Os commits iniciaram a configuração do agente de analytics em `agents/analytics`: aplicação Python com servidor, configuração do agente, dependências, imagem Docker, testes e guia de execução local, além da infraestrutura Terraform e das configurações de pipeline para os ambientes dev, hom e prod.

**Tags:** analytics, agente, terraform, pipeline, docker, sub-2.5, sub-3.5

## 03/12/2026

**Tipo:** implementação — **Sub-atividade:** 2.5 / 3.3 / 3.5 — **Canal:** pessoal

**Registro objetivo:** Os commits refatoraram a configuração do agente e o tratamento de metadados de domínio, reorganizaram responsabilidades entre servidor e utilitários e atualizaram dependências e testes. Também foram documentados os testes locais e ajustadas as configurações de pipeline para publicação, diretório de trabalho e contas dos ambientes, além de correções nos testes e no Terraform.

**Tags:** analytics, metadados, testes, teste-local, pipeline, terraform, sub-2.5, sub-3.3, sub-3.5

## 04/12/2026

*(Resumo da semana de 30/11 a 04/12, registrado depois e sem separação por dia; a data é a da sexta-feira que fecha a semana. O que foi feito no repositório em cada dia está nas entradas de 30/11 e 03/12.)*

**Tipo:** implementação — **Sub-atividade:** 2.5 / 3.5 — **Canal:** pessoal

**Registro objetivo:** Semana de trabalho intensa. Analisei o tutorial passo a passo de agentes, construído por um colaborador da área da plataforma, e aprendi a usar a API. Descobri que, ao subir um agente, é preciso registrá-lo no banco passando as especificações pela API. Usei o Insomnia para registrar o agente e as suas ferramentas. Para saber quais ferramentas registrar, busquei no trace do próprio agente de analytics que tipo de ferramenta ele usava; depois busquei na API, no repositório de tools, o id de cada ferramenta, e usei o endpoint de relacionamento entre agente e ferramenta. Assim o banco passa a ter o agente registrado com as suas ferramentas. Toda a infraestrutura roda em dev, na AWS (MCPs, load balancer), e cada agente sobe como um serviço ECS, isolado no seu próprio repositório.

**Decisão/próximo passo:** Subir os agentes ainda faltantes: RespostaBacen, CalculoTrabalhista e ContestacaoCivel, cada um isolado no seu repositório.

**Tags:** agentes-isolados, api, registro-de-agente, insomnia, ferramentas, tools, traces, aws, ecs, mcps, load-balancer, ambiente-dev, sub-2.5, sub-3.5

## 05/12/2026

**Tipo:** decisão — **Sub-atividade:** transversal / 2.2 — **Canal:** pessoal

**Registro objetivo:** Reorganizei a fase 1 do experimento do degrau 4 (a memória mitiga o erro?, com agentes reais): um arquivo por passo, mais checklist, visão geral, metodologia e roadmap. Decidi que o teste de viabilidade do passo 1 é só a eficácia mínima (`e_min`), em faixa. O passo 1 foi reescrito como documento geral (ficha, os conceitos de frequência do erro, custo do passo e `e_min`, e como preencher a ficha), com os nomes de agentes e as taxas só como exemplo marcado e os casos da unidade sandbox como exemplo. Decidi também que o CalculoTrabalhista entra no experimento, o que revê a decisão de 13/11. Plano e relatório de volumetria ganharam nota datada, sem apagar o texto antigo; o relatório mensal, o diário de 23/11 e a síntese de novembro foram fechados junto. Trabalho feito com apoio de um agente (sem provider definido).

**Reflexão:** A análise de poder do Miller não fecha com um piloto que roda só sem memória, porque a fórmula pede também a variação do braço com memória. Fica como lacuna aberta no roadmap.

**Decisão/próximo passo:** Decidir como estimar o braço com memória antes do pré-registro.

**Tags:** degrau-4, fase-1, e_min, teste-de-viabilidade, miller, analise-de-poder, sem-atividade
