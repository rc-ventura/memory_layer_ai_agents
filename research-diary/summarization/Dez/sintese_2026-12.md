# Síntese Mensal do Diário — Dezembro de 2026

Projeto: Mecanismo de atualização de memória para agentes de IA generativa aplicado a fluxos jurídicos ([PROGRAMA-FOMENTO], Nº [ANONIMIZADO])

*Leitura rápida do mês, semana a semana. Um registro por semana do mês (4 ou 5) — a reflexão de cada semana, tirada dos arquivos episódicos em `../../Dez/diario_campo_*.md` e apenas organizada aqui. Regenerável. Não duplica o log episódico.*

- **Última regeneração:** 28/12/2026

*Dezembro tem 5 semanas (5 quartas-feiras). A Semana 5 ainda está em curso.*

---

### Semana 1 · 30/11–04/12/2026 · 4 registros

A semana começou o agente espelho de analytics: a aplicação, os testes e a infraestrutura para dev, homologação e produção. Também mostrou como a plataforma funciona: subir um agente exige registrá-lo no banco pela API junto com as ferramentas que ele usa, e as ferramentas foram descobertas no trace do próprio agente. Cada agente sobe como um serviço isolado, no seu próprio repositório. No sábado, a fase 1 do experimento do degrau 4 foi reorganizada em um arquivo por passo, mais checklist, visão geral, metodologia e roadmap, com apoio de um agente (sem provider definido). A análise de poder do Miller não fecha com um piloto que roda só sem memória, porque a fórmula pede também a variação do braço com memória.

**Decidido:** o teste de viabilidade do passo 1 é só o `e_min`, em faixa; o agente de cálculo trabalhista entra no experimento, revendo a decisão de 13/11.

**Em aberto:** subir os três agentes ainda faltantes, cada um isolado no seu repositório; como estimar o braço com memória antes do pré-registro.

---

### Semana 2 · 07–11/12/2026 · 9 registros

A semana teve três frentes.

**O ambiente.** Duas conversas com colaboradores da área da plataforma resolveram chaves e *secrets*, a configuração de observabilidade e a porta do balanceador de carga. O agente espelho subiu em dev e respondeu a testes no front-end. Ele também recebeu acesso ao banco onde grava o *checkpoint* e um notebook de chamadas concorrentes, que permite rodar os experimentos em lote, sem o front-end.

**A fase 1.** O passo 2 virou documento geral: dois conjuntos de entradas e uma reserva sorteada e congelada. As 160 execuções por par do plano foram descartadas por falta de justificativa, e o tamanho do piloto passou ao passo 5. No passo 3, o classificador passou a ser reaproveitado da análise.

**A mineração da `U_tipo_retorno` na base 3.** São 5.356 erros em 3.496 execuções. O item 1 da hipótese do grupo "promete texto JSON" falhou (596 falhas contra um limite de 70), e os itens 2 a 4 foram confirmados.

**Decidido:** reaproveitar o classificador da análise; o alvo de cada par sai do catálogo de memórias; a medição usa um script do próprio experimento, porque o pipeline recusa o trace completo; os limites das hipóteses ficam fixados antes de rodar.

**Em aberto:**
- pedir acesso aos traces de execução do agente em dev;
- o corte entre erro frequente e raro, o conjunto controle e de onde vem a taxa de hoje no erro raro;
- rodar na base 3 a análise de recuperação e as três contas que fecham a hipótese do `json.loads`;
- 1 falha e 1 erro antigos na suíte de testes, sem causa investigada;
- subir os três agentes faltantes (arrasta da semana 1).

---

### Semana 3 · 14–18/12/2026 · 3 registros

A semana reescreveu a sonda da fase 1, com apoio de um agente (sem provider definido).
- **O número de execuções passou a ser fixo, escolhido antes de rodar.** Parar no primeiro erro infla a estimativa: numa simulação, uma taxa real de 10% saiu como 26%.
- **O replay de passo ganhou uma regra de sinal:** uma queda de 3 a cada 20 respostas.
- **O corte de 3 em 20 passou a se apoiar no que vale para qualquer taxa real:** o pior caso de sinal à toa (cerca de 21,5% com um passo) e a menor queda que o replay enxerga (cerca de 25 pontos). O 3 é uma escolha de risco, não um resultado.

Uma triagem de literatura por busca, feita por um agente e não por Rafael, não achou estudo que isole o lugar da memória no prompt medindo o acerto.

