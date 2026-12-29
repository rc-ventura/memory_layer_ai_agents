# Diário de Campo — Rafael Coelho Ventura

## Semana de 21/12 a 25/12/2026

Projeto: Mecanismo de atualização de memória para agentes de IA generativa aplicado a fluxos jurídicos ([PROGRAMA-FOMENTO], Nº [ANONIMIZADO])

*Registro pessoal de pesquisa, testes, leituras e decisões. Camada episódica (entradas diárias); a camada semântica é o digest mensal em `summarization/`. Uso: memória de trabalho pessoal + acompanhamento do coordenador + rastreabilidade para os Entregáveis do Plano de Trabalho.*

---

## 21/12/2026

**Tipo:** decisão — **Sub-atividade:** transversal / 2.2 — **Canal:** formal-tutor

**Registro objetivo:** Fase 1 do experimento do degrau 4: o desenho mudou, em decisões tomadas com o tutor.
- **A sonda e o replay de passo saem.**
- **O piloto roda os três braços** (sem memória, placebo e com memória), com 20 entradas × 5 repetições = 300 execuções. As execuções dele contam no resultado final (piloto interno), e o tamanho total sai da Eq. 9 do Miller.
- **Escopo:** um agente só, o JoogleAnalytics, só com entradas sorteadas da produção, e as duas memórias juntas (pandas e imports), com o erro do `pandas` como o principal.
- **Os passos:** o passo 4 virou o pré-registro das regras e o passo 6, o congelamento do tamanho. O antigo arquivo da sonda foi apagado.
- **Contas e notas:** as contas foram para scripts em `contas/` (`miller_eq9.py`, `reuso_piloto.py`), e os documentos 01 a 04 ganharam notas de revisão.

No mesmo dia, entraram no repositório os diários de 30/11 a 14/12. Trabalho feito com apoio de um agente (sem provider definido).

**Reflexão:** Tirar a sonda simplifica o desenho: o piloto já responde "o erro ainda existe hoje?" (se não houver nenhum erro no braço sem memória, o par fica "não testável hoje") e, ao mesmo tempo, mede o que a Eq. 9 precisa.

**Tags:** degrau-4, fase-1, sonda-retirada, replay-retirado, piloto-interno, tres-bracos, miller, joogleanalytics, pr-44

### 21/12/2026

**Tipo:** leitura — **Sub-atividade:** 2.1 — **Canal:** pessoal

**Registro objetivo:** Li o Miller (2024, *Adding Error Bars to Evals*, arXiv:2411.00640), que passa a sustentar a estatística da fase 1: a unidade é a entrada, a comparação é pareada, o erro-padrão é agrupado por entrada, o tamanho sai da Eq. 9, e há a relação entre repetições (K) e entradas (n). O fichamento em `pocs/literature/miller-2411.00640.md` foi marcado como lido por mim.

**Tags:** literatura, miller, estatistica, eq-9, k-vs-n, sub-2.1

### 21/12/2026

**Tipo:** decisão — **Sub-atividade:** transversal / 2.2 — **Canal:** pessoal

**Registro objetivo:** O tamanho e o piloto da fase 1.

*O tamanho:*
- O experimento passa a ser dimensionado para uma **queda de 1/4** da taxa de erro sem memória, acima do `e_min` mais caro do JoogleAnalytics (22%, com a taxa histórica de 35%).
- Há uma **reserva de 1/3** se a conta do fim do piloto não couber no orçamento.
- **O desenho é fixo, com uma olhada só:** olhar o resultado e somar entradas porque não deu eleva o falso positivo de 5% para 8,3% (`contas/duas_olhadas.py`).

*As quatro decisões do piloto:*
1. **O script do piloto esconde o efeito:** imprime só a taxa sem memória, o ruído e o custo. Os resultados por braço ficam fechados até o passo 8.
2. **O ruído se calcula separado por comparação:** memória × sem memória e memória × placebo.
3. **A análise final roda também sem as 20 entradas do piloto,** como conferência. O veredito é da análise com todas.
4. **A conferência do classificador** usa execuções dos três braços juntos, lidas por dois agentes de leitura do kit, comigo nas discordâncias. Exige sensibilidade e precisão de pelo menos 90%.

Trabalho feito com apoio de um agente (sem provider definido).

**Reflexão:** Reusar o piloto no resultado sem olhar o efeito mantém o falso positivo em ~5,3%; olhando, ele sobe para ~9,2% (`contas/reuso_piloto.py`). Por isso o script do piloto não pode mostrar o efeito.

**Decisão/próximo passo:** Ficou como ressalva que o argumento do 1/4 usa a taxa histórica de 35%. Com a taxa de agosto (13%), o `e_min` sobe e o 1/4 deixa de garantir que a memória se paga.

**Tags:** degrau-4, fase-1, efeito-1-4, reserva-1-3, desenho-fixo, piloto-cego, classificador, sensibilidade, precisao, pr-44

## 22/12/2026

**Tipo:** decisão — **Sub-atividade:** transversal / 2.2 — **Canal:** formal-tutor

