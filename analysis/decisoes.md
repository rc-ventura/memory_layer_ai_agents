# Decisões em vigor — o que já foi decidido, para não rediscutir

> **Códigos e siglas** (M1–M6, [1]–[4], S1–S6, `U_…`/`H_…`, Ajuste N, [conferido]/[assistido]): o que cada um quer dizer está no [glossário](glossario.md).

**Para que serve:** um índice de uma página das decisões que valem para todas as análises — regras de trabalho,
organização do método, destinos decididos para cada achado e as decisões de método por data. O **porquê** de cada uma
está no documento linkado; o **histórico** de cada ajuste, no livro-razão ([`pipeline-entre-bases.md`](pipeline-entre-bases.md)).
O que fazer agora **não** fica aqui: está no roadmap de cada análise (o schema deles em [`plano-atual.md`](plano-atual.md)).

**As referências "4.x"** que aparecem nas decisões são do plano antigo; o de-para para o roadmap de cada item está no fim de [`plano-atual.md`](plano-atual.md).

**Regra:** decisão nova entra no fim da seção da data, com uma linha e o link para o porquê; decisão revogada ganha
"revogada em <data> por <link>", nunca é apagada. Até 06/10/2026 estas decisões estavam no §1 do plano atual
(`git show e0335aa:analysis/plano-atual.md`).

---

**Regras de trabalho:**
- **Uma solução por vez:** contexto, solução, argumento com evidência e tipo da mudança; espera a aprovação; executa,
  verifica na base 1, commita e diz o que o Rafael roda no ambiente da base.
- **Regra nova só olhando as duas bases** (livro-razão, Ajuste 7).
- **Leitura por LLM é `[assistido]`** e vale como hipótese; o determinístico é `[conferido]`. Nenhum LLM no caminho da
  classificação.
- **Do ambiente da base só saem** contagens, nomes de papel, ferramenta e modelo, hashes, sim/não, tamanhos, tokens e motivos
  mascarados. Nunca texto de caso nem `exec_id`. **Revogada em 16/10** pela decisão do sigilo, abaixo (só o dado pessoal
  e o conteúdo do cliente não saem).

**Organização:**
- Cada análise com método próprio tem o seu conjunto: notebook + racional + relatório + procedimento (protocolo
  `10`–`12`; falhas silenciosas `13`–`15`; candidatas `06`, `07`, `16`). Onde cada mineração está: a tabela de referência em [`roadmap-transversal.md`](roadmap-transversal.md).
- Três notebooks: visível (a esteira), invisível (falhas silenciosas) e consolidação (a triagem final) → `09`, livro-razão
  Ajuste 12.
- As funções de medida ficam no `base_pipeline.py` (ou `analysis/base_utils.py`); o notebook e o `drill_down.py` chamam
  as mesmas.

**Destinos decididos:**

| Achado | Destino | Porquê / onde |
|---|---|---|
| Resposta final fora do envelope (M1), ferramenta que concorre com o `final_answer` (M2) | sinal de harness; a concorrente: **monitorar, não dar como corrigida** (02/10) | `10` §4, `11` §1.3; `analysis/registros/monitoramento.json` |
| "O risco à resposta está na plataforma" ([4]) | hipótese, não achado | `14` §5; 4.1c |
| Resposta vazia aceita (M5), narração executada como código (M6) | achado de harness / plataforma | `10` §4; 4.9 |
| Surtos da base 1 (modo) e da base 2 (modelo) | não-memória; achado para a plataforma | `10`, `11` |
| `U_tipo_retorno`, `U_campo_inexistente` | continuam candidatas: não nascem de falha silenciosa | `13` §8, `14` §4 |
| `U_campo_inexistente` | sinal de harness nas duas bases | livro-razão Ajustes 5 e 13 |
| `U_verificacao_try_nameerror` (o `try/except NameError` que o prompt instrui e o sandbox não captura) | sinal de harness nas bases 2 e 3; a assinatura na linha que falhou decide antes da posição do passo anterior (13/10) | livro-razão Ajuste 17; relatório da base 3 §7.9–7.10 |
| `json_invalido` do `busca_obf` | dono: o agente (o gesto da `U_repr_colado`); memória **e** sinal de harness; monitorar na base 3 | `13`, `14`; livro-razão Ajuste 12 |
| Família do protocolo, base 1 | fechada | `11` |