**Decidido:** a sonda roda um número fixo de execuções; o replay usa até 3 passos por par e 20 reenvios por versão, com sinal em 3 a cada 20; a sonda não é piloto, e as execuções dela não entram na medida do piloto; sonda e piloto pegam as primeiras entradas da fila congelada.

**Em aberto:**
- o formato da injeção, que trava o replay com memória;
- o script do replay e o detector do erro;
- no passo 5: o tamanho do piloto, o braço com memória (arrasta da semana 1), a taxa de hoje no erro raro (arrasta da semana 2) e a validação do classificador;
- o lugar e o rótulo da memória no prompt, que a literatura achada não decide;
- conferir um item da fila de leitura que a busca não encontrou.

---

### Semana 4 · 21–25/12/2026 · 7 registros

*Entradas reconstruídas a partir dos commits.*

O desenho da fase 1 mudou e fechou, em decisões com o tutor:
- **saem a sonda e o replay,** reescritos na semana 3;
- **o piloto passa a ser interno,** com os três braços e 300 execuções que contam no resultado;
- **o escopo** fica num agente só, o JoogleAnalytics, só com entradas sorteadas e as duas memórias juntas;
- **a estatística** passa a se apoiar no Miller, agora lido por Rafael;
- **o tamanho** mira uma queda de 1/4, com reserva de 1/3, num desenho fixo de uma olhada só;
- **o orçamento** que o tutor fixou é de 1.000 execuções. Se nem 1/3 couber, o experimento roda o teto e declara antes a menor queda visível, e o inconclusivo passa a ser a resposta final.

A validação de toda memória (o degrau 4) passa a ser este experimento, e não o antes × depois. O antes × depois engana por regressão à média: a taxa do erro do `pandas` caiu de 57% para 13% entre junho e agosto sem memória nenhuma. Também foram registrados a hipótese de um gatilho automático em produção, a cascata das ferramentas da `U_tipo_retorno` (versões 1 e 2) e um quiz de estudo sobre o desenho, com nota 7,0. Tudo foi feito com apoio de um agente (sem provider definido).

**Decidido:** as quatro regras do piloto:
- o script esconde o efeito;
- o ruído é separado por comparação;
- a análise final é conferida sem o piloto;
- o classificador precisa de sensibilidade e precisão de pelo menos 90%.

Também: o teto de 1.000 execuções; o inconclusivo como resposta final; o degrau 4 como o experimento da fase 1.

**Em aberto:** o argumento do 1/4 com a taxa de hoje, porque com 13% o `e_min` sobe; o limite de quanto se aceita de piora; o gatilho automático só depois da fase 1; rodar a cascata versão 2 no ambiente da base.

---

### Semana 5 · 28/12/2026–01/01/2027 · 4 registros

*Semana em curso; registro parcial.*

**O desenho do primeiro experimento ficou fechado;** falta ajustar a robustez e os detalhes. A auditoria de alinhamento corrigiu:
- o placebo, que deixou de ser "texto neutro";
- os 7 desfechos no diagrama;
- a visão geral, que ganhou o teto de 1.000 e o inconclusivo como resposta final;
- os diagramas antigos, que foram apagados.

O PR #44 ficou pronto para o merge.

**A revisão de robustez** concluiu que o método está bem estruturado e que o gap é de poder: com a taxa de hoje perto de 13%, o "compensa?" quase certamente sairia incerto. O exemplo dos dois "mundos" mostrou que a régua congelada no piloto pode reprovar uma memória boa por sorte.

**O agente espelho.** Na validação contra o de produção, faltam entradas (só 9 nas bases 1 e 2) e acesso a algumas bases de consulta. Numa base sem acesso o agente recusa, e o fluxo não acontece.

**Decidido:** o desenho da fase 1 está fechado; os diagramas antigos foram apagados; o trabalho seguinte vai numa branch nova; foram pedidas ao tutor as cerca de 600 execuções do JoogleAnalytics com trace completo.

**Em aberto:**
- os seis itens da revisão de robustez, para a próxima branch;
- a proposta de calcular a régua no fim, com as ~66 entradas;
- a proposta de tratar o "mitiga?" como pergunta principal;
- filtrar as execuções pedidas e contar se sobram pelo menos ~66 entradas distintas;
- se as perguntas em bases sem acesso saem (o que estreita o escopo da conclusão);
- ler Berger & Hsu e conferir a leitura do MERIT.
