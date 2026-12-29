# Diário de Campo — Rafael Coelho Ventura

## Semana de 28/12/2026 a 01/01/2027

Projeto: Mecanismo de atualização de memória para agentes de IA generativa aplicado a fluxos jurídicos ([PROGRAMA-FOMENTO], Nº [ANONIMIZADO])

*Registro pessoal de pesquisa, testes, leituras e decisões. Camada episódica (entradas diárias); a camada semântica é o digest mensal em `summarization/`. Uso: memória de trabalho pessoal + acompanhamento do coordenador + rastreabilidade para os Entregáveis do Plano de Trabalho.*

---

## 28/12/2026

**Tipo:** implementação — **Sub-atividade:** transversal / 2.2 — **Canal:** pessoal

**Registro objetivo:** Auditoria de alinhamento da fase 1 contra as decisões de 21 e 22/12: metodologia, checklist, visão geral e diagramas. Corrigi:
- **O placebo** deixou de ser chamado de "texto neutro" e passou a "texto sem relação com a tarefa", no checklist e no diagrama.
- **O diagrama do passo a passo** mostra os 7 desfechos.
- **Os links do checklist para o plano denso** passaram a apontar para o título da seção, e não para um número de linha.
- **A visão geral** ganhou o teto de 1.000 e o inconclusivo como resposta final.
- **O diagrama** foi renomeado para `fase1_passo_a_passo`, e saíram as menções ao tutor dos dois diagramas atuais.
- **Os sete diagramas antigos** (a sonda, vários pares, o piloto fora do resultado, o `degrau4` com A/B sem placebo) foram apagados.
- **No quiz,** a ordem da conferência do classificador antes do "não testável hoje" ficou marcada como não decidida.

Para fechar a branch: trouxe a `main` por merge (o único conflito, em `decisoes.md`, manteve as entradas dos dois lados) e reescrevi a descrição do PR #44. Ele ficou pronto para o merge. Trabalho feito com apoio de um agente (sem provider definido).

**Decisão/próximo passo:** Eu faço o merge do PR #44. O trabalho seguinte vai numa branch nova.

**Tags:** degrau-4, fase-1, auditoria, alinhamento, placebo, diagramas, pr-44

### 28/12/2026

**Tipo:** achado — **Sub-atividade:** transversal / 2.2 — **Canal:** pessoal

**Registro objetivo:** **Fechamos o desenho do primeiro experimento** (a fase 1). Agora falta só ajustar a robustez e os detalhes. Fiz uma revisão de robustez do desenho, com apoio de um agente (sem provider definido).

**O método está bem estruturado:** entradas sorteadas e pareadas, placebo, pré-registro por hash, piloto cego, erro-padrão agrupado (Miller), tamanho decidido antes e nada de rodar mais porque não deu. **O gap crítico é de poder.** Com a taxa de hoje perto de 13%, as 1.000 execuções só enxergam quedas de ~49% ou mais, e o "compensa?" quase certamente sairia incerto ou inconclusivo.

Seis itens foram registrados no roadmap da fase 1 (seção "Revisão de robustez", para a próxima branch):
1. o que fazer se a taxa vier baixa;
2. a régua do "compensa" vir só do piloto;
3. o classificador errar diferente por braço;
4. as 30 leituras da conferência;
5. a ordem da conferência antes do "não testável hoje";
6. as leituras pendentes.

**Reflexão:** O item 2 só ficou claro com um exemplo de dois "mundos".
- Hoje o `e_min` é calculado com a taxa do braço sem memória do piloto (20 entradas) e congelado.
- Se a taxa real é 13%, a régua certa é 23%. Mas um piloto azarado, com entradas mais fáceis, pode ver 7%, e a régua congela em 43%. Uma memória que evita 30% dos erros sai "não compensa" por sorte do sorteio.
- A proposta é **congelar a regra, não o número**: calcular a régua no passo 9, com as ~66 entradas do experimento inteiro.
- Nada roda a mais, e o piloto fica igual. No exemplo, a régua vai para ~27%, e o veredito sai certo.

**Decisão/próximo passo:** Nada decidido; tudo vai para a próxima branch. Minha proposta é tratar o **"mitiga?" como pergunta principal** e o "compensa?" como secundária: o custo é relatado com número e intervalo, sem decidir o veredito. Ficou registrada no item 1, a decidir. Para ler nesta semana: Berger & Hsu (1996), *Statistical Science* 11(4), DOI 10.1214/ss/1032280304, que sustenta a regra de vencer os dois controles. Também conferir se já li o MERIT (arXiv:2609.05441) em texto completo.

**Tags:** degrau-4, fase-1, robustez, poder, e_min, regua, mitiga-principal, berger-hsu, merit, roadmap, pr-44

### 28/12/2026

**Tipo:** teste/POC — **Sub-atividade:** 2.4 / 2.5 — **Canal:** pessoal

**Registro objetivo:** Estou validando o meu agente espelho do JoogleAnalytics contra o agente em produção. Rodo nele as perguntas dos usuários que têm trace completo nas bases 1 e 2, para conferir se ele se comporta como o de produção, inclusive nas bases de consulta que cada pergunta usa.

Achei dois problemas:
- **Acesso:** meu usuário não tem acesso a todas as bases de consulta (por exemplo cível, trabalhista). Numa base sem acesso, o agente recusa, e o fluxo de trabalho que queremos observar não acontece.
- **Poucas entradas:** só há 9 entradas nas bases 1 e 2 para testar esse comportamento, e algumas delas usam bases de consulta a que meu usuário não tem acesso.

**Reflexão:** Restringir as entradas às bases de consulta que meu usuário acessa muda a população do experimento. O resultado passa a valer só para perguntas sobre essas bases, e isso precisa entrar no escopo do que se conclui (passo 9, §11).

**Tags:** agente-espelho, joogleanalytics, bases-de-consulta, acesso, traces-completos, base-1, base-2, sub-2.4, sub-2.5

### 28/12/2026

**Tipo:** decisão — **Sub-atividade:** transversal / 2.2 — **Canal:** formal-tutor

**Registro objetivo:** Para montar a lista de entradas da fase 1:
- **Pedi ao tutor** todas as execuções do JoogleAnalytics com trace completo. Pela base 3, são cerca de 600 execuções no total.
- **Vou filtrar essas execuções** para montar a lista do experimento.
- **Depois, filtrar de novo,** ficando só com as perguntas que usam bases de consulta a que meu usuário tem acesso.
- **Estou pensando em desconsiderar** as perguntas que usam bases sem acesso (ainda não decidido).

**Decisão/próximo passo:** Receber as execuções, filtrar e contar quantas entradas distintas sobram. O teto de 1.000 execuções pede uma reserva de pelo menos ~66 entradas distintas.

**Tags:** degrau-4, fase-1, entradas, reserva, bases-de-consulta, filtro, joogleanalytics, pedido-ao-tutor