**Registro objetivo:** O orçamento da fase 1, definido pelo tutor: **no máximo 1.000 execuções nos três braços, piloto incluído** (cerca de 66 entradas × 5 × 3).
- **A taxa de hoje escolhe o efeito:** a queda de 1/4 só cabe com taxa de ~38% ou mais, e a de 1/3 com ~25% ou mais.
- **Se nem 1/3 couber,** roda-se o teto mesmo assim, declarando antes a **menor queda visível** (Eq. 10 do Miller). Ela é calculada só com a taxa sem memória e o ruído do piloto: ~26% com taxa de 35%, ~49% com 13%.
- **Com o teto, o inconclusivo é a resposta final para o par.** Testar outra unidade é outra pergunta.
- **A reserva de entradas** precisa ter pelo menos ~66 entradas distintas.

Antes disso, no mesmo dia, alinhei os documentos da fase 1:
- checklist, passos 0 a 9, visão geral, metodologia e roadmap;
- a sensibilidade do classificador passa a ser medida onde o erro perdido pode estar: as execuções "não errou" com outra mensagem de erro, mais umas 10 limpas;
- a leitura cega recebe só os passos do agente, sem o prompt;
- dois diagramas em draw.io: o pitch e o passo a passo.

Trabalho feito com apoio de um agente (sem provider definido).

**Tags:** degrau-4, fase-1, teto-1000, queda-visivel, eq-10, inconclusivo, leitura-cega, diagramas, pr-44

### 22/12/2026

**Tipo:** decisão — **Sub-atividade:** transversal / 2.2 — **Canal:** pessoal

**Registro objetivo:** **O degrau 4 ("validada") de toda memória passa a ser o experimento da fase 1:** entradas sorteadas, as mesmas execuções sem memória, com placebo e com memória, ao mesmo tempo. A comparação antes × depois deixa de validar. A linha de base congelada do `b3 #39` fica como teto de economia e para monitorar depois da adoção, não como prova.
- Atualizados: `17-validacao-memorias.md`, o roadmap e os racionais da base 3, e `decisoes.md`.
- A hipótese do **gatilho automático** foi registrada em `discussion/hipoteses/automatic-validation-trigger.md`, com uma entrada nas perguntas em aberto.

Trabalho feito com apoio de um agente (sem provider definido).

**Reflexão:** O antes × depois engana por regressão à média: a taxa do erro do `pandas` no JoogleAnalytics caiu de 57% para 49% e depois para 13% entre junho e agosto, sem memória nenhuma.

Sobre o gatilho: a produção consegue vigiar a taxa de erro, o custo e o `e_min`, e disparar um teste sozinha. Mas a eficácia só se mede com um controle sorteado ao mesmo tempo, então o gatilho não pode criar a memória com base numa eficácia que ainda não foi medida. O laço proposto tem seis passos: vigiar, disparar, gerar, testar, julgar e retestar. Ele tem três guardas: Holm entre os testes, limite de disparos e uma pessoa antes de promover.

**Decisão/próximo passo:** O gatilho automático só depois que a fase 1 mostrar que o teste funciona em uma unidade.

**Tags:** degrau-4, validacao, antes-depois, regressao-a-media, gatilho-automatico, hipotese, pr-44

### 22/12/2026

**Tipo:** implementação — **Sub-atividade:** 2.2 — **Canal:** pessoal

**Registro objetivo:** Continuação da mineração de `U_tipo_retorno` na base 3 (PR #45). Escrevi o script da **cascata das ferramentas**, `analisar_cascata_tipo_retorno.py`. Nos 1.401 erros do grupo, ele lê o passo seguinte e mede três coisas, com limites fixados antes de rodar:
- **(A)** se converter tudo basta;
- **(B)** se uma lição geral serve;
- **(C)** se os outros erros se concentram em duas ferramentas.

Corrigi também o fechamento da hipótese do `json.loads`: o item 3 usava a data do corte do lote como dia da execução. Agora lê a data de início da execução no parquet e responde "sem resposta" se todas as falhas caírem num só dia.

Na versão 1 da cascata, 167 falhas de `json.loads` ficaram sem ligação com as seis ferramentas. A **versão 2** segue as funções auxiliares do agente, mostra os vereditos das duas versões lado a lado e conta o motivo da perda (tabela D). Os scripts têm testes. O resultado da rodada no ambiente da base ainda não está registrado no repositório. Trabalho feito com apoio de um agente (sem provider definido).

**Decisão/próximo passo:** Rodar a cascata versão 2 no ambiente da base e registrar o resultado.

**Tags:** base-3, u_tipo_retorno, cascata, json-loads, funcoes-auxiliares, pr-45, sub-2.2

### 22/12/2026

**Tipo:** observação livre — **Sub-atividade:** transversal / 2.2 — **Canal:** pessoal

**Registro objetivo:** Fiz um quiz de 10 perguntas sobre o desenho da fase 1, respondidas uma por vez e corrigidas por um agente (sem provider definido). Tirei nota 7,0. As perguntas, as respostas esperadas e os erros comuns ficaram em `pocs/experimento-degrau-4/fase-1/quiz-estudo.md`, com uma tabela das cinco confusões mais comuns:
- sorte × placebo;
- sensibilidade × precisão;
- Eq. 9 × Eq. 10;
- a queda de 25% × o limiar de significância;
- o que é do artigo × o que é conta nossa.

**Reflexão:** Ficaram claras duas coisas. O custo líquido em tokens já soma todos os erros da execução, até os que não são do tipo da lição. E o limite de quanto se aceita de piora ainda não foi decidido.

**Tags:** degrau-4, fase-1, quiz, estudo, auto-avaliacao, pr-44