**Decisões de método, por data** (o porquê no link):
- **02/10:** ocorrência no balde invisível = a mesma régua do visível (livro-razão Ajuste 12) · erro crítico: investigar
  a chamada que morreu antes de decidir o destino (4.6) · alarme de cobertura mostra a concentração (roadmap #34) ·
  sucesso falso: examinar os 24 candidatos da base 2, em dois eixos (4.1c).
- **05/10, o kit e a investigação:** minerar não é comparar com relatório (a verificação é a auditoria independente em
  paralelo) · nenhuma afirmação sem evidência · sigilo por script (`caso-N`) · a investigação por LLM vem depois do
  determinístico, e o modelo propõe e o script conta · as skills são genéricas → [`kit.md`](../.claude/skills/mineracao-base/referencias/kit.md),
  skill `mineracao-base`. Os Ajustes 14–16 do protocolo → livro-razão.
- **05/10, notebook específico:** só com frequência **e** confiança, sem sorteio, reconfirmado a cada partição; a
  aprovação é do Rafael → `16`, `06` §10 peça 6. (Desde 16/10 a parte específica nova é script; a regra é a mesma →
  livro-razão, Ajuste 20.)
- **06/10, a leitura e o gate:** leitura em duas etapas (aberta → gate da lista → fechada em outros casos, ≥ 20) ·
  "os leitores discordam" não é "não há lição" · o gate do pesquisador · dividir a unidade é resultado normal →
  `06` §10, `16`.
- **06/10, monitorar:** determinístico (`analysis/registros/monitoramento.json`, um só para as pastas de todas as bases;
  `monitorar.py` no passo 0 de toda mineração). Em monitoramento: `U_nome_inventado`, `U_campo_inexistente`, a
  ferramenta concorrente do `final_answer` → `16` § O monitoramento.
- **06/10, o kit:** mora no próprio `.claude/`, versionado; cada mineração tem um nome só (`/mineracao-<assunto>`);
  `investigar` e `propor-notebook` (renomeada `propor-script` em 16/10, Ajuste 20) são skills de chamada manual; o Copilot lê o mesmo `.claude/`, sem cópia →
  [`kit.md`](../.claude/skills/mineracao-base/referencias/kit.md).
- **15/10, gráficos de volume e de taxa não separam destino:** nos gráficos de volume, taxa e custo, **erro é erro** — sem
  linha, marcador ou cor por destino (memória, sinal de harness, infra). O destino de cada erro depende da classificação,
  que muda a cada investigação; um gráfico de volume que dependesse dela teria de ser refeito a cada sinal novo. A
  separação por destino mora nos gráficos de destino (a fatia do orçamento de cada papel por destino; as unidades por
  destino e tipo de memória). A taxa de erro por mês e por papel é, portanto, a taxa de **todos** os erros estruturados →
  base 3, [roadmap](2026-10-trace-law-flow-third/docs/04-roadmap.md) #36.
  **Aplicação à parte 1 do relatório (15/10, #40):** os gráficos por unidade (tokens por unidade, frequência × custo, papel × unidade,
  concentração por papel) trazem **todas** as unidades, sem cor, agrupamento nem texto de destino; só o gráfico de destinos (e o
  orçamento por papel, nas taxas) separam por destino.
  Sem exceção no gráfico de tokens por unidade; a cor desses gráficos é a **família** do erro, com legenda; o destino e o tipo da
  memória (factual · ambiente × experiencial · estratégia, Hu et al. 2025) ficam no gráfico de unidades por destino (#38), que
  entra na parte 1 (#40, gráfico 12).
- **15/10, a linha de base da economia da memória é congelada num registro versionado** *(o papel de "antes" do teste foi
  revisto em 22/12: a linha de base fica como teto e acompanhamento, não como prova; ver 22/12 abaixo)*: o "antes" do teste de compensação
  (teto de economia por papel e unidade, passos por papel, hashes da fonte, das contagens e da rodada; só números, nenhum
  identificador) fica num arquivo em [`registros/`](registros/README.md), no estilo do `monitoramento.json`, e não só na pasta
  de resultados (fora do git, e que pode ser refeita com outro código) → [racionais da base 3 §7](2026-10-trace-law-flow-third/docs/01-racionais.md#7--o-teto-de-economia-e-o-teste-de-compensação-da-memória),
  [roadmap](2026-10-trace-law-flow-third/docs/04-roadmap.md) #39. O arquivo só é criado depois da tabela de tokens por unidade
  e papel (#36, gráfico 9).
- **15/10, a rodada da base 3 passa a guardar os tokens e os erros por unidade × papel, de todas as unidades:** hoje só as
  unidades de memória têm essa abertura por papel, e por isso o gráfico das taxas que divide o orçamento de cada papel por destino
  e o de papel × unidade do painel saem incompletos. Aprovada pelo Rafael (opção A): tabela nova na rodada
  (`consolidacao_unidade_papel_tokens.csv`), com os pendentes como "sem unidade"; os números que já existem não mudam
  (conferido por teste e por hash) e a rodada ganha um identificador novo. **Só entra no código quando a auditoria dos gráficos
  fechar** → [roadmap](2026-10-trace-law-flow-third/docs/04-roadmap.md) #36 (gráfico 9) e #40 (gráfico 4); destrava #39.
- **15/10, cada gráfico do relatório tem um insight único:** se dois gráficos contam a mesma história a partir da mesma tabela,
  corta-se um e o que ele tinha de único passa para o outro. Aplicação: o gráfico de papéis das candidatas (um papel por barra)
  foi cortado da parte 1; o total por papel passa para a margem do mapa papel × unidade e as cores vivas por papel, para a
  concentração por candidata; e o gráfico de erros por unidade e mês (contagem) foi cortado da parte 1, virando o painel da esquerda do
  gráfico de taxa por unidade e mês da parte 2 → base 3, [roadmap](2026-10-trace-law-flow-third/docs/04-roadmap.md) #40, gráficos 4, 7, 8 e 9.
- **16/10, as seis escolhas dos gráficos da base 3** (o porquê de cada uma e o que se perde: [roadmap](2026-10-trace-law-flow-third/docs/04-roadmap.md),
  Plano de evolução, Etapa 1; #41):
  - **taxa de erro por mês: nenhuma faixa de incerteza nem cor** — o título se apoia em meses grandes e o painel de cima já mostra
    o tamanho de cada mês; uma faixa "de livro" seria estreita demais (os erros vêm em sequência na mesma execução) e poluiria;
    só uma frase no "Como ler" sobre o mês pequeno;
  - **taxa por unidade e mês em % dos passos do sistema, com 2 casas** (uma unidade só no relatório); **um mês com menos de 1.000
    passos no sistema** mostra os números mas fica cinza e fora da régua de cor (nenhum erro sai da conta);
  - **prioridade em dois painéis, um insight por painel:** para reduzir erros (todos os tokens em erro) e para memória (o teto: só
    as candidatas);
  - **genealogia: unidade e destino numa coluna só** (são 1 para 1; as arestas gravadas continuam com as cinco colunas); a cauda
    **não** é agrupada (a decisão de 24/09 continua; rever com a figura);
  - **"o que vem depois do erro" de todas as unidades,** por uma tabela só de contagem na rodada (`consolidacao_depois_unidade.csv`),
    com **a unidade do erro seguinte** quando o vínculo está confirmado (a matriz de transição: sequência, não causa); e o
    **perfil sob demanda de qualquer unidade** (`--perfil-investigacao`), marcado como "investigação — não é candidatura", para os
    roteiros de protocolo, crítico, resíduo e timeout;
  - **sem índice de Gini** na concentração de custo.
- **16/10, o arquivo final da memória na base 3 aponta o caso por hash** (esquema 0.2): `step_ref` + `fonte_id` + `rodada_id`
  no lugar de `idx` (a base 3 não tem `idx`). Assim o arquivo sai inteiro, sem a troca por `caso-N`. O `exec_id` vai junto
  (decisão seguinte). Os arquivos 0.1 da base 1 continuam
  válidos → livro-razão, [Ajuste 19](pipeline-entre-bases.md#ajuste-19--o-arquivo-final-da-memória-aponta-o-caso-por-hash-na-base-3-esquema-02); base 3, [roadmap](2026-10-trace-law-flow-third/docs/04-roadmap.md) #44.
- **16/10, o sigilo protege só o dado pessoal e o conteúdo do cliente** (decisão do Rafael, opção 1 entre "liberar o
  técnico" e "liberar tudo"): saem o `exec_id`, o `step_ref`, a mensagem de erro, o código do agente, nomes de variável,
  chamadas de ferramenta e o texto do prompt; não saem nome de pessoa, CPF, CNPJ, número de processo, e-mail, o
  documento, a pergunta do usuário, a resposta entregue a ele e os valores do caso. O `varrer_pii.py` continua
  obrigatório antes de algo sair (sem procurar mais o identificador); a troca por `caso-N` fica opcional. Revoga o
  "nunca texto de caso nem `exec_id`" das regras de trabalho. O arquivo final da memória leva o `exec_id` ao lado do
  `step_ref` → [sigilo](../.claude/skills/mineracao-base/referencias/sigilo.md).
- **16/10, o inventário do sandbox ganha script específico por decisão do Rafael** (a porta da regra de criação que
  dispensa os dois leitores): a lição sai da mensagem de erro, e a confiança é a cobertura da regra, **≥ 95%**, escrita
  antes de rodar → base 3, [`propostas/U_sandbox/racional.md`](2026-10-trace-law-flow-third/propostas/U_sandbox/racional.md),
  [`07`](2026-10-trace-law-flow-third/docs/07-racionais-mineracao-candidatas.md).
- **16/10, a parte específica da mineração é um script, não um notebook:** em `pipeline/especificas/`, com teste na suíte,
  lendo a rodada conferida pelo código do pipeline e com manifesto próprio; fora do hash do código da rodada. A skill
  passa a `propor-script` e o agente a `validador-de-script`. Os notebooks da base 1 continuam como legado → livro-razão,
  [Ajuste 20](pipeline-entre-bases.md#ajuste-20--a-parte-específica-da-mineração-passa-a-ser-um-script-não-um-notebook); `16`, "Como o script roda".
- **19/10, o script do inventário do sandbox está aprovado** (cobertura 99,86% na base 3, encontro 61/61, validador aprovado):
  sai de `propostas/U_sandbox/` para `pipeline/especificas/mineracao_U_sandbox.py`. A divisão da lição em partes e os destinos
  seguem em aberto → [dossiê](2026-10-trace-law-flow-third/propostas/U_sandbox/dossie_base3.md).
- **19/10, a lição do sandbox é dividida por papel e por causa** (decisão do Rafael): a evidência é contada —
  `globals` 2.347 de 2.352 no `ContestacaoCivel`, `get_document_text` 167 de 167 no `OBFCivel`, `pd` 231 de 233 no
  `JoogleAnalytics`, contra `json` em 10 papéis e 10 meses. O racional ganha as partes e o script monta uma memória por parte
  (nova validação). O destino da parte do `globals` (harness) segue como hipótese → [dossiê](2026-10-trace-law-flow-third/propostas/U_sandbox/dossie_base3.md).
- **19/10, a validação de uma memória tem quatro degraus** (decisão do Rafael): candidata (a mineração) → conferida
  (cinco checagens determinísticas: ambiente, conflito com o prompt, repete o prompt, recorrência, uma causa só) →
  revisada (leitura de casos com dois leitores e o gate) → validada (o experimento). Num documento à parte do
  procedimento → [`17`](2026-09-trace-law-flow/docs/17-validacao-memorias.md); livro-razão, Ajuste 24. As 14 do sandbox estão
  no degrau 1 (`b3 #50`).
- **19/10, o piloto do sandbox está fechado** (`b3 #12`): na rodada `aedb9b5db70d6c92` da base 3, 14 memórias (C e E
  globais, B e D por papel) com destino memória e derived-and-checked, registradas no catálogo `registros/memorias.json`
  (transcritas e conferidas contra o inventário: 43 nomes, 1.396 erros). 6 delas têm 1 a 3 erros; a régua
  de memória rara fica para depois, se o Rafael quiser → [dossiê](2026-10-trace-law-flow-third/propostas/U_sandbox/dossie_base3.md) §2d.
- **19/10, a parte E do sandbox vira memória global** (decisão do Rafael, depois da investigação, dossiê §2c): o que
  sobra depois do Ajuste 23 (depuração com `repr`/`.__name__`, outras funções proibidas, a verificação com valor padrão
  que a regra (b) deixou no sandbox) é hábito do agente, sem instrução no prompt. A guidance ganha o jeito permitido
  ("print(type(x))", "str(x)[:n]", "json.loads"); emenda 6 do racional.
- **19/10, o script do sandbox dividido em partes está aprovado** (decisão do Rafael): a emenda 4 (C, B, D, E; uma
  memória por parte; o catálogo), validada pelo `validador-de-script` na revalidação 5 (110 de 110 medidas iguais) →
  [laudo](2026-10-trace-law-flow-third/propostas/U_sandbox/validacao.md). A primeira rodada na base 3 tem de ser
  posterior ao commit `ef36e2c`.
- **19/10, o Ajuste 23 (decisão do Rafael):** o `eval` usado numa função auxiliar que verifica se a variável existe e,
  se não existe, a cria chamando uma ferramenta (`if not _exists('x'): x = ferramenta(...)`) sai de `U_sandbox` e entra em
  `U_verificacao_existencia` (harness), pela mesma regra do Ajuste 21. O `eval(texto)` para converter texto em objeto
  (os 3 dos outros papéis e 6 do ContestacaoCivel) fica no sandbox. Evidência: base 3, 40 de 46 `eval` do ContestacaoCivel
  com a função auxiliar definida no código do passo; nenhum prompt menciona `eval` (base 2) →
  [dossiê](2026-10-trace-law-flow-third/propostas/U_sandbox/dossie_base3.md) §2c; livro-razão, Ajuste 23.
- **19/10, o catálogo das memórias fechadas** (decisão do Rafael): `analysis/registros/memorias.json`, uma entrada por
  memória com destino memória e status derived-and-checked (só conteúdo técnico e o hash do arquivo final, sem os
  casos); montado no passo 9 do `minerar.py` e registrado com `catalogar_memoria.py --registrar`. Uma lição pode ter
  várias memórias (esquema 0.3) → livro-razão, Ajuste 22.
- **19/10, os destinos das partes do sandbox depois do Ajuste 21 (decisão do Rafael):** C (módulo usado sem import,
  656) → **memória global**; B (ferramenta importada como módulo, 212, `OBFCivel`) → **memória do papel `OBFCivel`**;
  D (import fora da lista autorizada, 40) → **memória por papel** (cada papel com a sua lista). A parte E (funções e
  atributos proibidos, 523, concentrada no `ContestacaoCivel`) **fica em investigação antes de virar memória**: se vem
  do prompt desse papel, como a verificação de existência, é sinal de harness → testes `contar_proibidas_linha.py`
  (base 3) e `contar_proibidas_prompt_base2.py` (base 2); [dossiê](2026-10-trace-law-flow-third/propostas/U_sandbox/dossie_base3.md), §2c.
- **19/10, o Ajuste 21 (decisões do Rafael):** (1) a introspecção proibida (`globals`/`locals`/`vars`) usada para
  verificar a existência de uma variável **e que guarda a criação dessa variável por uma chamada** ("se `x` não existe,
  `x = ferramenta(...)`" — o comportamento que a instrução do prompt pede) sai de `U_sandbox` e entra na unidade do
  `try/except`; a leitura com valor padrão (`globals().get('x', padrão)`, espontânea) fica no sandbox — **regra (b),
  condicionada a um teste na base 3**; se o teste não separar, vale a regra só pela linha (a), com as exceções
  registradas; (2) a unidade passa a `U_verificacao_existencia`; (3) o ajuste vale nas três bases; (4) o monitoramento
  (`b3 #28`) é registrado junto, com os dois sintomas; (5) o aviso à plataforma continua adiado (`transversal #7`) →
  [dossiê](2026-10-trace-law-flow-third/propostas/U_sandbox/dossie_base3.md); base 3, [roadmap](2026-10-trace-law-flow-third/docs/04-roadmap.md) #46.
- **20/10, a unidade do sandbox fecha no degrau 3** (decisão do Rafael): as memórias que passam no degrau 2 e vão para
  injeção passam também pela leitura de casos com dois leitores e o gate (degrau 3, skill `mineracao-investigacao`);
  só o degrau 4 (o experimento) fica para as POCs → [`17`](2026-09-trace-law-flow/docs/17-validacao-memorias.md); base 3,
  [roadmap](2026-10-trace-law-flow-third/docs/04-roadmap.md) #50.
- **20/10, o degrau 2 lê os nomes de um campo estruturado** (decisão do Rafael): `validation.nomes` no arquivo final
  (esquema 0.4; `importar`, `usar`, `nao_importar`, `nao_usar`), gravado pelo script específico da mesma tabela que gera
  a guidance, e copiado no catálogo; a lista autorizada de cada papel vem do prompt; a instrução do prompt que induz um
  nome (a verificação de existência) fica no item do `monitoramento.json`; as 14 do sandbox ganham o campo transcrito da
  `description`, marcado, até a próxima mineração → livro-razão, [Ajuste 25](pipeline-entre-bases.md#ajuste-25--o-degrau-2-por-script-e-o-esquema-04-20102026).
- **20/10, o `get_document_text` do OBFCivel é sinal de harness, não memória** (decisão do Rafael): nas 63 execuções do
  papel na base 2 (abr–ago/26, as 4 versões do prompt) e nas 11 da base 1, o prompt cita a função e não a declara como
  ferramenta — o erro vem do prompt, e a memória atual ("chame-as direto") mandaria chamar algo que o prompt não declara
  (se a função existe no executor não foi testado: na base 1 o agente nunca a chama direto; o teste da chamada direta e
  da declaração em outros papéis vai à base 2; hipótese do Rafael: a ferramenta mudou de nome e o prompt não). O import
  de `get_document_text` sai da unidade do sandbox por regra (Ajuste 26, a escrever); o resto da parte B segue memória do
  OBFCivel → [dossiê](2026-10-trace-law-flow-third/propostas/U_sandbox/dossie_base3.md) §2h; base 3,
  [roadmap](2026-10-trace-law-flow-third/docs/04-roadmap.md) #49 (fechado) e #50.
- **20/10, a verificação com valor padrão do ContestacaoCivel é sinal de harness** (decisão do Rafael, por coerência com o
  Ajuste 21): `if 'x' not in globals(): x = '…'` (≈ 124 `globals` + 10 `locals` na base 3, jul–ago/26) é a instrução
  "verifique se a variável existe" cumprida sem caminho dado — o prompt deixa o como em aberto, o agente tenta e o sandbox
  barra. Sai do sandbox por regra (extensão da regra (b) do Ajuste 21, só no papel com a instrução; as ≈ 9 verificações
  espontâneas dos outros papéis ficam), na mesma rodada do Ajuste 26; a memória E deixa `globals`/`locals`/`vars`/`eval`.
  A causa por erro é inferida (a base 3 não guarda o prompt), como no Ajuste 21. A ideia de uma memória "como verificar no
  sandbox" fica como candidata própria → [dossiê](2026-10-trace-law-flow-third/propostas/U_sandbox/dossie_base3.md) §2h;
  base 3, [roadmap](2026-10-trace-law-flow-third/docs/04-roadmap.md) #50 e #51.
  **Complemento (20/10, depois da medição — `contar_introspeccao_linha.py` parte E):** a forma
  do código não separa o ContestacaoCivel dos outros papéis (fora dele aparecem as mesmas formas), e ele tem as quatro
  (cria com valor fixo 52, leitura com valor padrão 14, sem nome entre aspas 33, verifica e não cria 36). Decisão do Rafael:
  **a regra é pelo papel** — toda verificação com `globals`/`locals`/`vars` que a regra (b) deixa no sandbox, **no
  ContestacaoCivel**, vai para `U_verificacao_existencia` (135 na base 3); os 9 dos outros papéis ficam no sandbox, porque
  o prompt desses papéis não tem a instrução (base 2, todos os papéis; base 1) — inferência, sem o prompt na base 3; por
  que esses agentes verificam sem instrução não se sabe ("hábito" seria interpretação). Aceito sem investigar agora porque
  são 9 erros e não viram memória injetada; a investigação de alguns casos fica no `b3 #54`. A regra é o Ajuste 27
  ([livro-razão](pipeline-entre-bases.md)), emenda 8 do racional do sandbox.
- **20/10, as 10 memórias de "import fora da lista" são monitoradas, não injetadas** (decisão do Rafael): a lista de imports
  autorizados já está no prompt de todos os papéis (bases 1 e 2) e as 10 falham em "repete o prompt" no degrau 2; são 40
  erros na base 3 (0,13%), de 1 a 14 por papel. Ficam no inventário do sandbox (os erros não mudam de unidade) e entram no
  monitoramento num **tipo novo, "memória de reforço (repete o prompt)"**, distinto de *sinal de harness* e de *memória rara*
  — as 5 que também falham na régua entram neste tipo, não no de memória rara. Injetar o que o prompt já diz testa outra
  pergunta (o reforço funciona?), documentada como experimento próprio (EX-8 do
  [blueprint](../pocs/blueprint-m1-pocs-minimos.md), com a literatura) → [glossário](glossario.md) (tipos de
  monitoramento); base 3, [roadmap](2026-10-trace-law-flow-third/docs/04-roadmap.md) #50.
- **20/10, o script do sandbox com as emendas 7, 8 e 9 está aprovado** (decisão do Rafael): revalidação 7 do
  `validador-de-script` aprovada — 189 de 189 medidas iguais no ensaio da base 1, encontro com a auditoria 31/31, 7
  memórias no esquema 0.4; cada emenda no mesmo commit do código que a aplica (`c832da3`, `cc27360`). Condição: a
  primeira rodada na base 3 com um HEAD que contenha essas emendas. As três observações do laudo para a base 3: conferir o
  esperado da emenda 8 (135); a ordem das raízes no `nomes` da B; o `destino_decidido_em` pelo título da entrada (feito)
  → [laudo](2026-10-trace-law-flow-third/propostas/U_sandbox/validacao.md), "Revalidação 7".
- **20/10, o monitoramento tem dois níveis** (decisão do Rafael): monitoram-se sempre erros, contados no recorte da
  **unidade** (a tabela do pipeline; `monitorar.py` e `monitoramento.json`, no passo 0 — os sinais de harness) ou no
  recorte de uma **memória** (unidade × parte × papel; o resultado da mineração e o catálogo; `catalogar_memoria.py`, no
  passo 9, compara com a contagem anterior — as memórias raras e as de reforço). O `monitorar.py` não muda: o pipeline não
  etiqueta a parte, e um item no recorte da memória contaria a unidade inteira ou pararia o passo 0 das outras bases. O
  alarme de uma memória só dispara quando a unidade dela é minerada de novo → [`16`](2026-09-trace-law-flow/docs/16-procedimento-mineracao-candidatas.md)
  ("O monitoramento", "Dois níveis"); [glossário](glossario.md) (tipos de monitoramento).
- **20/10, a régua de memória rara se aplica; sobra uma** (decisão do Rafael, fecha o `b3 #48`): das 6 memórias do
  sandbox que falham na recorrência, as 5 de "import fora da lista" já são *memória de reforço* (decisão 3); a
  `U_sandbox.B.RespostaBacen` (1 erro, jan/26) fica **monitorada como memória rara**, não injetada, no nível da memória
  (catálogo). Achado no caminho: `python_interpreter` é ferramenta-base do smolagents só para o `ToolCallingAgent` (o
  `CodeAgent` não a recebe — por isso nunca está no prompt), mas o `CodeAgent` registra cada passo de código como uma
  chamada de ferramenta `python_interpreter`, que volta ao modelo no histórico ("Calling tools: … 'python_interpreter'
  …"; `agents.py` e `memory.py`, smolagents 1.26.0). Hipótese: o agente vê o nome no histórico e tenta importá-lo (34 erros
  no OBFCivel e 1 no RespostaBacen, na base 3). O texto das memórias B com nomes do framework muda no script específico:
  não "chame-as direto", e sim "não importe `python_interpreter`/`tools`/`smolagents`: o seu código já roda no
  interpretador" → [dossiê](2026-10-trace-law-flow-third/propostas/U_sandbox/dossie_base3.md) §2h; base 3,
  [roadmap](2026-10-trace-law-flow-third/docs/04-roadmap.md) #48 (fechado) e #50.
- **20/10, o `monitorar.py` ler a base 3 é item próprio, fora do fechamento do sandbox** (decisão do Rafael): o passo 0
  segue "não conferido" na base 3 (as tabelas dela têm outro formato); o sandbox fecha com os itens registrados, e a
  recontagem automática na base 3 vem com o item do kit → base 3, [roadmap](2026-10-trace-law-flow-third/docs/04-roadmap.md) #52.
- **20/10, a memória E perde a dica "para ler JSON, use json.loads"** (decisão do Rafael, na etapa 5 do fechamento do
  sandbox): a E é global, e o `json` não está na lista autorizada de quatro papéis no prompt da base 1 (OBFCivel,
  RoteadorCivel, managerAgent, ContestacaoCivel) — o degrau 2 do ensaio reprovou a E no ambiente por isso. A dica servia
  ao `eval(texto)`, que foi para a parte F, e a ≈ 5 `__import__('json').loads` do ContestacaoCivel. Fica "Para inspecionar
  um valor, use print(type(x)) e print(str(x)[:n])." (testado no interpretador: funciona); pode voltar se o `json` for
  confirmado em todas as listas → racional do sandbox, emenda 9; dossiê §2h, 9.
- **20/10, as memórias C e E do sandbox se dividem pelo ambiente** (decisão do Rafael, no fechamento do sandbox): (1)
  **C** — uma memória global só leva os módulos que estão em todas as listas autorizadas vistas; os outros (o `pd`, por
  exemplo) viram memória do papel (`U_sandbox.C.<papel>`), com o import escrito, e "não está na lista autorizada deste
  papel" onde o módulo não está; (2) **E** — sai do texto `globals`, `locals`, `vars` e `eval` (o "não chame `globals`"
  brigava com o prompt do ContestacaoCivel: o degrau 2 reprovou a E no conflito, §2g–§2h); os erros desses nomes que
  sobram no sandbox depois dos Ajustes 21, 23 e 27 vão para uma parte própria, **F**, com destino em aberto — a
  população da memória "como verificar no sandbox" (`b3 #51`); E fica com a depuração → racional do sandbox, emenda 9;
  dossiê §2h, 9.
- **21/10, o gráfico do custo da execução (com × sem erro) mostra valores reais, não razões** (decisão do Rafael, ao
  tentar ler o gráfico para a apresentação): a versão de 15/10 normalizava as barras (sem erro = 1×), o que escondia os
  números de que o "4,3×" e o "1,3×" saem e usava duas escalas diferentes; a leitura natural "1,3× = 30% a mais de passos"
  estava errada — são medianas inteiras, 4 passos contra 3 (um passo a mais). Agora cada painel tem as duas barras em
  unidades reais (tokens, 43.774 contra 10.074; passos inteiros, 4 contra 3), a razão escrita ao lado da barra, a média e o
  n de cada grupo; a estatística da barra continua a mediana (a decisão de 15/10 se mantém) → `figuras_taxas.custo_execucao`,
  teste `test_custo_execucao_em_valores_reais`; falta rodar no ambiente da base 3 (`executar.py taxas`).
- **21/10, entra o gráfico de erros e taxa por papel e mês (`taxas_papel_mes.png`; roadmap b3 #37, o papel fixo)** (Rafael, ao escrever o slide da escala: o gráfico por papel não mostra quanto cada papel erra por mês, e o mapa papel × unidade agrupa por unidade). Duas faixas lado a lado, contagem de erros e taxa do próprio papel no mês (erros ÷ passos do papel naquele mês), com a fatia dos erros e a fatia dos passos no rótulo de cada papel — "concentrado" só vale para o papel com mais erros do que passos. Régua de cor linear, não log. Entram também os papéis que erram mais de 2× a taxa global com poucos erros (o AnaliseProcessual não some em "demais"). **Junto, `taxas_papel_entrada.png`:** em que mês cada papel aparece (execuções por papel e mês) e a participação dele nos passos do mês (o mix), com a moldura no primeiro mês — a data de entrada que a taxa mensal não dava. Só código e teste; falta rodar no ambiente da base.
- **21/10, o "`json` sem import" do RoteadorCivel é memória, não harness** (decisão do Rafael): na base 3, o import de
  `json` funciona no papel (218 de 241 erros corrigidos no passo seguinte importando; 129 imports rodaram; 0 "Import of
  json is not allowed"), inclusive com o prompt sem `json` na lista; o erro começa em mai/26, quando o `json` sai da lista,
  mas com volume pequeno antes e queda em ago/26 ainda sem ele — a lista não explica o erro. A C global fica como está. A
  divergência entre a lista do prompt e a do interpretador fica como fato a avisar à plataforma → dossiê do sandbox §2h,
  16–17.
- **21/10, o degrau 2 confere o ambiente pelo que o interpretador aceita, não pela lista do prompt** (confirmado na base 2: 520 de 520 imports de `json` rodam em 808 execuções cujo prompt não o lista; com a base 1, 531 de 531):
  na mesma execução, o prompt não lista o `json` e o `import json` roda (base 1: 11 de 11 passos, em 3 papéis);
  o prompt anuncia um ambiente que não é o real, e o agente segue o real. A checagem de ambiente do `conferir_memorias.py`
  passa a ler a lista do interpretador (mensagem "Authorized imports are: [...]") onde ela existe; a do prompt fica para a
  checagem de conflito. No smolagents, o `CodeAgent` aceita um interpretador pronto (`executor=`), e só o criado por ele
  recebe a lista do agente (`agents.py`, l. 1515 e 1585, v1.26.0; reproduzido com um modelo falso,
  `testar_sandbox_executor_proprio.py`) — o mecanismo da plataforma é hipótese → dossiê do sandbox §2h, 18–21; feito no
  Ajuste 28 (as decisões 1–3 abaixo); aviso à plataforma, [transversal](roadmap-transversal.md) #7.
- **21/10, as 8 decisões do fechamento do sandbox** (decisões do Rafael, uma por vez; plano do fechamento): (1) o que o
  agente pode importar vem da **mensagem de erro do interpretador e dos imports que rodaram sem erro**; sem nenhum dos dois,
  do prompt, com aviso; (2) com mais de uma lista no papel, o módulo tem de estar **em todas** (a reprovação mostra a
  versão e os meses); (3) as funções do Python que uma memória manda usar se conferem por uma **lista testada no
  interpretador**, na mesma mudança (fecha o `b3 #55`); (4) a checagem "uma causa só" sem a classificação de uso é
  **decidida pelo pesquisador, memória por memória, com motivo** ("decidido pelo pesquisador", nunca "passa"; a
  classificação automática vira item do kit); (5) a E fica **liberada da regra da repetição**: o prompt cita `print`, mas
  não avisa sobre `repr`/`dir`/`exec` — alarme falso (registrada em `registros/decisoes_degrau2.json`); (6) a
  **C.CalculoTrabalhista é memória rara** (2 erros, 1 mês): guardada, monitorada, não injetada; (7) a **parte F fica para
  depois**: o sandbox não fecha sem ela, e ela volta quando a maior parte das memórias estiver no degrau 3; (8) o degrau 3
  lê casos **na base 1** para as memórias que têm casos nela e **na base 2** para as que não têm ou têm pouco (**a (8) foi
  revista em 22/10**, abaixo: todas as bases, com prioridade para a base 3) → Ajuste 28
  (1–5); dossiê do sandbox §2h, 22.
- **22/10, as 3 questões que o degrau 2 novo abriu no sandbox** (decisões do Rafael, uma por vez): (1) a C global no
  managerAgent — na base 1 o interpretador do papel mostra uma lista sem `json` e nenhum `import json` rodou — **espera a
  base 3** (o ambiente pela tabela da mineração): sem lista do papel lá, volta para decisão; lista sem `json`, a regra da
  mineração (global = módulos em todas as listas) já resolve; lista com `json`, vale a base 3; (2) a regra de citação do
  degrau 2 **exige a forma do Python** (`nome(` sem espaço, `from nome import`): a prosa do prompt do OBFCivel contava
  como citação de `tools` (Ajuste 28; só o conflito da B.OBFCivel muda); (3) a **B.OBFCivel é memória de reforço**, como
  as D: o prompt do OBFCivel já diz que as ferramentas são funções para chamar direto ("these tools are basically Python
  functions which you can call with code", 4 de 4 versões na base 1) e não libera `tools`/`python_interpreter`/
  `smolagents` — guardada, monitorada, não injetada. As memórias injetadas (e o degrau 3) ficam três: **C, E e
  C.JoogleAnalytics** → dossiê do sandbox §2h, 22.
- **22/10, a memória não injetada fica marcada e vigiada no catálogo** (aprovado pelo Rafael; o desenho de 20/10 no `16`,
  "Dois níveis"): rara → alarme quando passa na régua; reforço → alarme quando triplica; a marcação passa de uma mineração
  para a outra. Aplicado nas 13 não injetadas do sandbox — reforço: as 10 D e a B.OBFCivel; rara: a B.RespostaBacen e a
  C.CalculoTrabalhista → Ajuste 29; dossiê do sandbox §2h, 25.
- **22/10, o degrau 3 do sandbox lê casos de todas as bases, com prioridade para a base 3** (revisão da decisão 8 de
  21/10, decisão do Rafael): a base 1 tem 6, 5 e 0 casos da C, da E e da C.JoogleAnalytics, e a base 2 parece pequena; a
  base 3 tem 423, 317 e 231. Na base 3, até 30 casos por memória, cada um com o passo do erro e os vizinhos (n-1, n+1,
  n+2), sem o prompt, lidos no ambiente pela skill de investigação; nas bases 1 e 2, todos os casos que houver, com o trace
  inteiro (pegam o "importou antes e o nome sumiu" que a janela da base 3 pode não mostrar). Para ler a base 3, a pasta
  dela ganha um `drill_down.py` (tabela, caso, evidencia: o contrato do kit) → dossiê do sandbox §2h, 26. **Revista em
  26/10** (abaixo): sem esperar a cota de IA do ambiente, 10 casos por memória, mascarados e transcritos.
- **23/10, a recuperação depois do erro é contada por trajetória, não por erro, e entra no relatório** (decisão do
  Rafael, ao pedir um sinal de recuperação do sistema inteiro na base 3, que é censo dos erros): o gráfico "o que vem
  depois do erro" da parte 1 conta por erro (uma cascata de 5 erros entra 4 vezes como "errou de novo") e só vê o passo
  seguinte; fica como está, para a pergunta "que erro prende o agente". O novo conta cada papel numa execução uma vez,
  do primeiro erro até o fim do papel: um erro só, cascata, recaída (os três seguidos de nenhum erro estruturado até o
  fim), terminou no erro, limite de passos, indeterminado. Dois gráficos na parte 2: a população (execuções, com o
  denominador das contagens, e papéis com erro) e um por papel (a barra das execuções saiu em 26/10, abaixo). **Por que dá sem o trace completo:** a base 3 tem todos
  os erros de cada papel (a junção confere chave a chave), e as sequências saem dos vizinhos da query (o seguinte errou ou
  não), conferidos par a par. **A numeração não serve de posição:** na base 1, o `step_number` difere da posição do
  ActionStep no papel em 1.749 de 5.781 passos (30,3%) e recomeça em 491 de 1.550 papéis (nova chamada). **Teste com
  resposta conhecida na base 1:** 354 de 354 trajetórias na mesma categoria pelo trace completo e só pelos erros. Lido
  das contagens e da fonte, sem rodada nova → `execucao/recuperacao.py`, `figuras_taxas.recuperacao_*`,
  `validacao/conferir_recuperacao_base1.py`, teste `test_recuperacao_base3`; base 3, roadmap #56; rodado no ambiente da base
  em 26/10.
- **23/10, a genealogia vira duas figuras, e a da decisão começa na assinatura** (decisão do Rafael): família e
  assinatura (o sintoma) e mecanismo, unidade e destino (a decisão) são análises diferentes e não ficam numa figura só.
  **Por que a assinatura entra na decisão e a família não**, medido nas arestas (ensaio da base 1, 20/10): família →
  assinatura é uma árvore (nenhuma assinatura em duas famílias) e vai para um censo em barras; assinatura → mecanismo
  diverge e converge (11 de 21 assinaturas se abrem em mais de uma causa, 10 de 21 causas recebem mais de uma assinatura)
  — é a única passagem com cruzamento, e sem ela o Sankey da decisão seria uma árvore; mecanismo → unidade só converge
  (por construção: o dicionário causa → unidade); unidade → destino segue reto (D4 de 16/10, uma coluna só). O erro
  estruturado é o evento que flui pela figura; a assinatura é o rótulo do sintoma dele. **O recorte por unidade**
  (`execucao/figuras_genealogia.py --unidade U_sandbox`, fora do `executar.py` porque ele entra no hash de código) é exato porque cada causa vai para uma unidade só; o script recusa se
  isso deixar de valer. A cor da figura da decisão, nesta versão, era o destino (revista em 26/10, abaixo). A versão de
  22/10 (decisão = mecanismo → unidade, sem a assinatura) foi revertida → painel, `execucao/figuras_genealogia.py`, teste
  `test_genealogia_figuras_base3`; base 3, roadmap #57; rodada no ambiente da base em 26/10 (pintada pelo destino).
- **26/10, a memória C do sandbox exclui o managerAgent** (decisão do Rafael, depois da ida ao ambiente de 26/10): na base
  1, a lista do interpretador do managerAgent é a padrão do smolagents, sem `json`, e nenhum `import json` rodou ali; a
  base 3 não tem lista dele e tem 0 erros da C nesse papel (1 execução com algum erro no período). Excluir não perde nada
  que se veja e evita o único risco que a evidência aponta. Nos outros papéis a C fica: o interpretador aceita `json` em
  todos os vistos, e o bilhete é um lembrete, com a mesma causa (esquecimento) onde o prompt lista o `json` e onde o omite.
  Para valer, a memória precisa de um alcance "global, exceto papéis": feito no catálogo (`nao_vale_em`, Ajuste 30, o
  jeito B, escolhido pelo Rafael em 26/10 — sem mexer no esquema, para não exigir rodada nova) → dossiê do sandbox §2h, 27–28.
- **26/10, "uma causa só" passa nas três memórias do sandbox que vão para o agente** (decisões do Rafael, uma por vez):
  a **C** (esquecimento; 0 de 423 importados antes, import nunca barrado); a **C.JoogleAnalytics** (esquecimento, 0 de 231;
  nota: em 77% o passo seguinte dá outro erro — o degrau 3 anota qual); a **E** (inspeção, 92% dos 317; nota: os 8% de outros
  usos são funções barradas, o "não chame" continua certo). Gravadas em `registros/decisoes_degrau2.json` pelo
  `conferir_memorias.py --decidir` → dossiê do sandbox §2h, 27.
- **26/10, a cobertura das regras vira duas barras** (decisão do Rafael, ao ver o painel da base 3 no ambiente da base): a figura de um motivo por barra confundia (nove barras, a maior com 87% dos erros, e os pendentes espalhados
  em quatro). Agora: cobertos (a regra tem a evidência para decidir; na base 3, 29.392 de 30.141, 97,5%) e pendentes
  (falta dado na extração; 749), com os maiores motivos dos pendentes em texto embaixo da barra; a lista inteira continua
  na tabela do painel. Lido da rodada, sem rodada nova → `execucao/painel.py` (`figura_cobertura`).
- **26/10, a recuperação da população fica só com os papéis com erro, e o limite de passos ganha cor própria**
  (decisão do Rafael da base 3): a barra das execuções (28,4% de 71.881 tiveram erro) repetia o
  funil e saiu; o número de execuções com erro vai para o título. Fica por papel, e não por execução, porque a
  recuperação acontece no laço de um agente e o gráfico seguinte é por papel; na base 3 quase não muda (20.442 papéis
  com erro para cerca de 20,4 mil execuções com erro). O limite de passos era preto e se confundia com o verde-escuro
  de "um erro": agora é vermelho (`#e5383b`), da família de "terminou no erro" — os dois são "não se recuperou"
  (validador de paleta: daltonismo e visão normal passam). Leitura que não vale: "seguiu sem erro até o fim" não é
  "entregou a resposta final" → `figuras_taxas.recuperacao_populacao`, `recuperacao.CATEGORIAS`.
- **26/10, o degrau 3 do sandbox não espera a cota de IA do ambiente** (decisão do Rafael; a cota volta em 30/10): regras
  contadas sobre a população inteira de cada memória (só números e categorias) e **10 casos por memória** (não 30: a
  leitura vira confirmação das regras), **mascarados** (código e mensagens de erro, com textos, comentários e números
  trocados; sem a saída do modelo nem as observações; varredor antes de imprimir) e **transcritos**, lidos aqui; no
  dia 30, os dois leitores no ambiente conferem as regras. Não é exceção à regra de sigilo de 16/10: só sai conteúdo
  técnico → `pipeline/validacao/degrau3_sandbox.py`; dossiê do sandbox §2h, 30.
- **26/10, a cor da genealogia da decisão: a família, e também o destino em figura separada** (decisões do Rafael):
  primeiro, a figura passa a ser pintada pela **família do erro** (a cor do censo, 10 cores da paleta; a fita mantém a cor
  do começo ao fim), com o destino escrito na última coluna: no recorte de uma unidade, que tem um destino só, a cor do
  destino deixava tudo de uma cor, e a família mostra de que tipo de erro vem o que termina em cada decisão (no `U_sandbox`
  da base 1, os 16 erros são todos de Ambiente & sandbox). Depois, a figura inteira sai **também pelo destino**, numa
  figura separada: `genealogia_decisao.png` (família) e `genealogia_decisao_destino.png` (destino). Cada figura tem uma
  variável só na cor; as duas paletas reusam o azul e o laranja com sentidos diferentes, por isso nunca na mesma figura.
  O recorte por unidade é só pela família → `execucao/figuras_genealogia.py`; base 3, roadmap #57; a versão pela família
  falta rodar no ambiente da base.
- **29/10, pré-destino × destino** (decisão do Rafael): o que a triagem entrega antes da investigação (candidata a memória
  com o tipo da lição, harness / infra, resíduo, crítico, sem recorrência) passa a se chamar **pré-destino**; **destino** é
  só a decisão depois da investigação, do pesquisador, com evidência. Os gráficos de volume (`destinos`,
  `unidades_destino_tipo` e a genealogia pelo destino) mostram pré-destino; o rótulo do gráfico é de quem apresenta, e o
  arquivo e o código não mudam. **Nada muda no pipeline:** o destino já fica "em aberto" até a mineração
  (`destino_mineracao`), e `base_pipeline.py`, `mineracao_observada.py` e `genealogia_sankey.py` entram no hash da rodada.
  O sinal de harness segue na triagem como pré-destino híbrido (fora das candidatas, o teto de economia não conta como
  memória o que já se decidiu ser harness). Na base 3, em 29/10, o destino está decidido para o `U_sandbox` (kit) e para
  duas unidades de harness com evidência própria; as decisões das bases 1 e 2 são evidência prévia, não herdada
  (Ajuste 7) → [racionais da base 3 §8](2026-10-trace-law-flow-third/docs/01-racionais.md#8--pré-destino-e-destino-29102026),
  [glossário §9](glossario.md#9--pré-destino-e-destino-29102026).
- **30/10, a quinta checagem do degrau 2 (uma causa só) é decisão do pesquisador, confirmada no degrau 3; `causas` na
  granularidade da lição da memória** (decisão do Rafael): nenhum script de mineração grava o campo `causas`, então a checagem
  sai "não verificável" e o pesquisador a decide com a evidência registrada em `decisoes_degrau2.json`. Fazer o script que
  minera gravar as causas seria circular (a checagem só confirmaria que ele concorda consigo mesmo), então a confirmação
  independente é a leitura do degrau 3, que registra `causa` e `licao` por caso. Quando a checagem for automatizada,
  **`causas` será registrada na granularidade da lição da memória**: a lição é o que a memória carrega, e a unidade agrupa várias causas
  com a mesma lição; causas com a mesma lição levam o mesmo rótulo e não reprovam. Assim o `conferir_memorias.py`
  (que falha com mais de uma causa distinta) fica como está e passa a concordar com o doc 17 (que define a falha por
  lições diferentes). A regra de classificação nasce da investigação (leitura aberta, segundo leitor, `testar_regra.py`)
  e a auditoria independente a recalcula no encontro. Se `causas` virar campo do esquema, o `esquema-memoria.json` está na
  lista do hash da rodada → [doc 17](2026-09-trace-law-flow/docs/17-validacao-memorias.md), base 3, roadmap #59.
- **30/10, "lição" para a unidade e para a memória; "conserto" sai como termo** (decisão do Rafael; **revista no mesmo dia**:
  a primeira versão separava "lição" (unidade) de "conserto" (memória)). Os slides do degrau 3 perguntam "que lições aparecem
  nos erros?" e "o pesquisador aprova a lista de lições?"; um termo só evita que o slide e o dossiê falem de coisas
  diferentes, e a coluna `conserto` do roteiro `candidata` (L3, o que o agente fez depois do erro) deixa de colidir com um
  termo do glossário. A **lição da unidade** é a ideia geral; a **lição da memória** é a instrução específica de uma parte,
  com escopo e destino (`correction_guidance`); a quinta checagem do degrau 2 é "é uma lição só?". **Nada muda no código nem
  no esquema** (`correction_guidance` e o `esquema-memoria.json` estão no hash da rodada); vale para os textos novos, os
  slides e as legendas → [glossário §10](glossario.md#10--lição-30102026-revista-no-mesmo-dia).
- **30/10, a memória C.JoogleAnalytics do sandbox só vale junto com a C** (decisão do Rafael, a escolha B, depois do
  degrau 3 no ambiente): no JoogleAnalytics a linha que falha usa `pandas` e `json` sem importar nenhum
  dos dois (`json` na instrução em 231 de 231; sem import no passo nem no anterior em 225; 99 caem no `json` depois de
  importar só o `pandas`). O bilhete "import pandas as pd" corrige só o primeiro erro, e o segundo é o da C, que vale no
  papel. O texto fica como está (a escolha A, os dois imports no bilhete, pediria mineração nova para repetir o que a C já
  diz); a dependência fica escrita no catálogo (`vale_junto_com`, Ajuste 31), que avisa se a C deixar de chegar ao papel →
  dossiê do sandbox §2h, 31.
- **31/10, a parte F do sandbox vai inteira para o `b3 #51`** (decisão do Rafael, a escolha (a), depois da contagem e da
  leitura de 10 casos no ambiente): os 37 erros (`globals` 18, `eval` 14, `locals` 4, `vars` 1; 25 no
  ContestacaoCivel) são, na maior parte, a mesma lição do `#51` — verificar se uma variável existe com um nome que o
  sandbox barra (5 de 10 casos; 1 `eval` de texto; 3 sem ver para quê). O sandbox fecha a F como movida, sem regra nem
  rodada nova. **Nota para o `#51`:** uma memória "use `except Exception`, nunca `except NameError`" contrasta com o prompt
  novo do ContestacaoCivel (ago/26, base 2: manda `try/except NameError`), então ali a parte deve sair harness; nos papéis
  sem a instrução não há contraste → dossiê do sandbox §2h, 32.
- **03/11, a lista de categorias dos dois leitores do degrau 3 do sandbox é aprovada sem ajuste** (decisão do Rafael): `causa`,
  `tambem_json` (só na C.JoogleAnalytics), `conserto` e `licao_livre`, como estão no roteiro → `propostas/U_sandbox/degrau3_leitores.md`
  da base 3; dossiê do sandbox §2h, 33.
- **04/11, antes de aprovar o texto da memória C, ler os 3 casos de `datetime`** (decisão do Rafael): a amostra da C não trouxe
  nenhum, e o texto manda importá-lo → dossiê do sandbox §2h, 36; roteiro em `degrau3_leitores.md` da base 3.
- **04/11, o vocabulário dos documentos** (decisão do Rafael): o lugar onde as bases 2 e 3 estão se chama **ambiente da base**; a
  evidência cita data e comando, sem identificar de onde veio a transcrição; a coluna da leitura dos casos é `onde_no_trace`.
  Arquivos com hash registrado ficam como estão até a próxima mudança neles (a rodada da base 3 e o manifesto do kit dependem deles).
- **04/11, a memória C passa no gate do degrau 3** (decisão do Rafael): o texto fica como está, "Importe antes de usar: import json,
  import re, import datetime.", com destino memória → dossiê do sandbox §2h, 37 e 38.
- **04/11, a memória C.JoogleAnalytics passa no gate do degrau 3** (decisão do Rafael): o texto fica como está, "Importe antes de
  usar: import pandas as pd.", com destino memória e sempre junto com a C → dossiê do sandbox §2h, 39.
- **09/11, a memória E passa no gate do degrau 3** (decisão do Rafael): o texto fica como está ("Não chame: repr, dir, exec,
  \_\_import\_\_, bytes, open, hash; Não acesse: \_\_name\_\_, \_\_class\_\_, \_\_doc\_\_, \_\_len\_\_. Para inspecionar um valor,
  use print(type(x)) e print(str(x)[:n])."), com destino memória. A causa se sustenta em 27 de 30 casos depois de reler as 2
  discordâncias; as definições que faltaram (`inspecionar_valor`, `corrigiu_a_licao` × `contornou`) entram no roteiro antes da
  próxima leitura → dossiê do sandbox §2h, 41 e 42.
- **09/11, o fechamento da unidade sandbox (`U_sandbox`, base 3)** (decisão do Rafael; a decisão geral, que junta as
  anteriores). **O erro:** o agente usa no interpretador do sandbox um nome que ali não existe ou é barrado (módulo sem
  import, função ou atributo proibido, ferramenta não declarada). Na base 3 são 3.653 erros em 16 papéis e 10 meses, com
  a lição tirada da própria mensagem (cobertura 99,86%). **A divisão:** 70% (2.553) é conserto do harness, no prompt ou
  na ferramenta (verificação de existência, ferramenta não declarada), e vai para o monitoramento; 30% (1.100) são lições
  que o agente pode aprender, divididas pelo ambiente em 16 entradas no catálogo. **O que vai para o agente: 3 memórias,
  971 erros, todas no degrau 3 (revisada):**
  - **C** (global, menos o managerAgent): "Importe antes de usar: import json, import re, import datetime." · 423 erros ·
    causa confirmada em 30 de 30 casos e nos 3 de `datetime` · gate em 04/11;
  - **C.JoogleAnalytics** (só no JoogleAnalytics, sempre junto com a C): "Importe antes de usar: import pandas as pd." ·
    231 erros · causa em 30 de 30; a linha que falha esquece o `pandas` e o `json` · gate em 04/11;
  - **E** (global): "Não chame: repr, dir, exec, \_\_import\_\_, bytes, open, hash; Não acesse: \_\_name\_\_, \_\_class\_\_,
    \_\_doc\_\_, \_\_len\_\_. Para inspecionar um valor, use print(type(x)) e print(str(x)[:n])." · 317 erros · causa em 27 de
    30 · gate em 09/11.

  **Como chegaram lá:** degrau 1 pela mineração por script (61 medidas iguais à auditoria independente); degrau 2 pelas
  cinco checagens (`conferir_memorias.py`, com o prompt das bases 1 e 2 e o ambiente da base 3); degrau 3 por dois
  leitores às cegas (`6.1 luna` e `5.3 codex`, os mesmos nas três), 30 casos por memória, concordância por script, as
  discordâncias relidas e o gate do pesquisador sobre o texto e o destino; gravado no catálogo com
  `catalogar_memoria.py --revisar` (Ajuste 32). **O que fica fora:** as outras 13 entradas seguem monitoradas, não
  injetadas — 11 de reforço (repetem o prompt; as D e a B do OBFCivel) e 2 raras (abaixo da régua de 3 execuções em 2
  meses), com os gatilhos no catálogo; a parte F (37 erros de `globals`, `eval`, `locals`, `vars`) vai para a memória de
  verificação de existência (`b3 #51`), junto com o `dir()` usado para o mesmo fim. **Os limites:** o degrau 3 mede se a
  causa é a suposta, não se a memória funciona — isso é o degrau 4 (`b3 #39`, o teste de compensação); a base 3 só
  guarda erros, então o que o agente fez depois sai do passo seguinte, não da execução inteira; as definições que faltaram
  na leitura da E estão no roteiro. **Em aberto, fora do fechamento:** `b3 #51` (verificação de existência) e `b3 #61`
  (os erros que vêm depois do import) → dossiê do sandbox §2h, 27–42; roadmap da base 3, #50.
- **09/11, os arquivos com hash também mudam o vocabulário** (decisão do Rafael): os 8 arquivos que ainda usavam
  o vocabulário antigo (seis da base 1, no manifesto do kit; dois da base 3, na lista de hash da rodada) passam a
  dizer "ambiente da base", aceitando gerar o manifesto de novo e rodar uma rodada nova da base 3 → Ajuste 33.
- **09/11, os scripts de uso único vão para `historico/`** (decisão do Rafael): os 13 que rodaram uma vez para medir ou
  reproduzir um achado e que nada no pipeline chama — na base 3, os 5 `testar_sandbox_*`, `contar_filtro_nulo`,
  `contar_mensagens_longas`, `contar_primeiro_passo_nome`, `indexar_string_trace`, `inspecionar_parquet` e
  `simular_regra_assinatura` (para `pipeline/validacao/historico/`); na base 2, `replicar_ajuste17` e `replicar_ajuste21`
  (para `scripts/historico/`). Não são apagados, porque cada um é o comando que reproduz um achado citado; os caminhos nos
  docs e o caminho interno de cada script foram corrigidos. Nenhum está na lista de hash.
- **09/11, a regra do ambiente da base no `AGENTS.md`** (decisão do Rafael): no ambiente da base, o agente não edita arquivo da
  lista de hash da base 3 nem o `manifesto.json` do kit para contornar um erro; para e traz o erro (a causa costuma ser um
  clone desatualizado ou uma rodada de antes de uma troca de nome, como a da unidade `U_verificacao_existencia`). Rodar o
  pipeline e gerar figuras lá é esperado; mudanças de exibição só em arquivos fora da lista; toda mudança feita lá volta ao
  repositório no mesmo dia. Os rótulos de exibição fora da lista de hash viram o `b3 #63`.
- **10/11, o padrão do resíduo: o endereço de memória é mascarado e a frase é cortada depois da máscara** (decisão do
  Rafael, A + B, depois da simulação na base 3): o mesmo erro deixa de virar um padrão por execução (o `LayoutError`, de 13
  padrões para 1, que passa a recorrer). O `KeyError` do pandas junta-se ao `KeyError: <q>` (toda mensagem de `KeyError`
  vem entre aspas), e a pergunta de leitura R1 confere se é um erro só. Nenhuma unidade, candidata ou decisão de balde muda
  → livro-razão, Ajuste 34; racional do resíduo (`18` §2).
- **10/11, a conexão perdida na chamada aninhada a outro agente vai para a `H_infra_llm`** (decisão do Rafael, só o grupo
  rede e API do resíduo da base 3, 33 erros): a linha que falhou chama um `orquestrador_*` e a conexão caiu
  (`APIConnectionError`/`APIStatusError`). Separa-se na causa e agrupa-se na correção: submecanismo próprio,
  `conexao_llm_aninhada`, e a mesma unidade, porque a correção é a mesma (retry com backoff). Não se abre unidade para
  causa que a base não mostrou. Os outros grupos do resíduo voltam um por vez, cada um com a sua aprovação
  → livro-razão, Ajuste 35.
- **11/11, a ferramenta que sai do próprio contrato vai para uma unidade nova, a `H_contrato_ferramenta`** (decisão do
  Rafael, só o grupo da ferramenta do resíduo da base 3, 16 erros): `None` fora do esquema da ferramenta (11), Traceback
  vazado (2) e "nenhum documento encontrado" sinalizado como exceção (3). Três submecanismos, uma unidade, porque a
  correção é a mesma e é da ferramenta. A ausência de dado também entra: nas falhas silenciosas ela chega como resposta
  vazia, aqui como exceção — a diferença é a semântica de erro da ferramenta. Dono, SLA e medição semanal ficam fora do
  pipeline (decisão da organização) → livro-razão, Ajuste 36.
- **11/11, a "recusa do LLM" do resíduo da base 3 fica em observação** (decisão do Rafael; 5 erros, 2 execuções,
  abril, chamada aninhada ao `orquestrador_papel`): é o estouro do limite de tokens de entrada (285.148 contra 272.000)
  que o litellm rotula `ContentPolicyViolationError`, não recusa de conteúdo. Retry não resolve (a mesma entrada volta);
  abaixo da régua e sem unidade que caiba. Continua no resíduo com este motivo; volta se reaparecer → livro-razão,
  Ajuste 35 ("O que ficou aberto").
- **11/11, a saída "cobertura" do resíduo passa a se chamar "em observação"** (decisão do Rafael): o nome vinha do
  alarme de cobertura e não dizia o que acontece com o erro. Em observação, o erro continua no resíduo, contado em toda
  rodada, com o motivo escrito aqui, e volta à fila se passar na régua. A saída também passa a valer para a causa
  conhecida abaixo da régua sem unidade que caiba. O alarme automático (um item no `monitoramento.json` por padrão em
  observação) depende de o `monitorar.py` ler as tabelas da base 3 (b3 #52) → procedimento do resíduo (`19`, "Quando um
  padrão termina"), racional (`18`).
- **11/11, o nome de ferramenta usado como variável é erro do agente e memória de reforço, não sinal de harness**
  (decisão do Rafael; 49 erros da base 3, 0 nas bases 1 e 2): o agente dá a uma variável o nome de uma ferramenta
  (`final_answer = {...}`, 37 no OBFCivel; `resposta_final`, 4; `calculo_*`, 5) ou de uma função embutida do
  interpretador (`exp`, 2), e o interpretador barra. Unidade nova `U_nome_ferramenta_como_variavel` (factual ·
  ambiente). **Não é sinal de harness:** o harness faz o certo — o prompt proíbe (a regra 7 do prompt padrão do
  smolagents, "Don't name any new variable with the same name as a tool: for instance don't name a variable
  'final_answer'", em 1.550 de 1.550 prompts na base 1 e em 100% dos 4 papéis na base 2), o interpretador protege e a
  mensagem explica; nenhum prompt induz (0 atribuições). A origem no framework não decide (o dev mantém o modelo padrão
  e poderia mudá-lo; a regra do `<code>` também é do framework e é harness): decide quem corrige, e não há defeito do
  lado do harness. **Não é memória nova:** a memória repetiria a regra 7 → **memória de reforço**, monitorada, não
  injetada (como as do "import fora da lista", 20/10). Nos gráficos de destino a unidade aparece como candidata (erro do
  agente); o reforço é decidido na mineração. O alarme de reforço ("triplicou") espera o b3 #52. Notas, sem mudar o
  destino: a taxa do OBFCivel subiu de 0,4% (abr–jun) para 1,8% (jul–ago) das execuções com erro, sem causa medida (a
  base 3 não tem prompt e a versão do agente é sempre "0"); o RespostaBacen declara uma ferramenta `resposta_final`, o
  nome mais natural para a variável da resposta; em 32 dos 49 o passo seguinte também falha (qual erro, ainda não
  contado) → livro-razão, Ajuste 37.
- **12/11, a sintaxe que o interpretador não implementa vai para o inventário do sandbox, não para uma unidade nova
  nem para a do `next()`** (decisão do Rafael; 47 erros da base 3, 1 na base 1): `{**x}` num dicionário (a mensagem
  "NoneType is not supported", 21 de 21), `:=` (13), `global` (11), `nonlocal` (1) e `raise` sozinho (1). Python
  válido que o interpretador recusa da 1.15 à 1.26 do smolagents (`validacao/testar_sandbox_construtos.py`); o prompt
  não avisa (0 de 1.550 na base 1). **Erro do agente, não harness:** ele não tem como saber antes do erro e, depois da
  mensagem, larga a construção no passo seguinte em 46 de 47 (38 já dão certo) — o conhecimento é aprendível, e o que
  falta é levá-lo à próxima execução. **Inventário, não unidade nova:** a correção é a mesma ("o ambiente não roda X;
  use Y"), e a diferença de causa (limite permanente, não política configurável) fica no submecanismo
  `sintaxe_nao_suportada`. **Não a unidade do `next()`:** o `next()` sobre gerador é defeito de versão antiga (falha até
  a 1.20 e funciona da 1.21), estas construções falham em todas. **O `global` não é a instrução de verificação do
  ContestacaoCivel** (a suspeita, pelo papel e pelo mês): 0 de 11 funções com `global` testam a variável e a preenchem
  com o retorno de uma chamada, 0 têm nome de verificação, 1 usa `globals()`/`except NameError`; o `raise` sozinho não
  está num `except NameError`. **Fora:** o "Cannot unpack non-tuple value" (2 erros, 1 execução) falha também no Python
  normal; fica no resíduo. Os picos de julho (`:=` no RoteadorCivel, `global` no ContestacaoCivel) seguem sem causa
  medida (a versão do agente não muda neles) → livro-razão, Ajuste 38.
- **12/11, a re-entrada: uma unidade já minerada que muda volta à investigação, só pelos erros novos** (decisão do
  Rafael, depois da pergunta "o que acontece com os erros que entram numa unidade já minerada?"): eles contam na
  unidade e no destino dela, mas não entram em nenhuma memória do catálogo até uma parte da lição os cobrir. Passo
  idempotente, por script (`especificas/reentrada.py` da base 3): a foto da mineração (`erros_lidos.csv`, com
  `step_ref` e `memoria_id`) contra a rodada nova, lida pela mesma parte específica; o delta pelo `step_ref`; a
  cobertura de cada erro novo (memória no catálogo, parte decidida sem memória, parte nova, sem parte); os estados
  (igual, cresceu coberto, descoberto, encolheu, mudou de parte, revisar). Roda no fim de todo Ajuste e antes de
  minerar de novo uma unidade com memória; o descoberto vira investigação **só do delta** e, se pedir parte nova, uma
  emenda pré-registrada ao racional da lição com os degraus só para ela. **Em aberto:** a régua de `revisar` (20%,
  proposta) e a parte nova do inventário do sandbox para os 47 erros do Ajuste 38 (b3 #64) → procedimento `16`,
  "Re-entrada".
- **12/11, a re-entrada se investiga quando o balde do resíduo fecha, não a cada Ajuste** (decisão do Rafael): o
  `reentrada.py` continua rodando depois de todo Ajuste (é barato e mostra o descoberto), mas a investigação dos
  descobertos e as emendas às lições mineradas esperam o balde em questão (hoje, "sintoma não reconhecido") ter
  destino para todos os grupos. Porquê: os erros novos de uma unidade já vêm investigados pelo grupo do resíduo que os
  levou (ex.: os 47 do Ajuste 38), e outros Ajustes do mesmo balde podem levar mais erros à mesma lição; uma emenda
  por lição, no fim, roda os degraus uma vez só (b3 #64).
- **13/11, o que sobrou do balde "sintoma não reconhecido" (44 erros): só o PDF vai à investigação; o resto fica no
  resíduo com motivo, sem Ajuste** (decisão do Rafael, depois de medir a recorrência por grupo e de o agente do ambiente
  testar a tabela de decisão; rodada `c2e5e8b31f297d21`). Régua: ≥ 3 execuções e ≥ 2 meses
  (`validacao/contar_recorrencia_sintoma_residuo.py`). **Investigar:** o PDF (13 erros, 12 execuções, fev a abr, papel
  AgenteEstruturador; o `LayoutError` vem de uma de duas ferramentas, e o agente conserta no passo seguinte em 13 de
  13) — recorre sozinho, é o único. **Ficam no resíduo:** dado de tipo errado ou conta (7: 5 padrões, 5 funções, 2
  papéis), etapa já executada (3: 3 padrões; os 300 mil tokens são de um passo só, não do grupo) e sem nome (3: 2
  funções, 2 papéis) — passam só somando, são sacolas de mecanismos diferentes; arquivo não achado (2), desempacotar
  (2) e planilha (1), por baixo volume. **Em observação:** o texto terminado em barra (8: só agosto, só
  ContestacaoCivel, só a versão v1, 7 funções diferentes) e a recusa do LLM (5; decidida em 11/11): passam na régua se
  aparecerem em outro mês. Nenhum dos grupos tem erro nas outras unidades nem no outro balde (salvo 1 "sem nome" na
  causa não identificada), então o tamanho deles é o dos 44. O agente do ambiente rotulou três grupos como "a
  evidência contradiz"; os números (heterogeneidade) apoiam deixá-los no resíduo, e é assim que a decisão os lê.
  **Pistas para o resíduo de causa sem regra:** o papel ContestacaoCivel concentra 99 dos 420 erros do resíduo em
  julho e agosto (24%), mais de 99% na versão v1 (a versão não explica; falta medir se é só volume); em 2 dos 3 erros
  de "etapa já executada" a linha que falhou chama `RuntimeError(...)` (o código do passo levanta o erro: conferir no
  prompt do papel). → b3 #5.
- **13/11, o PDF fecha no resíduo, com uma pista de harness, sem unidade nem Ajuste** (decisão do Rafael, opção 1 de
  três, depois da leitura dos 13 casos no ambiente, `[assistido]`, um leitor). A leitura: o conteúdo da linha grande
  vem de variável de passo anterior em 10 e é escrito no próprio passo em 3 (o tipo não se viu em 7); a tabela é
  sempre a de 5 colunas (2 a 14 linhas), com a linha mais alta de 690 a 8058 pontos para 716,5 disponíveis; nos 9 em que
  a ferramenta volta, 4 encurtam o texto e 5 mudam outra coisa sem relação com o tamanho (nenhum divide, trunca, remove
  ou troca o formato); dos 4 `final_answer`, 2 admitem que não geraram o documento e 2 não o mencionam (**nenhum afirma
  que gerou**: a falha silenciosa no sentido forte não aparece). Fecha no resíduo porque a causa é mista (3 de texto
  escrito pelo agente, 10 de origem não determinada), a leitura de um leitor deixou o tipo sem ver em 7 e o ganho é
  pequeno (13 erros, um papel sem atividade depois de maio, cerca de 80 mil tokens). **Pista de harness, para quem
  cuida da ferramenta:** `orquestrador_eletronico` (8) e `orquestrador_papel` (5) levantam `LayoutError` quando a linha
  mais alta da tabela passa da página; a correção natural é na ferramenta (partir a linha ou tratar o erro). **Não é
  unidade:** a evidência é mista e não há reparo único que o agente aprenda. Dois cuidados da leitura: o "sem medir o
  tamanho no meio, 11 de 13" do agente é consequência de só 2 casos terem passo no meio, e o "falha silenciosa apoia,
  2 de 4" veio de uma redação minha do prompt ("ou nem menciona a falha" × a categoria lida, "não menciona o
  documento"). **O balde "sintoma não reconhecido" fecha:** os 44 têm destino (decisões de 11/11 e 13/11) e nenhum
  vira Ajuste. Isso libera a re-entrada (decisão de 12/11): a emenda ao racional do sandbox com a parte nova (b3 #64).
- **14/11, balde "causa não identificada" (376): o valor numérico em texto (86) vira ajuste de regra em
  `U_tipo_retorno` e o `invalid syntax` (75) vai à leitura** (decisão do Rafael: "para a A faz sentido"; "invalid
  syntax vale a pena investigar, a recorrência é forte e podemos ler os casos"). **A:** 86 erros do CalculoTrabalhista
  em que um valor que é texto entra numa conta, num `round` ou num formato (45 de `round`/formato e 41 de soma); em 79
  o valor vem do retorno de uma ferramenta e o agente o converte no passo seguinte em 68; só 1 execução tem as duas
  famílias; a taxa de agosto no papel é 3,3 vezes a dos outros meses (1,305% × 0,393%), então não é só volume. É o
  mesmo mecanismo da unidade `U_tipo_retorno` ("retorno pode chegar como string"): o que falta é a **regra** (hoje ela
  reconhece só duas mensagens de conta com texto; as do A caem em causa sem regra), e não unidade ou texto novo. **O
  destino (memória de reforço ou harness) fica em aberto** até ler o contrato das ferramentas na base 2: o prompt dela
  diz ao agente o tipo do retorno? (assinatura `-> object`, documentação `Returns:` e aviso no prompt são três coisas
  diferentes; na base 1 só a documentação existe, `str` em 2 ferramentas, e não há aviso). A regra e o escopo (a soma
  tem 11 erros de outros papéis, e nem todo `unsupported operand` envolve texto) saem na interpretação, que vem
  **antes** do código, como no Ajuste 38. **C:** o maior custo do balde (3,37 milhões de tokens, 54 execuções, 9 meses)
  e o único em que o agente quase não se corrige (33%); a primeira leitura só deu categorias genéricas, e a hipótese
  a testar é que a regra `e_texto` (3 palavras ou mais e 15% de stopwords do português) deixa passar rótulo curto e
  texto em inglês, o que o ligaria à unidade de texto solto. **Não decididos ainda** (hipótese de trabalho): B (36)
  fica no resíduo (a taxa é estável, de um papel novo, e o prompt do papel na base 2 ainda não foi lido); D, E, as
  sacolas e os de um mês só ficam; a indexação (34), o D (19), o índice de lista (7) e a comparação (5) foram
  propostos para a mesma leitura do contrato. → b3 #5.
- **16/11, o `invalid syntax` (75) do balde "causa não identificada": 17 viram candidatos a `H_bloco_code`
  ("bloco mal fechado", harness) e 58 ficam no resíduo** (recomendação do Claude, aprovada pelo Rafael: "perfeito,
  então decida isso"). **Os 17:** o código que falhou contém `<code>` ou `</code>` como texto (17 dos 53 do grupo-alvo
  da leitura, 6 com a tag na própria linha do erro, `final_answer` depois da linha em 13). O teste no `smolagents`
  1.26.0 reproduz o retrato: o modelo esquece de fechar um bloco e abre outro, o harness cola os dois e o Python acusa
  `invalid syntax` numa linha de texto no meio do bloco. A regra não depende de leitura. A família `H_bloco_code`
  ("Protocolo do harness": a resposta não traz o bloco de código que o harness exige) tem a mesma cura — o harness
  tratar o formato da resposta —, e o agente não se recupera (13 de 14 repetem o mesmo marcador no passo seguinte).
  **Os 58 ficam no resíduo:** 22 são erro comum de código (deslize de Python 17, que o agente corrige sozinho em 11;
  aspas ou fora do ASCII 4; cortado 1), sem fato do ambiente para ensinar nem harness para consertar; 36 (texto ou
  rótulo, outra linguagem e marcador sem a tag) têm forma conhecida mas nenhuma regra os separa sem leitura — a regra
  atual de texto solto pega 0 dos 75, a relaxada pega 23 com 10 de outra categoria, a da 1ª linha pega 2 dos 53 e a da
  string aberta pega 1 dos 53 e 1 dos 22. Reabrem se a extração da base 3 trouxer a resposta crua do modelo antes do
  parser (a base 2 tem, mas só 14 erros de `invalid syntax`, num mês e num papel). **Cuidados:** leitura de um leitor;
  os traços de posição divergem entre as rodadas; os 17 vêm só dos 53 (o controle não foi contado). **Antes do
  Ajuste:** a interpretação conta a regra nos 75 e nos erros das outras unidades (falso positivo) e é aprovada antes do
  código. → b3 #5.
- **16/11, o valor numérico em texto (grupo A, 86 erros do balde "causa não identificada"): 49 para
  `H_contrato_ferramenta` (harness) e 37 para `U_tipo_retorno` (memória)** (decisão do Rafael, depois de três
  rodadas no ambiente). Substitui a decisão de 14/11 ("o A vira ajuste de regra em `U_tipo_retorno`, destino em
  aberto"). **O critério (Rafael):** o contrato da ferramenta diz texto com clareza e o agente trata como número →
  **memória**; contrato que promete um tipo e a ferramenta entrega outro, ou contrato ambíguo → **harness**; o agente
  erra, entende e se recupera → evidência de memória. **Memória de reforço** só quando o próprio prompt traz a
  instrução; aqui o prompt do papel não tem aviso sobre o tipo de retorno (bases 1 e 2), então é memória, não reforço.
  **O contrato** (prompt das bases 1 e 2): a assinatura é `-> object` em todas; o tipo está no `Returns:` do docstring.
  **Os 49:** `calcular_correcao_monetaria` (43) e `indice_correcao_monetaria` (6), que a substituiu entre junho e
  agosto, declaram `Returns: float`; nos erros, a variável da conta veio direto do retorno da ferramenta em 48 e passou
  por formatação do agente em 0 — a ferramenta promete número e entrega texto. **Os 37:** `Returns: str` no docstring
  e o agente não converteu (22: `validador_calculo` 7, `calculadora_de_pedido` 7, `metadados_processo` 5,
  `calculo_horas_extras` 2, `calculo_vale_alimentacao_refeicao` 1; em `calculadora_de_pedido` e
  `calculo_horas_extras` a descrição chama o resultado de "valor", ambiguidade leve registrada como pista); retorno
  de `envia_excel_para_usuario`, sem `Returns:` (1), e de três ferramentas fora dos prompts conhecidos (6); e 8 em que
  o valor veio de arquivo ou JSON (5), foi escrito como texto pelo próprio agente (2) ou não deu para ver (1). Os 8
  entram porque o erro e a cura são os mesmos ("o agente supôs número, dicionário ou JSON e era texto") e a regra da
  unidade já é pela mensagem, sem olhar a origem do valor (argumento do Rafael); os 2 escritos pelo agente são o
  ruído conhecido. **Pistas para quem cuida das ferramentas:** `calcular_correcao_monetaria` e
  `indice_correcao_monetaria` prometem `float` e devolvem texto (corrigir o retorno ou o `Returns:`); a assinatura
  `-> object` não diz o tipo em nenhuma ferramenta. **Cuidados:** leituras e scripts de um leitor no ambiente; a regra
  dos 49 é pelo nome das duas ferramentas e envelhece se o contrato mudar. **Antes de cada Ajuste:** a interpretação
  (regra exata, escopo, falso positivo) é aprovada antes do código. → b3 #5.
- **16/11, a regra do Ajuste 39: harness pela evidência do contrato, memória no resto; na base 3, o contrato das duas
  ferramentas fica registrado no código** (decisões do Rafael, nesta ordem: aprovou a interpretação do grupo A; pediu
  uma regra sem o nome da ferramenta — "quando não casa na memória vai para o harness, ou vice-versa"; aprovou a opção
  "padrão memória"; depois a reviu: "esses 49 devem ser harness porque contradizem o contrato"). **A regra:** texto
  numa conta vai para `H_contrato_ferramenta` quando há evidência de contrato descumprido — a variável da linha que
  falhou foi atribuída por uma ferramenta que declara número (na assinatura ou no `Returns:`) — e para `U_tipo_retorno`
  em todo o resto. **Onde está a evidência:** no prompt de sistema, que as bases 1 e 2 têm e a base 3 não tem. Sem o
  prompt, só uma lista fixa leva os 49 a harness: `CONTRATOS_DE_RETORNO_CONHECIDOS` (`calcular_correcao_monetaria` e
  `indice_correcao_monetaria`, `float`, lidos no prompt da base 2). O stub no prompt, quando existe, vale mais que a lista.
  **Por que a revisão:** o padrão memória deixava os 49 dentro de `U_tipo_retorno` na base 3 (57% dos 86) — a memória
  cobre o sintoma, mas contradiz o contrato que o agente lê, infla a unidade e tira o harness dos números; a pista ficaria
  só no texto. **O custo aceito:** a lista é provisória e envelhece em silêncio se o contrato de uma das duas ferramentas
  mudar; conferir no prompt a cada extração nova (e, se a base 3 trouxer o prompt, a lista deixa de ser usada). Livro-
  razão, Ajuste 39; → b3 #5.
- **17/11, o bloco mal fechado: todo erro de sintaxe com a tag `<code>`/`</code>` no código vai para `H_bloco_code`,
  nas bases 1 e 3** (opção 1 de três, recomendação do Claude, escolhida pelo Rafael). Completa a decisão de 16/11 sobre
  os 17 do `invalid syntax`. **O que mudou a pergunta:** na base 1, o mesmo erro (23, out/2025, `managerAgent`) já
  estava em `U_texto_solto`, como memória; mandar só os 17 da base 3 ao harness daria ao mesmo erro dois destinos. **Por
  que harness:** a regex do harness reproduzida na resposta do modelo dá o código que falhou em 23 de 23 (um bloco aberto
  sem fechar leva a narração e a tag do seguinte); cada erro vem logo depois de outro erro do protocolo ou do mesmo bloco
  mal fechado; o agente repete e não se recupera (base 1: 17 de 23; base 3: 13 de 14) — pela regra do Rafael, sinal de
  harness. É o M6 do protocolo (`10` §4). **As opções recusadas:** os 17 para `U_texto_solto` (a memória "escreva só
  Python" não resolve um bloco que o harness colou); só os 17 para o harness (inconsistente). **O custo aceito:** muda
  número publicado da base 1 — `U_texto_solto` 33 → 10 erros (segue candidata), `H_bloco_code` 33 → 56, ocorrências
  437 → 432, cobertura das candidatas 88% → 84% dos erros e 91% → 82% dos tokens. Livro-razão, Ajuste 40; → b3 #5.
- **18/11, o resíduo da base 3 fecha em 314 erros: os 215 lidos no balde "causa não identificada" ficam no resíduo, sem
  Ajuste** (recomendação do Claude, aprovada pelo Rafael). Os 314 são 270 de causa não identificada (os 215 lidos e os 55
  do `invalid syntax`, decididos em 16/11) e 44 de sintoma não reconhecido (decididos em 13/11), na rodada
  `dbd40c0f4d3604b1`: 92 padrões, 16 recorrentes, 1,0% dos 30.141 erros. **O que foi lido:** indexação recusada 34, barra
  invertida com f-string 38, construtor de DataFrame 19 e os outros 124, em duas leituras completas no ambiente
  (`[assistido]`, um leitor). **Por que nada muda de destino:** o critério fixado antes dos resultados manda ficar no
  resíduo o que não tem sinal observável, e nenhuma categoria teve sinal válido: os sinais da segunda leitura usam a
  exceção final `AgentExecutionError`, presente nos 270 (cobertura de 100%, precisão de 1,1% a 7%). **A leitura não é
  estável:** o mesmo modelo, relendo às cegas, repetiu a categoria em 4 de 15 casos na Parte A e em 2 de 15 na Parte B; entre
  as duas leituras, `U_tipo_retorno` foi de 62 erros para 1 e `H_contrato_ferramenta` de 23 para 1. **A conferência de forma
  passou e não bastou:** o trecho de evidência costuma ser a primeira linha do código, que não sustenta a categoria; 75
  erros foram marcados como "mesma causa" de uma unidade, mas só 11 dos 124 têm unidade candidata; e nenhum dos 38 erros de
  barra invertida foi reproduzido com `ast.parse`. **Hipóteses abertas, não achados:** (1) lista fora do tamanho, o resultado
  mais estável (22 erros na primeira leitura e 18 na segunda, em 6 ou mais meses; na segunda, o passo seguinte vem sem erro
  em 13 de 18); (2) "Número inválido: deve conter n dígitos" (23 erros, 19 execuções, 1 mês): a primeira leitura apontou a
  ferramenta e a segunda o agente (20 de 23), e só uma leitura humana desses casos separa as duas. **Reabre se** um
  método passar na releitura às cegas e der um sinal que separe o subgrupo. → b3 #5.
- **09/12, `U_tipo_retorno` na base 3: quem não converte é candidata a memória; a ferramenta que não devolve JSON é
  `H_contrato_ferramenta`** (decisões do Rafael). **Os 1.401** (ContestacaoCivel, seis ferramentas que prometem texto JSON):
  candidata a memória, com a dúvida entre memória e sinal de harness registrada; quem decide é o degrau 4. **Os 584** em que o
  `json.loads` falha no retorno direto: quarta causa da `H_contrato_ferramenta`, e não uma unidade nova, porque o conserto é o
  mesmo (o da ferramenta). O Ajuste ainda não foi feito → [dossiê](2026-10-trace-law-flow-third/propostas/U_tipo_retorno/dossie_base3.md); b3 #65 e #67.
- **22/12, o degrau 4 é o experimento da fase 1, não o antes × depois** (decisão do Rafael): a eficácia e o custo líquido
  se medem com as mesmas entradas sorteadas rodadas sem memória, com placebo e com memória ao mesmo tempo. A reprodução só
  dos casos que falharam e o antes × depois enganam por regressão à média. A linha de base de 15/10 (`b3 #39`) fica como
  teto de economia e acompanhamento depois da adoção → [`17`](2026-09-trace-law-flow/docs/17-validacao-memorias.md#os-quatro-degraus),
  [racionais da base 3 §7](2026-10-trace-law-flow-third/docs/01-racionais.md#7--o-teto-de-economia-e-o-teste-de-compensação-da-memória),
  [fase 1](../pocs/experimento-degrau-4/02-fase-1-mitiga-erro.md).
- **29/12, a sintaxe que o interpretador não implementa vira uma memória candidata separada** (decisão do Rafael): não entra
  no texto das três memórias do sandbox já revisadas, que seguem como estão para a fase 1 → b3 #64.
- **29/12, o texto da candidata de `U_tipo_retorno`** (aprovado pelo Rafael): nomeia as seis ferramentas, manda converter cada
  retorno com `json.loads` a partir da variável e não copiar o texto impresso para o código. É o texto do degrau 1; o do
  degrau 3 espera a leitura de casos → [dossiê](2026-10-trace-law-flow-third/propostas/U_tipo_retorno/dossie_base3.md) §2; b3 #65.
- **29/12, os 156 `json.loads` sobre texto colado vão de `U_tipo_retorno` para `U_repr_colado`** (decisão do Rafael): 156 de 156
  são cópia do que o agente já tinha visto; a causa é copiar em vez de usar a variável, e a lição já existe. O Ajuste vem na
  próxima branch → [dossiê](2026-10-trace-law-flow-third/propostas/U_tipo_retorno/dossie_base3.md) §4; b3 #66.
- **29/12, a próxima branch junta três frentes** (decisão do Rafael): o que faltou de `U_tipo_retorno`, a regra do sandbox e os
  Ajustes que levam os erros à unidade da causa real → b3 #64 a #68.
- **31/12, os destinos de 3.141 erros de `U_tipo_retorno`** (decisões do Rafael, depois da leitura de casos por agentes): JSON sem
  converter (1.370), candidata a memória **com sinal de harness junto**; código de assunto (427), sinal de harness; argumento errado
  (399), candidata a memória; a ferramenta não entregou (206) e JSON que não abre (583), `H_contrato_ferramenta`, o que confirma
  09/12. Os outros 156 são o texto colado, decidido em 29/12. Os 2.215 restantes não foram investigados. O critério: sinal de harness exige mostrar o trecho do prompt que induz o erro.
  **Custo aceito:** na base 2, o grupo dos 206 ficou em 76%, abaixo do limite de 80%, e o dos 583 teve só 12 casos; no JSON
  sem converter, a parte de cada causa não foi medida → [dossiê](2026-10-trace-law-flow-third/propostas/U_tipo_retorno/dossie_base3.md) §7; b3 #65 a #70.
- **31/12, o texto da candidata do argumento errado** (aprovado pelo Rafael): passar o tipo que a descrição da ferramenta declara, e `None`
  só quando ela permitir, porque há prompt que manda passar `None` → [dossiê](2026-10-trace-law-flow-third/propostas/U_tipo_retorno/dossie_base3.md) §8; b3 #70.

---
