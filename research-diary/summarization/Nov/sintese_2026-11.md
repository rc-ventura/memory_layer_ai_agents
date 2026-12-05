# Síntese Mensal do Diário — Novembro de 2026

Projeto: Mecanismo de atualização de memória para agentes de IA generativa aplicado a fluxos jurídicos ([PROGRAMA-FOMENTO], Nº [ANONIMIZADO])

*Leitura rápida do mês, semana a semana. Até 4 registros — a reflexão de cada semana, tirada dos arquivos episódicos em `../../Nov/diario_campo_*.md` e apenas organizada aqui. Regenerável. Não duplica o log episódico.*

- **Última regeneração:** 01/12/2026

---

### Semana 1 · 02–06/11/2026 · 8 registros

A semana juntou a apresentação "do erro à memória" e o fechamento da revisão das memórias do sandbox. A apresentação ganhou diagramas editáveis, uma definição para cada destino da taxonomia, 19 fichas por unidade e a ordem dos slides, com textos e números conferidos com apoio de um agente (sem provider definido). Uma observação do tutor mostrou que a lição do retorno das ferramentas de documento só ensinava a evitar uma das duas causas da unidade, e a redação foi corrigida; a unidade continua certa. Dois leitores (agentes, o segundo às cegas) concordaram na causa em 30 de 30 casos para o módulo usado sem import, tanto na memória global quanto na do JoogleAnalytics, e em 26 de 30 para as funções proibidas. Também ficou fechado o teto de economia para a apresentação: 339,0 milhões de tokens nos erros das candidatas, 9,1% do gasto do sistema, cerca de 1.194 tokens por passo. É um teto bruto, que não desconta o custo de injetar a memória.

**Decidido:** a lição do retorno das ferramentas de documento passa a mandar usar `r['result'][0]`, a lista de documentos; as duas memórias de módulo sem import passam no portão de revisão com destino memória, e a do JoogleAnalytics vale sempre junto com a global; o vocabulário dos documentos passa a ser "ambiente da base" e `onde_no_trace`; na apresentação, o estudo de caso vem logo depois de "como investigamos", "como revisamos" vai para o anexo e a eficácia medida fica no fim, antes das decisões.

**Em aberto:** alinhar a lição corrigida no pipeline das bases 1 e 3, marcada como urgente, o que exige rodada nova na base 3 (`b3 #60`); o portão da memória de funções proibidas (fechado na semana 2); a gravação da revisão no catálogo, que ainda não tinha comando; commitar os diagramas, ajustar o slide do erro crítico e escolher o exemplo do slide do contrato de documento; a hipótese, sem leitura dos casos, de que 2 dos 5 erros de "estado perdido" da base 1 são narração executada como código.

---

### Semana 2 · 09–13/11/2026 · 7 registros

*Entradas reconstruídas a partir dos commits.*

A semana teve duas frentes. Na primeira, a memória de funções proibidas passou no portão de revisão e começou a mineração do resíduo da base 3, os erros que nenhuma regra explicava: o resíduo caiu de 565 para 467 erros até 11/11, com regras para conexão perdida em chamada a outro modelo, ferramenta que falha fora do próprio contrato e variável com nome de ferramenta; o agrupador de padrões também foi corrigido. O caso do nome de ferramenta mostrou um erro que o prompt do framework já proíbe e o agente comete mesmo assim, o que pede memória de reforço. O que o interpretador não implementa passou a alimentar o inventário do sandbox, e nasceu a re-entrada: quando uma rodada nova muda os erros de uma memória já minerada, ela volta à investigação. No balde de sintoma não reconhecido, o caso da geração de PDF mostrou que não repetir o erro não significa que o agente corrigiu: ele pode ter desistido sem avisar. Na segunda frente, o experimento que testa se uma memória de fato reduz o erro saiu do plano e teve o desenho da fase 1 aprovado, depois de volumetria na base 3, medida do custo do passo com erro e uma auditoria do desenho.

**Decidido:** variável com nome de ferramenta é erro do agente, com destino memória de reforço e alarme se o erro triplicar; o estouro do limite de tokens fica em observação; os erros de PDF ficam no resíduo com pista de *harness*, e o balde de sintoma não reconhecido fecha sem regra nova; o desenho da fase 1 foi aprovado, com amostra de tamanho fixo e intervalo de confiança, uma etapa de triagem antes de construir o injetor e avaliador cego sem poder de veredito se não houver regra pré-registrada.

**Em aberto:** o piloto e o pré-registro, antes de rodar com agentes reais; o balde de causa não identificada, com 376 erros (fechado na semana 3); a leitura própria do artigo de Miller, já fichado por um agente; as entradas da semana não dizem se a revisão das memórias foi gravada no catálogo (arrasta da semana 1).

---

### Semana 3 · 16–20/11/2026 · 5 registros

A semana fechou a mineração do resíduo da base 3 em 314 erros, 1% dos 30.141 erros da base, partindo de 565. No `invalid syntax` e no número que chega como texto, o que decidiu foi a leitura dos casos e a pergunta sobre quem prometeu o quê: bloco de código que o *harness* colou é falha do *harness*; texto usado em conta é memória, a menos que haja evidência de que a ferramenta descumpriu o contrato. Os 215 erros restantes ficaram no resíduo porque nenhuma categoria teve sinal que um script pudesse observar, e a releitura às cegas, com o mesmo modelo, repetiu a categoria em só 6 de 30 casos. Fechar sem regra nova só se sustenta porque o critério foi fixado antes do resultado. A mineração foi integrada à `main`. O último registro é uma síntese do desenho da fase 1, a partir de um rascunho pessoal que não é documento oficial.

**Decidido:** 17 erros de `invalid syntax` vão para o bloco mal fechado do *harness* e 58 ficam no resíduo; no número que chega como texto, 49 vão para o contrato descumprido pela ferramenta e 37 para memória (na rodada, 46 dos 49 entraram na regra); todo erro de sintaxe com a tag do bloco no código vai para o *harness* nas bases 1 e 3, o que muda um número já publicado da base 1; os 215 ficam no resíduo, cada um com o motivo registrado.

**Em aberto:** conferir os 3 erros que não entraram na regra de contrato e a queda de 58 para 55 no `invalid syntax`; as hipóteses "lista fora do tamanho" e "número inválido"; os 36 casos de texto ou rótulo, que só se reabrem com a resposta crua do modelo; o piloto e o pré-registro da fase 1 (arrasta da semana 2), com as questões de como a memória entra na plataforma, captura do trace, efeito colateral das ferramentas, versão do modelo e sessão nova por repetição; a leitura de Berger e Hsu antes do pré-registro; a PR #44.

---

### Semana 4 · 23–27/11/2026 · 4 registros

A semana passou da análise para o ambiente de desenvolvimento, com o agente espelho de analytics. Começou pelo levantamento do estado do trabalho, seguiu com a implementação da verificação prévia (*preflight*) do *analytics gate*, com testes automatizados, e com o estudo da documentação de criação de agentes, a liberação de acessos, a validação de certificados e a análise dos repositórios. A ordem de implantação mudou: primeiro subir os agentes isolados em dev, depois integrar a verificação prévia ao fluxo final. As liberações de acesso foram o principal empecilho, e a preparação completa do ambiente pode consumir cerca de uma semana de trabalho.

**Decidido:** subir primeiro o agente espelho como agente isolado em dev e só depois retomar a integração da verificação prévia no fluxo final.

**Em aberto:** subir o agente espelho; registrar o agente no banco de dados e as ferramentas que ele pode usar; analisar traces para mapear as ferramentas realmente usadas e os prompts associados; validar no front-end da plataforma.
