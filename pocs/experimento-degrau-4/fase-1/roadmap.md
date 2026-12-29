# Fase 1 — roadmap das decisões

O que falta decidir para o [checklist](checklist.md) poder ser executado. Cada item aponta o passo do checklist que ele trava e onde está o contexto.

**Como usar:** ao decidir, marque a caixa, escreva a decisão e a data na própria linha e mova o item para [Decidido](#decidido). Depois atualize o documento do contexto e tire o ⚠️ do passo.

**Atualizado:** 21/12/2026 (sonda e replay retirados; efeito a enxergar de 1/4, reserva de 1/3, desenho fixo; piloto interno com três braços; um agente só, o JoogleAnalytics, só com entradas sorteadas; estatística pelo Miller; passos 4 e 6 renomeados; as quatro decisões do piloto: o script esconde o efeito, o ruído separado por comparação, a conferência sem o piloto, a conferência do classificador). 28/12/2026: [revisão de robustez](#revisão-de-robustez-28122026-para-a-próxima-branch), seis itens para a próxima branch.

## Em aberto

### Passo 0 — Ambiente

- [ ] **Formato da injeção da memória.** Desde 21/12 trava o **piloto**, que já roda com memória. O plano define a região `<memory>`; o desenho deixa como pergunta aberta. Contexto: [plano](../02-fase-1-mitiga-erro.md#L637), [passo 0](passo-0-ambiente.md#L11)
- [ ] **De onde se lê o trace:** captura local ou banco de desenvolvimento. Contexto: [passo 0](passo-0-ambiente.md#L12)

### Passo 1 — Ficha

- [ ] **O agente espelho é o alvo do experimento?** Se for, no que difere da produção (prompt, modelo, ferramentas, dados). Contexto: [onde roda](passo-1-ficha.md#onde-roda-e-no-que-difere-da-produção)
- [ ] **O espelho se comporta como o de produção?** Rodar nele 20 perguntas sorteadas da base completa (as 10 das bases 1 e 2 são o ensaio) e avaliar a configuração e o comportamento; serve com pelo menos 18 das 20 passando (decidido em 29/12/2026). Falta rodar. Contexto: [validação do espelho](validacao-espelho.md#em-aberto)

### Passo 2 — Entradas

- [ ] **Como montar a reserva na prática:** recuperar as entradas antigas do JoogleAnalytics no banco de traces, detectar quase iguais e definir o que é uma "família" de entradas (se houver famílias, o erro-padrão é agrupado: Miller, §2.2). Contexto: [passo 2](passo-2-entradas.md#como-montar-na-prática-), [plano](../02-fase-1-mitiga-erro.md#L350)
- [ ] **Filtrar as perguntas pelo acesso às bases de consulta**, quando chegarem as ~586 execuções com trace completo pedidas ao tutor. Conferir se sobram pelo menos ~66 distintas. Contexto: [validação do espelho](validacao-espelho.md)

### Passo 3 — Classificador

- [ ] Em que formato as execuções do experimento são gravadas (trace completo, extração ou outro, que exige adaptador). Depende do passo 0
- [ ] Escrever o script que rotula, com testes, em `pocs/experimento-degrau-4/medir/`; criar `execucoes/` fora do git
- [ ] **O teto de leituras na conferência da sensibilidade** (o grupo das "não errou" com outra mensagem de erro; o tamanho dele só aparece no piloto). Contexto: [passo 5](passo-5-piloto.md#o-que-o-piloto-mede)

Contexto: [passo 3](passo-3-classificador.md), [passo 5](passo-5-piloto.md#o-que-o-piloto-mede)

### Passo 4 — Pré-registro (antes do piloto)

- [ ] **Os dois momentos do pré-registro** (as regras antes do piloto, o tamanho depois): consequência do piloto interno, a confirmar. Contexto: [passo 4](passo-4-pre-registro.md), [passo 6](passo-6-tamanho.md)
- [ ] **O argumento do 1/4 com a taxa de hoje.** O 1/4 foi escolhido por ficar acima do `e_min` mais caro (22%), mas essa faixa usa `π` = 35%; com 13%, ela vai a ~16% a ~59%, e o 1/4 deixa de garantir que a memória se paga. Falta decidir se o efeito a enxergar continua 1/4 ou passa a depender do `e_min` recalculado no fim do piloto. Contexto: [metodologia](metodologia.md#o-tamanho-do-experimento-pela-eq-9)
- [ ] **Limite da fração de entradas que pioram.** Contexto: [texto original](#em-aberto-no-texto-original)
- [ ] **Porta de entrada do JoogleAnalytics:** o plano exigia taxa de hoje de pelo menos 25%. O erro que conta é o do `pandas` (decidido em 21/12). Falta dizer se a porta de 25% continua ou se bastam a conta da Eq. 9 e o orçamento. Contexto: [plano](../02-fase-1-mitiga-erro.md#L795)
- [ ] **Uma ou duas levas** (medir o custo completo só se houver mitigação). Desde 21/12 parece sem objeto: só com sorteadas, o custo sai das mesmas execuções da eficácia. Confirmar e fechar. Contexto: [passo 9](passo-9-julgar.md)

### Passo 6 — Congelar o tamanho

- Nada em aberto desde 22/12/2026.

### Passo 9 — Julgar

- [ ] **Tabela de desfechos sem sobreposição.** Contexto: [passo 9](passo-9-julgar.md#L5), [plano](../02-fase-1-mitiga-erro.md#L68)

### Revisão de robustez (28/12/2026): para a próxima branch

Uma leitura crítica do desenho inteiro. **O método está bem estruturado:** entradas sorteadas e pareadas, placebo, pré-registro por hash, piloto cego, erro-padrão agrupado (Miller), tamanho decidido antes, nada de rodar mais porque não deu. **O gap crítico é de poder, não de método.** Nada abaixo está decidido. Cada item precisa fechar antes do piloto. As outras regras abertas do pré-registro (os dois momentos, o limite de piora, a porta de 25%, a tabela sem sobreposição) já estão acima.

- [ ] **1. O que fazer se a taxa de hoje vier baixa (crítico).** Com `π` perto de 13%, as 1.000 execuções só enxergam quedas de ~49% ou mais, e o `e_min` sobe para ~16% a ~59%. "Mitiga?" ainda pode ter resposta, se a memória for forte. "Compensa?" quase certamente sai "compensação incerta" ou "inconclusivo". Decidir antes do piloto entre três opções:
  - pedir mais orçamento;
  - declarar "mitiga?" a pergunta principal e o custo a secundária (proposta do Rafael em 28/12/2026, a decidir: olhar sobretudo o "mitiga" e não pesar tanto o "compensa"; afeta o item 2);
  - medir a taxa por oportunidade, isto é, só nas execuções que chegam ao ponto do erro. Ela está prometida no §12 da metodologia e ainda não foi escrita.

  Amplia o item "o argumento do 1/4 com a taxa de hoje" (passo 4). Contexto: [metodologia](metodologia.md#o-tamanho-do-experimento-pela-eq-9)
- [ ] **2. A régua do "compensa" (`e_min`) vem só do piloto.** Hoje o passo 6 calcula o `e_min` com o `π` do braço sem memória do piloto (20 entradas, 100 execuções) e congela o número. O passo 9 julga com ele.
  - **O problema:** 20 entradas dão pouca precisão, e a régua amplifica o erro, porque `π` está no denominador (`e_min = c / (π · s)`). Exemplo com `c` = 300 tokens e `s` = 10.000 tokens:
    - se o agente erra de verdade 13%, a régua certa é 23%;
    - um piloto azarado, com entradas mais fáceis, pode ver só 7%, e a régua congela em 43%;
    - uma memória que evita 30% dos erros (e que de fato compensa) sai "não compensa".

    O veredito depende da sorte do sorteio das 20 entradas.
  - **Proposta (não decidida):** congelar **a regra, não o número**. O pré-registro escreve, antes do piloto, que o `e_min` é calculado **no passo 9**, com todas as execuções sem memória do experimento (as ~66 entradas: as 20 do piloto e as ~46 do passo 7).
    - **Nada roda a mais**, e o piloto fica igual. Muda só **quando** a régua é calculada.
    - No exemplo, o piloto azarado se dilui: (20 × 7% + 46 × 13%) ÷ 66 ≈ 11%, a régua fica em ≈ 27%, e a memória de 30% compensa, o veredito certo.
    - A proteção contra mexer na régua depois de ver o resultado continua, porque a regra está escrita antes.
    - O `π` do piloto continua servindo ao que já serve no passo 6: o número de entradas (1/4, 1/3 ou o teto), que não usa o `e_min`.
  - **Muda, se aceita:** o `e_min` sai da lista do que congela no passo 6; no passo 9, "o `e_min` congelado no passo 6" vira "o `e_min` calculado pela regra do pré-registro".
  - **Fica em aberto mesmo assim:** a régua do fim ainda tem margem (menor). E o custo líquido medido (com − sem, em tokens) também responde ao "compensa", então os dois critérios podem discordar. A metodologia o trata como conferência. A tabela do passo 9 precisa dizer qual manda (liga-se à tabela sem sobreposição).
  - **Se a proposta do item 1 for aceita** ("mitiga?" como pergunta principal e "compensa?" como secundária), este item continua valendo, mas pesa menos no veredito principal.

  Contexto: [passo 6](passo-6-tamanho.md), [passo 9](passo-9-julgar.md), [custo medido × previsto](metodologia.md#custo-medido--custo-previsto)
- [ ] **3. Classificador que erra diferente por braço.** É o único defeito que cria efeito falso. Exemplo: a memória muda o jeito como o erro aparece, e o script não o reconhece. Para manter a cegueira, a conferência sorteia dos três braços juntos, sem contar por braço, e nada confere essa diferença. Proposta a discutir: pré-registrar que, no fim, com os braços abertos, o acerto do classificador é calculado por braço, e uma diferença grande invalida o "mitiga". Contexto: [passo 5](passo-5-piloto.md#o-que-o-piloto-mede)
- [ ] **4. As 30 leituras da conferência.** Para um acerto de 90%, dão margem de ±11 pontos, e o passo 5 registra que o 30 "não tem fundamento". Decidir se os 90% são julgados pelo valor medido ou pelo limite inferior do intervalo, e o tamanho de amostra que isso pede. Contexto: [passo 5](passo-5-piloto.md#o-que-o-piloto-mede)
- [ ] **5. A ordem da conferência do classificador e do "não testável hoje".** Se o piloto não mostrar nenhum erro, a conferência (que procura erros que o script deixou passar) vem antes de declarar "não testável hoje"? Os documentos não dizem. Sem ela, um classificador cego seria lido como "o agente parou de errar". Contexto: [passo 5](passo-5-piloto.md#o-que-o-piloto-mede), [quiz, pergunta 6](quiz-estudo.md#pergunta-6--o-tamanho-e-o-teto-de-1000)
- [ ] **6. Leituras e textos pendentes:**
  - Berger & Hsu (1996), que justifica exigir vencer os dois controles sem correção;
  - o MERIT;
  - o texto sobre a concordância entre os leitores (kappa).

  Contexto: [metodologia](metodologia.md#literatura-técnica-onde-cada-peça-se-ancora)

## Fechar o desenho

O objetivo: os arquivos desta pasta cobrirem tudo e o [plano denso](../02-fase-1-mitiga-erro.md) ser apagado. Ordem de consulta: [checklist](checklist.md) → arquivo do passo → [metodologia](metodologia.md).

### Validar, arquivo por arquivo

- [ ] [visao-geral](visao-geral.md) (revista em 21/12/2026; validar)
- [ ] [passo-0-ambiente](passo-0-ambiente.md) (validado? confirmar)
- [ ] [passo-1-ficha](passo-1-ficha.md)
- [ ] [passo-2-entradas](passo-2-entradas.md) (reescrito em 21/12/2026; validar)
- [ ] [passo-3-classificador](passo-3-classificador.md) (reescrito em 07/12; validar)
- [ ] [passo-4-pre-registro](passo-4-pre-registro.md) (novo em 21/12/2026; validar)
- [ ] [passo-5-piloto](passo-5-piloto.md) (reescrito em 21/12/2026; validar)
- [ ] [passo-6-tamanho](passo-6-tamanho.md) (novo em 21/12/2026; validar)
- [ ] [passo-7-rodar](passo-7-rodar.md)
- [ ] [passo-8-medir](passo-8-medir.md) (reescrito em 21/12/2026; validar)
- [ ] [passo-9-julgar](passo-9-julgar.md)
- [ ] [literatura](literatura.md)

### Trazer do plano, ou descartar com motivo

Cada item termina de um de dois jeitos: o conteúdo vai para o arquivo do passo (o texto) ou para a metodologia (a conta), ou fica de fora com o motivo anotado.

- [ ] Roteiro de leitura do código do agente: [plano](../02-fase-1-mitiga-erro.md#L230)
- [ ] Ferramentas que escrevem: as três saídas, a regra e "não achei a resposta gravada": [saídas](../02-fase-1-mitiga-erro.md#L247), [regra](../02-fase-1-mitiga-erro.md#L720)
- [x] Tabelas de execuções necessárias: substituídas pela Eq. 9 do Miller em 21/12/2026 ([metodologia](metodologia.md#o-tamanho-do-experimento-pela-eq-9))
- [ ] Higiene das entradas: [plano](../02-fase-1-mitiga-erro.md#L341)
- [ ] Medidas além do erro (qualidade, avaliação cega, adesão, estabilidade): [plano](../02-fase-1-mitiga-erro.md#L477)
- [x] Tamanho do piloto e portas de decisão: decidido em 21/12/2026 ([passo 5](passo-5-piloto.md)); a porta de 25% segue em aberto (passo 4)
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

- [x] A estatística pelo Miller, o tamanho pela Eq. 9 e o piloto interno (escritos em 21/12/2026)
- [ ] Bootstrap da mediana e do p90 (re-sorteio de entradas) e kappa: [lista](metodologia.md#o-que-este-documento-deve-conter-lista-do-12)
- [ ] Taxa por oportunidade: [lista](metodologia.md#o-que-este-documento-deve-conter-lista-do-12)
- [ ] Fichamentos pendentes: MERIT em texto completo; Wittes & Brittain (1990) e Kieser & Friede (2003), se o piloto interno precisar ser defendido além do resumo: [metodologia](metodologia.md#em-aberto)
- [ ] Simular o sinal à toa com o tamanho recalculado pela variância separada por comparação (a simulação atual, `contas/reuso_piloto.py`, usa tamanho fixo): [piloto interno](metodologia.md#o-piloto-interno)

### Apagar o plano (só depois dos itens acima)

- [ ] Redirecionar os links que apontam para o plano (documentos antigos, checklist, roadmap e desenho)
- [ ] Apagar o `02-fase-1-mitiga-erro.md` e atualizar o [índice das POCs](../../README.md)

## Decidido

- [x] **21/12/2026** — **A sonda sai do experimento** (pedido do tutor: rodar logo o experimento). Quem responde "o erro existe hoje?" é o piloto: zero erros no braço sem memória → "não testável hoje" ([a sonda retirada](#a-sonda-retirada-em-21122026)).
- [x] **21/12/2026** — **O replay de passo sai de vez**, junto com a sonda; não vai para os experimentos alternativos.
- [x] **21/12/2026** — **A estatística segue o Miller (2024)**: erro-padrão sobre as entradas, score fracionário (sem Bernoulli), pareamento por entrada, erro agrupado se houver famílias, tamanho pela Eq. 9, TCL para médias e bootstrap só para mediana e p90, reporte com média (erro-padrão) e `n` ([metodologia](metodologia.md#a-estatística-pelo-miller)). Resolve o adendo de 05/12 ([abaixo](#adendo--05122026-lacuna-na-análise-de-poder)).
- [x] **21/12/2026** — **O piloto roda os três braços** (sem memória, placebo, com memória), para medir o ruído que a Eq. 9 pede, inclusive o quanto o efeito muda de uma entrada para outra ([passo 5](passo-5-piloto.md)).
- [x] **21/12/2026** — **As execuções do piloto contam no experimento final** (piloto interno; Wittes & Brittain 1990), com as regras: o piloto não decide se o par segue pelo efeito; o recálculo usa só o ruído e a taxa sem memória (o efeito é o escolhido antes, nunca o visto no piloto); o total nunca fica abaixo do piloto. Simulação: reaproveitar sem decidir pelo efeito mantém o sinal à toa em 5%; seguir só quando o piloto mostrou queda o leva a 9% ([`contas/reuso_piloto.py`](../contas/reuso_piloto.py)).
- [x] **21/12/2026** — **Entradas: sorteadas por padrão; gatilho só quando o erro for raro.** O experimento de agora roda **um agente só, o JoogleAnalytics, só com entradas sorteadas**; os pares de erro raro ficam para depois ([passo 2](passo-2-entradas.md), [experimentos alternativos](#experimentos-alternativos-depois-do-experimento-principal)).
- [x] **21/12/2026** — **Tamanho do piloto: 20 entradas × 5 repetições × 3 braços** (100 execuções por braço, 300 no total). O 5 segue o pedido do Miller de `K` "muito maior que 1" para estimar as variâncias (sem número no paper); o 100 por braço foi o experimento inteiro no melhor caso pela Eq. 9 quando o efeito era "cortar pela metade"; com a queda de 1/4, decidida depois, o piloto é a primeira parte do total. O total sai no fim do piloto ([passo 5](passo-5-piloto.md#de-onde-vêm-o-20-e-o-5)).
- [x] **21/12/2026** — **O efeito a enxergar é uma queda de 1/4 (25%)** da taxa sem memória, com **reserva de 1/3 (33%)** se a conta do fim do piloto não couber no orçamento (a troca depende só da taxa sem memória e do orçamento). Por que 1/4: fica acima do `e_min` mais caro do JoogleAnalytics (22%, cenário pessimista da volumetria), então, se enxergada, a memória se paga em qualquer cenário; quedas menores custariam de ~2.400 a ~8.400 execuções. Com a taxa de 35%: ~1.120 execuções no total; com 13%: ~3.850 (reserva: ~2.160) ([metodologia](metodologia.md#o-tamanho-do-experimento-pela-eq-9), [`contas/miller_eq9.py`](../contas/miller_eq9.py)). Substitui o "cortar pela metade" da manhã.
- [x] **21/12/2026** — *(o "experimento novo" depois de um inconclusivo foi revisto em 22/12, abaixo)* **Desenho fixo, uma olhada só no fim.** Se der inconclusivo, não se acrescentam entradas: faz-se um experimento novo, com entradas novas, sem somar os dois. O desenho em duas etapas (sequencial em grupos) foi considerado e descartado por simplicidade: com 5% em cada olhada o sinal à toa sobe para 8,3% e exigiria dividir o limite ([`contas/duas_olhadas.py`](../contas/duas_olhadas.py), [passo 9](passo-9-julgar.md)).
- [x] **21/12/2026** — **As duas memórias do JoogleAnalytics entram juntas** (como manda o `vale_junto_com` de 30/10); **o erro principal é o do `pandas`**, num teste só; o do `json` é medida informativa ([passo 1](passo-1-ficha.md#memória-texto-literal)).
- [x] **21/12/2026** — **Numeração dos passos:** o passo 4 passa a ser o **pré-registro das regras** (antes do piloto) e o passo 6 o **congelar o tamanho** (o pré-registro de depois do piloto); os outros não mudam ([passo 4](passo-4-pre-registro.md), [passo 6](passo-6-tamanho.md)).
- [x] **21/12/2026** — **O braço autogerado fica em espera** (decidido em 13/11 como quarto braço exploratório, só no JoogleAnalytics): sai do experimento principal, para simplificar o desenho, que tem três braços (sem memória, placebo e com memória). Pode rodar depois como experimento alternativo, à parte ([visão geral](visao-geral.md#3-os-braços)).
- [x] **21/12/2026** — **O piloto não mostra o efeito: o script esconde.** O script do piloto imprime só a taxa sem memória, o ruído e o custo; os resultados por braço vão para um arquivo que só se abre no passo 8, com o hash anotado no passo 6; o injetor é conferido pelo script, sem mostrar se a execução errou. É um compromisso, não uma prova de que ninguém olhou: o que protege são as regras congeladas antes do piloto. Descartados: outra pessoa rodar a análise (depende da agenda e do acesso dela ao ambiente) e nenhuma proteção extra (fraco diante de um revisor) ([passo 5](passo-5-piloto.md#o-tamanho-do-experimento-sai-no-fim-do-piloto)).
- [x] **21/12/2026** — **O ruído do recálculo se calcula separado por comparação** (memória × sem memória, memória × placebo), como a Eq. 9 pede; o script imprime só esse número, nunca a média das diferenças. Descartado: misturar os braços como em Kieser & Friede (2003), que superestima o ruído se a memória funcionar e é uma adaptação, não conferida, de um método feito para outro tipo de dado ([passo 5](passo-5-piloto.md#o-tamanho-do-experimento-sai-no-fim-do-piloto)).
- [x] **21/12/2026** — **A análise final roda também sem as 20 entradas do piloto, como conferência**: o mesmo script, no mesmo arquivo, sem rodar o agente de novo; compara-se a queda e o intervalo, não o p-valor; o veredito é sempre o da análise com todas as entradas, e uma divergência grande vira alerta no relatório. Descartados: não conferir e exigir que as duas deem significativo (desfaria o reaproveitamento do piloto) ([passo 8](passo-8-medir.md)).
- [x] **21/12/2026** — **A conferência do classificador sorteia dos três braços do piloto, juntos**: 30 execuções que o script marcou "errou" e 30 "não errou" (todas as "errou", se houver menos de 30), sorteadas só pelo rótulo, cegas ao braço. Com a taxa de 13%, os três braços dão uns 36 "errou". Descartados: completar com o histórico (confere o trace antigo, não o agente de hoje) e rodar execuções a mais ([passo 5](passo-5-piloto.md#o-que-o-piloto-mede)).
- [x] **21/12/2026** — **Quem lê na conferência do classificador: os dois agentes de leitura do kit** (o investigador e o segundo-leitor, cada um sem ver o outro, no ambiente da base, cegos ao rótulo e ao braço), **com o pesquisador julgando as discordâncias e conferindo uma amostra dos acordos** (os dois são o mesmo modelo e podem errar igual). Descartados: duas pessoas (60 traces cada, acesso e treino da segunda) e um agente mais o pesquisador, com o tutor nas discordâncias ([passo 5](passo-5-piloto.md#o-que-o-piloto-mede)).
- [x] **21/12/2026** — **Acerto mínimo do classificador: sensibilidade e precisão de pelo menos 90%**; abaixo disso, corrige-se o script e refaz-se a conferência com amostra nova das mesmas 300 execuções. Com 13% de erro e queda real de 1/4, precisão de 90% faz a queda medida encolher para ~22%; com 80%, para ~20%, abaixo do que o experimento enxerga. Escolha do desenho, não de artigo. Descartados: 80% e nenhum número fixo ([passo 5](passo-5-piloto.md#o-que-o-piloto-mede)).
- [x] **21/12/2026** — **A sensibilidade do classificador se mede onde o erro perdido pode estar**: das "não errou", leem-se todas as que tiveram outra mensagem de erro (com teto, a fixar) e ~10 das que rodaram limpas, e a conta pesa cada grupo pelo tamanho. Motivo: com 30 "não errou" ao acaso, os ~4 erros perdidos em ~260 quase nunca entram na amostra (simulação: um script de 70% passa nos 90% em ~24% das vezes). Descartados: os 90% só para a precisão e ~150 leituras ao acaso ([passo 5](passo-5-piloto.md#o-que-o-piloto-mede)).
- [x] **22/12/2026** — **A leitura cega recebe só os passos do agente, sem o prompt.** O trace guarda o texto injetado (memória ou placebo), e quem o lesse descobriria o braço. Os leitores (conferência do classificador no piloto e no passo 7, avaliação das respostas no passo 8) recebem o código de cada passo e as mensagens de erro; o agente ainda pode repetir a memória no próprio raciocínio, o que se registra e se conta. Descartados: mascarar o trecho injetado com um marcador nos três braços (mais trabalho, sem ganho para a leitura) e aceitar a falha como limitação ([passo 5](passo-5-piloto.md#o-que-o-piloto-mede)).
- [x] **22/12/2026** — **Orçamento: no máximo 1.000 execuções no experimento inteiro, somando os 3 braços** (decisão do tutor). As 300 do piloto contam dentro desse teto; com `K` = 5 cabem ~66 entradas (990 execuções). Pela Eq. 9 (ruído suposto, [`contas/miller_eq9.py`](../contas/miller_eq9.py)), a queda de 1/4 só cabe se a taxa de hoje for de ~38% ou mais, e a de 1/3 se for de ~25% ou mais; com 13%, as 1.000 execuções só enxergam quedas de ~49% ou mais ([metodologia](metodologia.md#o-tamanho-do-experimento-pela-eq-9)).
- [x] **22/12/2026** — **Se nem a queda de 1/3 couber nas 1.000 execuções, roda-se o teto mesmo assim**, declarando antes de rodar o resto a menor queda visível com ele (Eq. 10 do Miller, só com a taxa sem memória e o ruído do piloto); um negativo vira "inconclusivo para quedas menores que essa". Motivo: a memória é uma instrução direta e pode ter efeito grande; não há alvo melhor para trocar (os outros pares erram 1,9% e 2,9%). Descartados: trocar de alvo ("não testável hoje, por custo") e pedir exceção ao teto ([passo 6](passo-6-tamanho.md)).
- [x] **22/12/2026** — **Com o teto de 1.000, inconclusivo é a resposta final para o par.** Revê o "inconclusivo = experimento novo" de 21/12: um experimento novo do mesmo tamanho teria a mesma limitação e, sem somar, daria inconclusivo de novo (e pediria entradas novas, que o estoque talvez não tenha). O relatório diz a menor queda que dava para ver e o que o intervalo exclui. Testar outra unidade depois é outra pergunta. Descartado: combinar com o tutor um segundo experimento maior. Mostrar essa consequência ao tutor antes do piloto ([passo 9](passo-9-julgar.md)).
- [x] **22/12/2026** — **O degrau 4 de toda memória é este experimento, não o antes × depois.** A linha do degrau 4 em [`17-validacao-memorias.md`](../../../analysis/2026-09-trace-law-flow/docs/17-validacao-memorias.md#os-quatro-degraus) dizia "reprodução dos casos que falharam, depois antes × depois" (`b3 #39`); as duas comparações enganam por regressão à média (o `pandas` caiu de 57% em junho para 13% em agosto sem memória). A linha de base do `b3 #39` fica como teto de economia e acompanhamento depois da adoção.
- [x] **08/12/2026** — A medição usa um script próprio do experimento, em `pocs/experimento-degrau-4/medir/`, que importa o classificador da análise; não se abre pasta em `analysis/` nem se usa o comando do pipeline ([passo 3](passo-3-classificador.md#o-script-que-rotula-a-escrever)).
- [x] **07/12/2026** — O alvo de cada par sai do catálogo de memórias (nomes e escopo), e não do rótulo que o script recalcula a partir da amostra ([passo 3](passo-3-classificador.md#qual-é-o-alvo-de-cada-par-o-catálogo-de-memórias)).
- [x] **05/12/2026** — O teste de viabilidade do passo 1 é só o `e_min`, em faixa; custo do experimento e orçamento não filtram ali.
- [x] **05/12/2026** — Par que passa no `e_min` fica no experimento: o CalculoTrabalhista entra (revê o bloco 1 de 13/11). *Desde 21/12/2026 ele espera, com os outros pares de erro raro.*
- [x] **04/12/2026** — O desenho vira a visão geral da fase 1, e o plano denso é apagado só depois que o desenho estiver fechado. Ordem de consulta: checklist → desenho → metodologia.
- [x] **04/12/2026** — O desenho foi desmembrado em um arquivo por passo, nesta pasta; a ordem de consulta passa a ser checklist → arquivo do passo → metodologia.

### A sonda (retirada em 21/12/2026)

O que a sonda fazia e para onde cada peça foi:

| O que a sonda fazia | Sem a sonda |
|---|---|
| respondia "o erro ainda existe hoje?" (30 execuções no gatilho, sem memória) | quem responde é o [piloto](passo-5-piloto.md): zero erros no braço sem memória → "não testável hoje" |
| dava a primeira ordem de grandeza da taxa de reprodução | não é mais preciso: o experimento usa entradas sorteadas e o piloto mede a taxa de hoje |
| regras de `p_mín`, "qualquer erro, segue", poucas entradas distintas | perderam o uso |
| replay de passo (sinal da memória num passo congelado; desfecho "adiado") | sai de vez |
| regras sobre as entradas da sonda | perderam o uso: o piloto pega as primeiras entradas da reserva |

**O risco aceito:** se o erro sumiu, descobre-se no piloto, e não depois de 30 execuções baratas (no JoogleAnalytics o erro do `pandas` caiu de 49% para 13% de julho para agosto).

**As decisões da sonda, de 16 e 17/12/2026, ficam sem efeito.** O texto delas e o dos arquivos (o antigo `passo-4-sonda.md` e as seções da `metodologia.md` sobre o tamanho da sonda, "qualquer erro, segue", entradas repetidas e o replay) está no histórico do git, commit `2892938`:

- 17/12 — a sonda e o piloto pegam as entradas da reserva congelada, as primeiras, na ordem dela;
- 17/12 — a sonda não conta como piloto; conta-se o estoque sem ela;
- 16/12 — gatilho com menos entradas distintas que as 30 execuções: procurar mais ou repetir por igual;
- 16/12 — replay: até 3 passos por par, 20 reenvios por versão, sinal = queda de 3 a cada 20 respostas;
- 16/12 — replay: 20 reenvios por versão; "sem sinal" como regra de referência;
- 16/12 — a sonda não confere o injetor; o replay com memória espera o formato do passo 0;
- 16/12 — resultado da sonda: nenhum erro em 30 → "não testável hoje"; um ou mais → segue;
- 16/12 — `p_mín` de 10%, provisório: 30 execuções por par;
- 16/12 — a sonda roda um número fixo de execuções (parar no primeiro erro infla a estimativa).

## Experimentos alternativos (depois do experimento principal)

Decidido em 21/12/2026, com o tutor: **primeiro roda-se o experimento principal** (o JoogleAnalytics, três braços: sem memória, placebo e com memória). Os experimentos alternativos são pensados depois, à parte, sem mudar o desenho do principal.

- [ ] **Pares de erro raro, com o gatilho** (em espera desde 21/12/2026): ContestacaoCivel (1,9%) e CalculoTrabalhista (2,9%). Só com sorteadas eles pediriam ~2.200 a 3.250 e ~1.400 a 2.100 execuções por braço; com o gatilho, ~55 a 260 (conta antiga, de quando o efeito a enxergar era "cortar pela metade" e o limite se dividia por 3; com 1/4 os números sobem) ([passo 2](passo-2-entradas.md#os-dois-conjuntos)). Itens que voltam com eles:
  - **como testar o CalculoTrabalhista:** só 41 execuções com o erro no período (12 em jul–ago), provavelmente pouco para o piloto e o final; confirmar o `id` da memória (a dos imports com `degrau` 3, inferida do `c` ≈ 245; a do `pandas` do papel está em `degrau` 1) ([catálogo](../../../analysis/registros/memorias.json));
  - **o corte entre erro frequente e raro:** o gatilho entra quando a Eq. 9 nas sorteadas não cabe no orçamento;
  - **o conjunto de controle (sorteado) para custo, dano e taxa de hoje** ao lado do gatilho, e **de onde vem o `π` de hoje** com erro raro (poucas execuções sorteadas não bastam; opção: contar no trace de produção recente);
  - **o custo no par raro:** com erro em 1,9%, a economia na amostra sorteada pode não ser detectável;
  - **a divisão do limite de 5% entre os pares** (Holm) e a família de 3 para 4 pares;
  - **o `ρ` do gatilho e do sorteado** (o gatilho, escolhido por ter errado, tende a ter `ρ` maior; hipótese);
  - **a eficácia mínima do `json`** (o "~22%" não tinha fonte; pela regra do relatório dá 9%, faixa de 9 a 30%), se o `json` virar alvo próprio.
- [ ] **Braço autogerado** (em espera desde 21/12/2026; [visão geral](visao-geral.md#3-os-braços)). ⚠️ **Nota:** para gerá-lo, é preciso adaptar o pipeline para que uma **LLM escreva a lição** a partir da janela de erros da execução. Hoje ele é **todo determinístico**: regras classificam o erro, e a lição vem da mineração e da revisão. A geração por LLM é uma peça nova; a classificação do erro continua determinística, sem LLM, como manda o método do projeto. O desenho de como o agente escreve a lição já está no [plano geral](../01-plano-geral.md) ("Como nasce a memória autogerada").
- [ ] **Posição e invólucro da memória.** A posição (onde a memória entra no prompt) e o invólucro (a forma em que ela é apresentada) influenciam se o agente **usa** a memória e se ela **mitiga** o erro? No experimento principal os dois ficam fixos, no formato fechado no [passo 0](passo-0-ambiente.md). Ponto de partida: a [triagem de literatura sobre posição e formato](../../literature/posicao-e-formato-da-memoria.md) (🔍, não lida), que não achou estudo direto; e as formas de entrega do experimento 1 do [plano geral](../01-plano-geral.md) (no contexto, por ferramenta, no erro).

## Em aberto no texto original

## 14. Em aberto (não muda o desenho)

- Ler Berger & Hsu (1996) antes do pré-registro (sustenta a opção A' do interseção-união)
- Limite da "fração de inputs que pioram" — fixar antes do piloto (passo 4)
- ~~Orçamento de execuções que o Rafael aceita~~ — decidido em 22/12/2026: no máximo 1.000 execuções
- Questões técnicas (§2.7 do doc): fixar versão do modelo, recuperar inputs históricos, onde/como roda, memória da plataforma desligada

## Adendo — 05/12/2026: lacuna na análise de poder

- [x] **Como estimar o braço com memória antes do pré-registro.** **Resolvido em 21/12/2026 pela opção (a):** o piloto roda os três braços, nas mesmas entradas, e mede o ruído que a Eq. 9 pede; como as execuções do piloto contam no final, o custo do lote com memória não se perde ([passo 5](passo-5-piloto.md), [metodologia](metodologia.md#o-tamanho-do-experimento-pela-eq-9)). As opções eram: (a) um lote com memória no piloto; (b) manter a fórmula de duas proporções com redução de 50%; (c) outra saída.
