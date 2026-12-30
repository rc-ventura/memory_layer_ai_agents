# Fase 1 — checklist de condução do experimento

**A pergunta:** esta memória, neste agente, reduz o erro que ela descreve? E compensa o custo em tokens?

**Em uma frase:** rodamos o mesmo agente, com as mesmas entradas, sem a memória, com um texto sem relação com a tarefa (o placebo) e com a memória, e contamos em quantas execuções o erro aparece.

**O experimento de agora (decidido em 21/12/2026):** um agente só, o **JoogleAnalytics**, com as duas memórias juntas (`pandas` e imports; o erro principal é o do `pandas`), **só entradas sorteadas**, **sem sonda e sem replay**. O piloto roda os três braços e é a primeira parte do experimento. A estatística segue o **Miller (2024)**.

## Índice

| Ir para | Pergunta | Arquivo do passo |
|---|---|---|
| [Passo 0 — Ambiente](#passo-0--ambiente-pronto) | Posso rodar sem causar efeito no mundo real? | [abrir](passo-0-ambiente.md) |
| [Passo 1 — Ficha](#passo-1--escolher-o-que-testar-a-ficha) | Qual agente, memória e erro? | [abrir](passo-1-ficha.md) |
| [Passo 2 — Entradas](#passo-2--montar-as-entradas) | Com o que o agente vai rodar? | [abrir](passo-2-entradas.md) |
| [Passo 3 — Classificador](#passo-3--preparar-o-classificador) | Quem diz "errou"? | [abrir](passo-3-classificador.md) |
| [Passo 4 — Pré-registro](#passo-4--pré-registro-as-regras-antes-do-piloto) | Que regras não mudam mais? | [abrir](passo-4-pre-registro.md) |
| [Passo 5 — Piloto](#passo-5--piloto-a-primeira-parte-do-experimento) | Quais são os números de hoje? | [abrir](passo-5-piloto.md) |
| [Passo 6 — Tamanho](#passo-6--congelar-o-tamanho) | Quantas entradas no total? | [abrir](passo-6-tamanho.md) |
| [Passo 7 — Rodar](#passo-7--rodar-o-resto) | Só a memória muda? | [abrir](passo-7-rodar.md) |
| [Passo 8 — Medir](#passo-8--medir) | Caiu? Foi a lição? Quanto custou? | [abrir](passo-8-medir.md) |
| [Passo 9 — Julgar](#passo-9--julgar) | Qual o resultado? | [abrir](passo-9-julgar.md) |
| [A ficha](#a-ficha) | O que preencher por alvo | [como preencher](passo-1-ficha.md) |

**Ordem de consulta:** este checklist → o arquivo do passo (o porquê e o como) → [metodologia](metodologia.md) (as contas, rascunho). **Apoio:** [visão geral](visao-geral.md) · [literatura](literatura.md) · [roadmap](roadmap.md) · [volumetria](../04-relatorio-volumetria.md) · [contas](../contas/) · [plano da fase 1](../02-fase-1-mitiga-erro.md) (aprovado em 13/11; será apagado quando os passos forem fechados)

**Como usar:** siga os passos em ordem e troque ☐ por ☑ ao concluir. ⚠️ indica que falta uma decisão, registrada no [roadmap](roadmap.md).

> Os links com `#L` apontam para linhas. Se um documento for editado, os números precisam ser conferidos.

---

## Passo 0 — Ambiente pronto
*Posso rodar o agente sem causar efeito no mundo real?*

| ☐ | O que fazer | Entender | Mais detalhe |
|---|---|---|---|
| ☐ | Ler o código do agente | [preparação](passo-0-ambiente.md#6-preparação--o-que-precisa-estar-fechado-antes-do-piloto) | [plano §3](../02-fase-1-mitiga-erro.md#3-antes-de-rodar-qualquer-coisa-o-que-o-agente-real-impõe) |
| ☐ | Obter aprovações (compliance e tutor) | [regra de contenção](passo-0-ambiente.md) | |
| ☐ | Separar ferramentas que leem das que escrevem | [ferramentas](passo-0-ambiente.md#L13) | [execução](../02-fase-1-mitiga-erro.md#82-a-execução-como-se-roda-para-a-comparação-ser-justa) |
| ☐ | Fixar modelo e parâmetros (sem mexer na temperatura: Miller, p. 6) | [modelo](passo-0-ambiente.md#L14) | |
| ☐ | Garantir sessão nova a cada repetição | [memória da plataforma](passo-0-ambiente.md#L15) | |
| ☐ | ⚠️ Definir como a memória entra (trava o piloto, que já roda com memória) | [injeção](passo-0-ambiente.md#L11) | [plano §7](../02-fase-1-mitiga-erro.md#7-as-memórias-e-o-injetor) |
| ☐ | ⚠️ Definir de onde se lê o trace | [trace](passo-0-ambiente.md#L12) | |

**Pronto quando:** uma execução roda do começo ao fim, com e sem memória, e o trace pode ser recuperado por identificador.

## Passo 1 — Escolher o que testar (a ficha)
*Qual agente, qual memória, qual erro?*

| ☐ | O que fazer | Entender | Mais detalhe |
|---|---|---|---|
| ☐ | Entender os conceitos | [eficácia](passo-1-ficha.md#antes-o-que-é-eficácia), [frequência `π`](passo-1-ficha.md#frequência-do-erro-π), [custo do erro `s`](passo-1-ficha.md#custo-do-erro-s) | [custo da memória `c`](passo-1-ficha.md#custo-da-memória-c), [`e_min`](passo-1-ficha.md#eficácia-mínima-e_min-o-teste-de-viabilidade) |
| ☐ | Preencher a [ficha](#a-ficha) do JoogleAnalytics, com as duas memórias juntas e o erro do `pandas` como principal | [como preencher](passo-1-ficha.md#15-como-preencher-a-ficha-do-par), [as duas memórias](passo-1-ficha.md#memória-texto-literal) | [catálogo de memórias](../../../analysis/registros/memorias.json) |
| ☐ | Conferir a memória (`degrau` 3, erro daquele agente) e o teste de viabilidade (`e_min` < 100%) | [teste de viabilidade](passo-1-ficha.md#eficácia-mínima-e_min-o-teste-de-viabilidade) | [metodologia](metodologia.md#o-teste-de-viabilidade-a-triagem-dos-pares) |
| ☐ | ⚠️ Decidir onde roda: o agente de produção ou o espelho (e, se for o espelho, no que difere) | [onde roda](passo-1-ficha.md#onde-roda-e-no-que-difere-da-produção) | [roadmap](roadmap.md#passo-1--ficha) |
| ☐ | ⚠️ Conferir se o espelho se comporta como o de produção em 20 perguntas, na configuração e no comportamento | [validação do espelho](validacao-espelho.md) | [script](../entradas/validar_espelho.py) |

**Pronto quando:** a ficha está preenchida, o resultado do teste anotado, e outra pessoa, lendo a ficha, sabe dizer se uma execução teve o erro.

## Passo 2 — Montar as entradas
*Com o que o agente vai rodar?*

**Sorteadas por padrão:** amostra da produção, sem olhar se errou. O gatilho (entradas que já erraram) só entra no erro raro, fora do experimento de agora.

| ☐ | O que fazer | Entender | Mais detalhe |
|---|---|---|---|
| ☐ | Entender por que o sorteado é o padrão e quando o gatilho entra | [os dois conjuntos](passo-2-entradas.md#os-dois-conjuntos) | [conta](../contas/miller_eq9.py) |
| ☐ | ⚠️ Separar as perguntas que usam só bases de consulta com acesso liberado, sem as 20 da validação do espelho | [acesso](validacao-espelho.md#há-dois-controles-de-acesso-e-eles-falham-de-jeitos-diferentes) | [script](../entradas/validar_espelho.py) |
| ☐ | ⚠️ Montar a reserva de entradas sorteadas, em ordem sorteada e congelada (as 20 primeiras vão para o piloto) | [como montar na prática](passo-2-entradas.md#como-montar-na-prática-) | [roadmap](roadmap.md#passo-2--entradas) |
| ☐ | Conferir o estoque: a reserva tem pelo menos ~66 entradas distintas (o máximo que o teto de 1.000 execuções usa)? | [quantas entradas](passo-2-entradas.md#quantas-entradas) | |
| ☐ | Cuidar da higiene (sem quase iguais, mesmas entradas em todos os braços) e ver se as entradas vêm em famílias (erro-padrão agrupado) | [regras de higiene](passo-2-entradas.md#regras-de-higiene) | [Miller §2.2](metodologia.md#a-estatística-pelo-miller) |

**Pronto quando:** a reserva está ordenada e congelada com hash, dentro do ambiente.

## Passo 3 — Preparar o classificador
*Quem diz "errou" ou "não errou"?*

| ☐ | O que fazer | Entender | Mais detalhe |
|---|---|---|---|
| ☐ | Entender o classificador que já existe | [o que já existe](passo-3-classificador.md#o-que-já-existe) | [o que se conferiu](passo-3-classificador.md#o-que-se-conferiu-07122026-base-1-nesta-máquina) |
| ☐ | ⚠️ Escrever o script que rotula, com testes | [o script](passo-3-classificador.md#o-script-que-rotula-a-escrever), [exemplo](passo-3-classificador.md#um-exemplo-inventado) | [roadmap](roadmap.md#passo-3--classificador) |
| ☐ | ⚠️ Confirmar o formato em que as execuções serão gravadas | [formatos](passo-3-classificador.md#o-que-já-existe) | [roadmap](roadmap.md#passo-3--classificador) |
| ☐ | Definir o alvo pelo catálogo (o `pandas`; o `json` como medida informativa) e a regra ampla | [alvo](passo-3-classificador.md#qual-é-o-alvo-de-cada-par-o-catálogo-de-memórias), [regra ampla](passo-3-classificador.md#os-outros-erros-regra-ampla) | |
| ☐ | Rodar o script num teste, corrigir o que aparecer e anotar o hash | [o que fazer](passo-3-classificador.md#o-que-fazer) | |

**Pronto quando:** o script roda num teste, com execuções com e sem o erro, dá o rótulo certo, o que apareceu foi corrigido e a versão do código está anotada.

## Passo 4 — Pré-registro: as regras, antes do piloto
*Que regras não podem mais mudar?*

| ☐ | O que fazer | Entender | Mais detalhe |
|---|---|---|---|
| ☐ | ⚠️ Fixar o efeito a enxergar: queda de 1/4, com reserva de 1/3; desenho fixo (inconclusivo = resposta final para o par). Falta rever o argumento do 1/4 se a taxa de hoje ficar perto de 13% | [o que congela](passo-4-pre-registro.md#o-que-congela-aqui-por-hash) | [por que 1/4](metodologia.md#o-tamanho-do-experimento-pela-eq-9) |
| ☐ | Escrever a memória e o placebo (mesmo invólucro, mesmo tamanho ±10%, sem relação com a tarefa) e aprovar | [o que precisa estar pronto](passo-5-piloto.md#o-que-precisa-estar-pronto-antes-do-piloto) | [braços](visao-geral.md#3-os-braços) |
| ☐ | Escrever o script do piloto: imprime só a taxa sem memória, o ruído e o custo; os resultados por braço ficam fechados até o passo 8 | [regras do piloto](passo-5-piloto.md#o-tamanho-do-experimento-sai-no-fim-do-piloto) | |
| ☐ | Orçamento: no máximo 1.000 execuções nos 3 braços, piloto incluído (decidido em 22/12/2026). ⚠️ Fechar o limite da fração de entradas que pioram | [o que falta](passo-4-pre-registro.md#o-que-congela-aqui-por-hash) | [roadmap](roadmap.md#passo-4--pré-registro-antes-do-piloto) |
| ☐ | ⚠️ Confirmar os dois momentos do pré-registro, se a porta de 25% continua e se as "duas levas" perderam o objeto | | [roadmap](roadmap.md#passo-4--pré-registro-antes-do-piloto) |
| ☐ | Ler Berger e Hsu (1996) | | [testes múltiplos](metodologia.md#múltiplos-testes-estrutura-do-veredito) |
| ☐ | Congelar as regras por hash | [o que congela](passo-4-pre-registro.md#o-que-congela-aqui-por-hash) | [plano §6.3](../02-fase-1-mitiga-erro.md#63-o-pré-registro) |

**Pronto quando:** o documento está aprovado, com hash, antes da primeira execução do piloto.

## Passo 5 — Piloto: a primeira parte do experimento
*Quais são os números de hoje?*

**20 entradas sorteadas × 5 repetições × 3 braços (sem memória, placebo, com memória) = 100 execuções por braço, 300 no total.** As execuções contam no resultado final.

| ☐ | O que fazer | Entender | Mais detalhe |
|---|---|---|---|
| ☐ | Rodar os três braços, intercalados em ordem sorteada | [o que o piloto é](passo-5-piloto.md#9-estágio-1--o-piloto-a-primeira-parte-do-experimento) | [de onde vêm o 20 e o 5](passo-5-piloto.md#de-onde-vêm-o-20-e-o-5) |
| ☐ | Conferir, pelo script, que a memória chegou ao modelo no formato do passo 0, sem ver se a execução errou | [conferir o injetor](passo-5-piloto.md#o-que-o-piloto-mede) | [passo 0](passo-0-ambiente.md) |
| ☐ | Medir a taxa de erro de hoje (braço sem memória), média (erro-padrão) e `n`; zero erros = "não testável hoje" | [o que o piloto mede](passo-5-piloto.md#o-que-o-piloto-mede) | [Miller](metodologia.md#a-estatística-pelo-miller) |
| ☐ | Medir o ruído (variância das diferenças por entrada, separada por comparação), sem olhar o efeito | [o que o piloto mede](passo-5-piloto.md#o-que-o-piloto-mede) | [Eq. 9](metodologia.md#o-tamanho-do-experimento-pela-eq-9) |
| ☐ | Medir o custo da execução e do passo em que o erro acontece | [o que o piloto mede](passo-5-piloto.md#o-que-o-piloto-mede) | [script](../../../analysis/2026-10-trace-law-flow-third/pipeline/execucao/volumetria_custo_passo.py) |
| ☐ | Conferir o classificador contra dois leitores, cegos ao braço (recebem só os passos do agente, sem o prompt): ~30 "errou" e, das "não errou", todas as que tiveram outra mensagem de erro (com teto) + ~10 das que rodaram limpas, dos três braços juntos; leem os dois agentes de leitura do kit, e o pesquisador julga as discordâncias; sensibilidade e precisão de pelo menos 90%, senão corrige e refaz. ⚠️ Falta fixar o teto | [o que o piloto mede](passo-5-piloto.md#o-que-o-piloto-mede) | [classificador](passo-3-classificador.md) |

**Pronto quando:** há a taxa de hoje, o ruído, o custo e o classificador conferido e congelado.

## Passo 6 — Congelar o tamanho
*Quantas entradas o experimento precisa no total?*

| ☐ | O que fazer | Entender | Mais detalhe |
|---|---|---|---|
| ☐ | Recalcular o `e_min` com a taxa e o `s` de hoje | [o que congela](passo-6-tamanho.md#o-que-congela-aqui-por-hash) | [`e_min`](visao-geral.md#4-a-régua-e_min-calculada-não-medida) |
| ☐ | Calcular o total de entradas pela Eq. 9 para uma queda de 1/4 (as duas comparações; vale a maior; nunca menos que 20); se não couber no orçamento, refazer para 1/3 | [a conta](metodologia.md#o-tamanho-do-experimento-pela-eq-9) | [script](../contas/miller_eq9.py) |
| ☐ | Rotular de novo as execuções do piloto com o classificador congelado | [o que congela](passo-6-tamanho.md#o-que-congela-aqui-por-hash) | |
| ☐ | Congelar por hash: o total, o `e_min`, o classificador e o arquivo fechado com os resultados por braço do piloto | [o que congela](passo-6-tamanho.md#o-que-congela-aqui-por-hash) | |
| ☐ | Se nem a reserva de 1/3 couber nas 1.000 execuções: declarar a menor queda visível com 1.000 (só pela taxa sem memória e pelo ruído) e rodar o resto | [as saídas](passo-6-tamanho.md#o-que-congela-aqui-por-hash) | [a conta](metodologia.md#o-tamanho-do-experimento-pela-eq-9) |

**Pronto quando:** o total, o `e_min` e o classificador estão congelados, antes de rodar o resto.

## Passo 7 — Rodar o resto
*O mesmo agente, a mesma entrada, só muda a memória.*

| ☐ | O que fazer | Entender | Mais detalhe |
|---|---|---|---|
| ☐ | Rodar as entradas que faltam (as seguintes da reserva), 5 repetições nos 3 braços | [rodar os braços](passo-7-rodar.md) | [plano §8.1](../02-fase-1-mitiga-erro.md#81-os-braços-o-que-se-compara) |
| ☐ | Rodar intercalado, em ordem sorteada | [execução](passo-7-rodar.md) | [plano §8.2](../02-fase-1-mitiga-erro.md#82-a-execução-como-se-roda-para-a-comparação-ser-justa) |
| ☐ | Rotular cada execução, com o classificador congelado (alvo, outros erros da unidade, outros erros, oportunidade, falhas de infraestrutura) | [rótulos](passo-7-rodar.md) | |
| ☐ | Conferir de novo uma amostra com os agentes de leitura, cegos ao braço e só com os passos do agente: se o classificador desafinou, é achado, não ajuste | [rótulos](passo-7-rodar.md) | |

**Pronto quando:** todas as execuções previstas existem e estão rotuladas. Se o piloto bastou, este passo não roda.

## Passo 8 — Medir
*O erro caiu? Foi a lição? Quanto custou? Algo piorou?*

| ☐ | O que fazer | Entender | Mais detalhe |
|---|---|---|---|
| ☐ | Medir a eficácia: diferenças pareadas por entrada (média das 5 execuções), erro-padrão sobre as entradas | [eficácia](passo-8-medir.md) | [Miller](metodologia.md#a-estatística-pelo-miller) |
| ☐ | Comparar com os dois controles (o `p` do par é o maior dos dois) | [significância](passo-8-medir.md) | [testes múltiplos](metodologia.md#múltiplos-testes-estrutura-do-veredito) |
| ☐ | Rodar a conferência sem as 20 entradas do piloto (mesmo arquivo, sem rodar o agente de novo; compara-se queda e intervalo; o veredito é da análise com todas) | [conferência](passo-8-medir.md) | [piloto interno](metodologia.md#o-piloto-interno) |
| ☐ | Medir o custo líquido (média pelo TCL; mediana e p90 por bootstrap de entradas) | [custo líquido](passo-8-medir.md) | [medido e previsto](metodologia.md#custo-medido--custo-previsto) |
| ☐ | Conferir as guardas: migração na unidade, outros erros, as duas metades das entradas, a taxa por oportunidade e a leitura de execuções (o `json` entra aqui como informação) | [guardas](passo-8-medir.md) | |
| ☐ | Reportar média (erro-padrão) e `n`; tabela pareada com diferença, erro-padrão, intervalo e correlação | [como reportar](passo-8-medir.md) | [Miller, Tabela 5](../../literature/miller-2411.00640.md) |

**Pronto quando:** há uma tabela com intervalos, no formato do Miller.

## Passo 9 — Julgar
*Qual é o resultado?*

| ☐ | O que fazer | Entender | Mais detalhe |
|---|---|---|---|
| ☐ | ⚠️ Escolher um desfecho (falta tirar as sobreposições da tabela); inconclusivo = resposta final para o par, dizendo a menor queda que dava para ver | [tabela](passo-9-julgar.md#L5) | [critério de sucesso](../02-fase-1-mitiga-erro.md#9-critério-de-sucesso) |
| ☐ | Declarar até onde vale a conclusão (um agente, as duas memórias juntas) | [escopo](passo-9-julgar.md#11-o-escopo-do-que-se-conclui) | |

**Pronto quando:** há um desfecho e o seu limite escrito.

---

## A ficha

Copie a tabela e preencha a última coluna. **O que é** leva à explicação; **De onde vem** leva ao arquivo com o dado.

| Campo | O que é e como calcular | De onde vem | Preencher |
|---|---|---|---|
| Agente, modelo e versão do prompt | [como preencher](passo-1-ficha.md#agente-modelo-e-versão-do-prompt) | [passo 1](passo-1-ficha.md#agente-modelo-e-versão-do-prompt) | |
| Memória (texto literal) | [como preencher](passo-1-ficha.md#memória-texto-literal) | [catálogo `memorias.json`](../../../analysis/registros/memorias.json) | |
| Erro-alvo | [como preencher](passo-1-ficha.md#erro-alvo) | catálogo (`description`, `nomes`) | |
| Como a regra reconhece o erro | [como preencher](passo-1-ficha.md#como-a-regra-reconhece-o-erro) | regra da mineração da unidade ([exemplo: sandbox](../../../analysis/2026-10-trace-law-flow-third/pipeline/especificas/mineracao_U_sandbox.py#L29)) | |
| Taxa histórica (`π`) e período | [o que é](passo-1-ficha.md#taxa-histórica), [como se contou](passo-1-ficha.md#frequência-do-erro-π), [fórmula](../04-relatorio-volumetria.md#L43) | volumetria da unidade ([exemplo: sandbox](../04-relatorio-volumetria.md#L54)), [script](../../../analysis/2026-10-trace-law-flow-third/pipeline/execucao/volumetria_memorias.py) | |
| Eficácia mínima inicial para compensar | [o que é, com exemplo](passo-1-ficha.md#eficácia-mínima-inicial-para-compensar), [a régua](visao-geral.md#4-a-régua-e_min-calculada-não-medida), [custo do passo](passo-1-ficha.md#custo-do-erro-s), [conta](metodologia.md#o-teste-de-viabilidade-a-triagem-dos-pares) | [volumetria, Tabela 3](../04-relatorio-volumetria.md#L100), [script](../../../analysis/2026-10-trace-law-flow-third/pipeline/execucao/volumetria_custo_passo.py) | |
| Onde roda e no que difere da produção | [como preencher](passo-1-ficha.md#onde-roda-e-no-que-difere-da-produção) | decisão sua | |
