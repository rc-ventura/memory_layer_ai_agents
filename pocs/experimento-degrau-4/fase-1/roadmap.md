# Fase 1 — roadmap das decisões

O que falta decidir para o [checklist](checklist.md) poder ser executado. Cada item aponta o passo do checklist que ele trava e onde está o contexto.

**Como usar:** ao decidir, marque a caixa, escreva a decisão e a data na própria linha e mova o item para [Decidido](#decidido). Depois atualize o documento do contexto e tire o ⚠️ do passo.

**Atualizado:** 05/12/2026

## Em aberto

### Passo 0 — Ambiente

- [ ] **Formato da injeção da memória.** O plano define a região `<memory>`; o desenho deixa como pergunta aberta. Contexto: [plano](../02-fase-1-mitiga-erro.md#L637), [passo 0](passo-0-ambiente.md#L11)
- [ ] **De onde se lê o trace:** captura local ou banco de desenvolvimento. Contexto: [passo 0](passo-0-ambiente.md#L12)

### Passo 1 — Ficha

- [ ] **O agente espelho é o alvo do experimento?** Se for, no que difere da produção (prompt, modelo, ferramentas, dados). Contexto: [onde roda](passo-1-ficha.md#onde-roda-e-no-que-difere-da-produção)
- [ ] **No agente de analytics, as duas memórias entram juntas ou separadas?** O plano injeta as duas juntas; o desenho trata como pares separados. Contexto: [plano](../02-fase-1-mitiga-erro.md#L170), [passo 1](passo-1-ficha.md#memória-texto-literal)
- [ ] **Eficácia mínima do `json`.** O "~22%" não tinha fonte. Pela regra do relatório dá 9% (faixa 9 a 30%), calculado em 05/12: falta confirmar `c` e passos perdidos. Não muda o resultado do filtro. Contexto: [volumetria](../04-relatorio-volumetria.md#L110), [passo 1](passo-1-ficha.md#eficácia-mínima-inicial-para-compensar)
- [ ] **Memória do CalculoTrabalhista.** Confirmar o `id` na ficha: a dos imports com `degrau` 3 (inferida do `c` ≈ 245); a do `pandas` do papel está em `degrau` 1. Contexto: [catálogo](../../../analysis/registros/memorias.json)
- [ ] **Como testar o CalculoTrabalhista, que entrou.** Erro raro (2,9%): conjunto gatilho, com 41 execuções com o erro (12 em jul–ago); e se ele entra no confirmatório ao lado dos outros (família de Holm de 3 para 4). Contexto: [passo 2](passo-2-entradas.md)

### Passo 2 — Entradas

- [ ] **Corte entre erro frequente e raro.** Hoje só há exemplos. Contexto: [passo 2](passo-2-entradas.md#em-quais-entradas-se-compara-com-e-sem-memória)
- [ ] **Conjunto controle no erro frequente:** é o próprio sorteado ou um à parte? Contexto: [passo 2](passo-2-entradas.md#qual-conjunto-em-cada-estágio), [plano](../02-fase-1-mitiga-erro.md#L310)
- [ ] **Como montar os conjuntos na prática:** recuperar as entradas antigas no banco de traces, detectar quase iguais e definir o que é uma "família" em cada agente. Contexto: [plano](../02-fase-1-mitiga-erro.md#L350)

### Passo 3 — Classificador

- [ ] Em que formato as execuções do experimento são gravadas (trace completo, extração ou outro, que exige adaptador). Depende do passo 0
- [ ] Escrever o script que rotula, com testes, em `pocs/experimento-degrau-4/medir/`; criar `execucoes/` fora do git
- [ ] Quem lê as execuções no piloto, quantas e qual acerto mínimo (o plano propõe 30 "sim" e 30 "não", sem fundamento registrado)

Contexto: [passo 3](passo-3-classificador.md)

### Passo 4 — Sonda

- [ ] **Número fixo de execuções ou lotes até o erro aparecer.** O plano retirou o "rodar até sair o erro" porque enviesa o estimador; o desenho usa lotes. Contexto: [plano](../02-fase-1-mitiga-erro.md#L192), [passo 4](passo-4-sonda.md#L15)
- [ ] **O que conta como "sem sinal" no replay,** escrito antes de rodar; o pré-registro só vem depois do piloto. Contexto: [plano](../02-fase-1-mitiga-erro.md#L565), [passo 4](passo-4-sonda.md#L50)
- [ ] **Tirar da sonda a checagem do injetor:** a sonda roda sem memória e antes de o injetor existir. Contexto: [passo 4](passo-4-sonda.md#L48), [plano](../02-fase-1-mitiga-erro.md#L558)

### Passo 5 — Piloto

- [ ] **Tamanho do piloto** (entradas e repetições, no gatilho e nas sorteadas), com o fundamento de cada número. Os 160 por par do plano foram desconsiderados em 07/12/2026. Contexto: [passo 5](passo-5-piloto.md#tamanho-do-piloto-a-definir)
- [ ] **De onde vem o `π` de hoje no erro raro, e com quantas execuções.** Poucas execuções sorteadas não bastam (com 2%, 60 execuções mostram cerca de 1 erro). Opção a verificar: contar no trace de produção recente, da mesma versão de modelo e prompt, sem rodar nada. Contexto: [passo 2](passo-2-entradas.md#quantas-entradas)
- [ ] **Validação do classificador:** como ponderar a amostra de 30 "erro" e 30 "sem erro" e qual o mínimo aceito. Contexto: [passo 5](passo-5-piloto.md#L58)
- [ ] **Porta de entrada do agente de analytics:** o plano exige taxa de hoje de pelo menos 25%; falta dizer qual dos dois erros conta. Contexto: [plano](../02-fase-1-mitiga-erro.md#L795)

### Passo 6 — Pré-registro

- [ ] **Orçamento de execuções (teto de tokens).** Não é filtro do passo 1 (05/12); é conferido no pré-registro, com `n`, `N` e `K` medidos. Contexto: [texto original](#em-aberto-no-texto-original)
- [ ] **Limite da fração de entradas que pioram.** Contexto: [texto original](#em-aberto-no-texto-original)
- [ ] **Uma ou duas levas** (medir o custo completo só se houver mitigação). Contexto: [passo 9](passo-9-julgar.md#L20)

### Passo 8 — Medir

- [ ] **Custo no par de erro raro:** com erro em 1,9%, a economia na amostra sorteada pode não ser detectável. Contexto: [passo 2](passo-2-entradas.md#em-quais-entradas-se-compara-com-e-sem-memória), [custo líquido](passo-8-medir.md#L15)

### Passo 9 — Julgar

- [ ] **Tabela de desfechos sem sobreposição.** Contexto: [passo 9](passo-9-julgar.md#L5), [plano](../02-fase-1-mitiga-erro.md#L68)

## Fechar o desenho

O objetivo: os arquivos desta pasta cobrirem tudo e o [plano denso](../02-fase-1-mitiga-erro.md) ser apagado. Ordem de consulta: [checklist](checklist.md) → arquivo do passo → [metodologia](metodologia.md).

### Validar, arquivo por arquivo

- [ ] [visao-geral](visao-geral.md) (validado? confirmar)
- [ ] [passo-0-ambiente](passo-0-ambiente.md) (validado? confirmar)
- [ ] [passo-1-ficha](passo-1-ficha.md)
- [ ] [passo-2-entradas](passo-2-entradas.md)
- [ ] [passo-3-classificador](passo-3-classificador.md) (reescrito em 07/12; validar)
- [ ] [passo-4-sonda](passo-4-sonda.md) (validado? confirmar)
- [ ] [passo-5-piloto](passo-5-piloto.md) (validado? confirmar)
- [ ] [passo-6-pre-registro](passo-6-pre-registro.md)
- [ ] [passo-7-rodar](passo-7-rodar.md)
- [ ] [passo-8-medir](passo-8-medir.md)
- [ ] [passo-9-julgar](passo-9-julgar.md)
- [ ] [literatura](literatura.md)

### Trazer do plano, ou descartar com motivo

Cada item termina de um de dois jeitos: o conteúdo vai para o arquivo do passo (o texto) ou para a metodologia (a conta), ou fica de fora com o motivo anotado.

- [ ] Roteiro de leitura do código do agente: [plano](../02-fase-1-mitiga-erro.md#L230)
- [ ] Ferramentas que escrevem: as três saídas, a regra e "não achei a resposta gravada": [saídas](../02-fase-1-mitiga-erro.md#L247), [regra](../02-fase-1-mitiga-erro.md#L720)
- [ ] Tabelas de execuções necessárias: [por braço](../02-fase-1-mitiga-erro.md#L270), [por incidência](../02-fase-1-mitiga-erro.md#L293)
- [ ] Higiene das entradas: [plano](../02-fase-1-mitiga-erro.md#L341)
- [ ] Medidas além do erro (qualidade, avaliação cega, adesão, estabilidade): [plano](../02-fase-1-mitiga-erro.md#L477)
- [ ] Tamanho do piloto e portas de decisão: [plano](../02-fase-1-mitiga-erro.md#L590)
- [ ] Pré-registro, regra de parada e desvios declarados: [plano](../02-fase-1-mitiga-erro.md#L614)
- [ ] Memórias por agente e injetor: [plano](../02-fase-1-mitiga-erro.md#L637)
- [ ] Critério de sucesso, correção dos testes e simulação: [critério](../02-fase-1-mitiga-erro.md#L747), [simulação](../02-fase-1-mitiga-erro.md#L1041)
- [ ] Receita com responsável, dias e critério: [plano](../02-fase-1-mitiga-erro.md#L818)
- [ ] Análise: [plano](../02-fase-1-mitiga-erro.md#L847)
- [ ] Riscos do agente real: [plano](../02-fase-1-mitiga-erro.md#L881)
- [ ] Registro das decisões de 13/11, da auditoria e da aprovação por bloco: [plano](../02-fase-1-mitiga-erro.md#L898)
- [ ] Relação com o plano geral e a fase 2: [onde entra](../02-fase-1-mitiga-erro.md#L9), [o que reaproveita](../02-fase-1-mitiga-erro.md#L1082)
- [ ] Literatura que só está no plano: [plano](../02-fase-1-mitiga-erro.md#L858)
- [ ] Questões técnicas em aberto: [plano](../02-fase-1-mitiga-erro.md#L217)

### Completar a metodologia

- [ ] Intervalo de Wilson e os dois "95%": [lista](metodologia.md#L11)
- [ ] Poder e tamanho por braço: [lista](metodologia.md#L14)
- [ ] Bootstrap e kappa: [lista](metodologia.md#L16)
- [ ] Mecânica do replay, taxa por oportunidade e lotes da sonda: [lista](metodologia.md#L18)

### Apagar o plano (só depois dos itens acima)

- [ ] Redirecionar os links que apontam para o plano (documentos antigos, checklist, roadmap e desenho)
- [ ] Apagar o `02-fase-1-mitiga-erro.md` e atualizar o [índice das POCs](../../README.md)

## Decidido

- [x] **08/12/2026** — A medição usa um script próprio do experimento, em `pocs/experimento-degrau-4/medir/`, que importa o classificador da análise; não se abre pasta em `analysis/` nem se usa o comando do pipeline ([passo 3](passo-3-classificador.md#o-script-que-rotula-a-escrever)).
- [x] **07/12/2026** — O alvo de cada par sai do catálogo de memórias (nomes e escopo), e não do rótulo que o script recalcula a partir da amostra ([passo 3](passo-3-classificador.md#qual-é-o-alvo-de-cada-par-o-catálogo-de-memórias)).
- [x] **05/12/2026** — O teste de viabilidade do passo 1 é só o `e_min`, em faixa; custo do experimento e orçamento não filtram ali.
- [x] **05/12/2026** — Par que passa no `e_min` fica no experimento: o CalculoTrabalhista entra (revê o bloco 1 de 13/11).
- [x] **04/12/2026** — O desenho vira a visão geral da fase 1, e o plano denso é apagado só depois que o desenho estiver fechado. Ordem de consulta: checklist → desenho → metodologia.
- [x] **04/12/2026** — O desenho foi desmembrado em um arquivo por passo, nesta pasta; a ordem de consulta passa a ser checklist → arquivo do passo → metodologia.

## Em aberto no texto original

## 14. Em aberto (não muda o desenho)

- Ler Berger & Hsu (1996) antes do pré-registro (sustenta a opção A' do interseção-união)
- Limite da "fração de inputs que pioram" — fixar no piloto
- Orçamento de execuções que o Rafael aceita
- Questões técnicas (§2.7 do doc): fixar versão do modelo, recuperar inputs históricos, onde/como roda, memória da plataforma desligada

## Adendo — 05/12/2026: lacuna na análise de poder

- [ ] ⚠️ **Como estimar o braço com memória antes do pré-registro.** A análise de poder do Miller (Eq. 9) pede `ω²` (que depende dos dois braços e de como variam juntos) e `σ_B²` (braço com memória). O piloto roda só sem memória. Opções: **(a)** um lote com memória no piloto, nas mesmas entradas (custa execuções e exige o injetor pronto antes); **(b)** manter a fórmula de duas proporções com redução de 50% suposta, que o plano trata como conservadora; **(c)** outra saída a definir. Quando fecha: antes do pré-registro. Contexto: [metodologia](metodologia.md#em-aberto), [passo 5](passo-5-piloto.md#adendo--05122026), [fichamento do Miller](../../literature/miller-2411.00640.md) (🔎, falta a sua leitura).
