# Fase 1 — checklist de condução do experimento

**A pergunta:** esta memória, neste agente, reduz o erro que ela descreve? E compensa o custo em tokens?

**Em uma frase:** rodamos o mesmo agente, com as mesmas entradas, sem a memória, com um texto neutro e com a memória, e contamos em quantas execuções o erro aparece.

## Índice

| Ir para | Pergunta | Arquivo do passo |
|---|---|---|
| [Passo 0 — Ambiente](#passo-0--ambiente-pronto) | Posso rodar sem causar efeito no mundo real? | [abrir](passo-0-ambiente.md) |
| [Passo 1 — Ficha](#passo-1--escolher-o-que-testar-a-ficha) | Qual agente, memória e erro? | [abrir](passo-1-ficha.md) |
| [Passo 2 — Entradas](#passo-2--montar-as-entradas) | Com o que o agente vai rodar? | [abrir](passo-2-entradas.md) |
| [Passo 3 — Classificador](#passo-3--preparar-o-classificador) | Quem diz "errou"? | [abrir](passo-3-classificador.md) |
| [Passo 4 — Sonda](#passo-4--sonda-o-erro-ainda-existe) | O erro ainda existe? | [abrir](passo-4-sonda.md) |
| [Passo 5 — Piloto](#passo-5--piloto-medir-o-agente-de-hoje-sem-memória) | Quais são os números de hoje? | [abrir](passo-5-piloto.md) |
| [Passo 6 — Pré-registro](#passo-6--pré-registro-travar-as-regras) | O que não muda mais? | [abrir](passo-6-pre-registro.md) |
| [Passo 7 — Rodar](#passo-7--rodar-o-experimento) | Só a memória muda? | [abrir](passo-7-rodar.md) |
| [Passo 8 — Medir](#passo-8--medir) | Caiu? Foi a lição? Quanto custou? | [abrir](passo-8-medir.md) |
| [Passo 9 — Julgar](#passo-9--julgar) | Qual o resultado? | [abrir](passo-9-julgar.md) |
| [A ficha](#a-ficha) | O que preencher por alvo | [como preencher](passo-1-ficha.md) |

**Ordem de consulta:** este checklist → o arquivo do passo (o porquê e o como) → [metodologia](metodologia.md) (as contas, rascunho). **Apoio:** [visão geral](visao-geral.md) · [literatura](literatura.md) · [roadmap](roadmap.md) · [volumetria](../04-relatorio-volumetria.md) · [plano da fase 1](../02-fase-1-mitiga-erro.md) (aprovado em 13/11; será apagado quando os passos forem fechados)

**Como usar:** siga os passos em ordem e troque ☐ por ☑ ao concluir. ⚠️ indica que falta uma decisão, registrada no [roadmap](roadmap.md).

> Os links com `#L` apontam para linhas. Se um documento for editado, os números precisam ser conferidos.

---

## Passo 0 — Ambiente pronto
*Posso rodar o agente sem causar efeito no mundo real?*

| ☐ | O que fazer | Entender | Mais detalhe |
|---|---|---|---|
| ☐ | Ler o código dos agentes | [preparação](passo-0-ambiente.md#6-preparação--o-que-precisa-estar-fechado-antes-do-estágio-0) | [plano §3](../02-fase-1-mitiga-erro.md#L224) |
| ☐ | Obter aprovações (compliance e tutor) | [regra de contenção](passo-0-ambiente.md#L17) | |
| ☐ | Separar ferramentas que leem das que escrevem | [ferramentas](passo-0-ambiente.md#L13) | [execução](../02-fase-1-mitiga-erro.md#L702) |
| ☐ | Fixar modelo e parâmetros | [modelo](passo-0-ambiente.md#L14) | |
| ☐ | Garantir sessão nova a cada repetição | [memória da plataforma](passo-0-ambiente.md#L15) | |
| ☐ | ⚠️ Definir como a memória entra | [injeção](passo-0-ambiente.md#L11) | [plano §7](../02-fase-1-mitiga-erro.md#L637) |
| ☐ | ⚠️ Definir de onde se lê o trace | [trace](passo-0-ambiente.md#L12) | |

**Pronto quando:** uma execução roda do começo ao fim e o trace pode ser recuperado por identificador.

## Passo 1 — Escolher o que testar (a ficha)
*Qual agente, qual memória, qual erro?*

| ☐ | O que fazer | Entender | Mais detalhe |
|---|---|---|---|
| ☐ | Entender os conceitos | [eficácia](passo-1-ficha.md#antes-o-que-é-eficácia), [frequência `π`](passo-1-ficha.md#frequência-do-erro-π), [custo do erro `s`](passo-1-ficha.md#custo-do-erro-s) | [custo da memória `c`](passo-1-ficha.md#custo-da-memória-c), [`e_min`](passo-1-ficha.md#eficácia-mínima-e_min-o-teste-de-viabilidade) |
| ☐ | Preencher uma [ficha](#a-ficha) por par | [como preencher](passo-1-ficha.md#15-como-preencher-a-ficha-do-par) | [catálogo de memórias](../../../analysis/registros/memorias.json) |
| ☐ | Conferir a memória (`degrau` 3, erro daquele agente) e o teste de viabilidade (`e_min` < 100%) | [teste de viabilidade](passo-1-ficha.md#eficácia-mínima-e_min-o-teste-de-viabilidade) | [metodologia](metodologia.md#L43) |
| ☐ | ⚠️ Fechar as decisões deste passo | | [roadmap](roadmap.md#passo-1--ficha) |

**Pronto quando:** cada par tem a ficha preenchida, o resultado do teste anotado, e outra pessoa, lendo a ficha, sabe dizer se uma execução teve o erro.

## Passo 2 — Montar as entradas
*Com o que o agente vai rodar?*

**Gatilho:** entradas que já fizeram o agente errar. **Sorteado:** amostra da produção, sem olhar se errou.

| ☐ | O que fazer | Entender | Mais detalhe |
|---|---|---|---|
| ☐ | Entender por que há dois conjuntos | [os dois conjuntos](passo-2-entradas.md#os-dois-conjuntos), [com e sem memória](passo-2-entradas.md#em-quais-entradas-se-compara-com-e-sem-memória) | [gatilho e sorteado](visao-geral.md#L38) |
| ☐ | ⚠️ Montar o gatilho e o sorteado, em ordem sorteada e congelada (as primeiras vão para o piloto) | [como montar na prática](passo-2-entradas.md#como-montar-na-prática-) | [roadmap](roadmap.md#passo-2--entradas) |
| ☐ | Conferir o estoque: o gatilho tem entradas distintas para o piloto e o final? (a sonda não entra na conta) | [quantas entradas](passo-2-entradas.md#quantas-entradas) | [passo 4](passo-4-sonda.md#o-que-a-sonda-faz) |
| ☐ | Cuidar da higiene (sem quase iguais, mesmas entradas em todos os braços) | [regras de higiene](passo-2-entradas.md#regras-de-higiene) | [o cuidado com o gatilho](passo-2-entradas.md#o-cuidado-com-o-gatilho-o-erro-que-veio-por-azar) |
| ☐ | Saber qual conjunto cada estágio usa | [por estágio](passo-2-entradas.md#qual-conjunto-em-cada-estágio) | |

**Pronto quando:** as duas reservas estão ordenadas e congeladas com hash, dentro do ambiente.

## Passo 3 — Preparar o classificador
*Quem diz "errou" ou "não errou"?*

| ☐ | O que fazer | Entender | Mais detalhe |
|---|---|---|---|
| ☐ | Entender o classificador que já existe | [o que já existe](passo-3-classificador.md#o-que-já-existe) | [o que se conferiu](passo-3-classificador.md#o-que-se-conferiu-07122026-base-1-nesta-máquina) |
| ☐ | ⚠️ Escrever o script que rotula, com testes | [o script](passo-3-classificador.md#o-script-que-rotula-a-escrever), [exemplo](passo-3-classificador.md#um-exemplo-inventado) | [roadmap](roadmap.md#passo-3--classificador) |
| ☐ | ⚠️ Confirmar o formato em que as execuções serão gravadas | [formatos](passo-3-classificador.md#o-que-já-existe) | [roadmap](roadmap.md#passo-3--classificador) |
| ☐ | Definir o alvo de cada par pelo catálogo, e a regra ampla | [alvo](passo-3-classificador.md#qual-é-o-alvo-de-cada-par-o-catálogo-de-memórias), [regra ampla](passo-3-classificador.md#os-outros-erros-regra-ampla) | |
| ☐ | Rodar o script num teste, corrigir o que aparecer e anotar o hash | [o que fazer](passo-3-classificador.md#o-que-fazer) | |

**Pronto quando:** o script roda num teste, com execuções com e sem o erro, dá o rótulo certo, o que apareceu foi corrigido e a versão do código está anotada.

## Passo 4 — Sonda: o erro ainda existe?
*Vale a pena continuar?*

| ☐ | O que fazer | Entender | Mais detalhe |
|---|---|---|---|
| ☐ | Fixar o número de execuções antes de rodar (`p_mín` provisório de 10%: 30) | [quantas execuções](passo-4-sonda.md#quantas-execuções), [por que fixo](passo-4-sonda.md#por-que-número-fixo-não-distorce-a-estimativa), [o teto](passo-4-sonda.md#o-teto-o-que-zero-erros-ainda-diz), [de onde vem o 30](passo-4-sonda.md#de-onde-vem-o-30-a-menor-frequência-que-vale-medir) | [fórmula](metodologia.md#tamanho-de-amostra-da-sonda-confiança-de-desenho) |
| ☐ | Se o gatilho tem menos de 30 entradas distintas: procurar mais; senão repetir por igual e anotar quantas eram | [poucas entradas](passo-4-sonda.md#quando-o-gatilho-tem-poucas-entradas-distintas) | [entradas repetidas](metodologia.md#entradas-repetidas-na-sonda) |
| ☐ | Rodar no gatilho, sem memória, nas primeiras entradas da reserva congelada (as execuções não entram no piloto) | [a sonda](passo-4-sonda.md#o-que-a-sonda-faz) | [passo 2](passo-2-entradas.md#qual-conjunto-em-cada-estágio) |
| ☐ | Registrar o resultado da sonda: erro visto, segue (com 1 ou 2 erros, anotar "taxa incerta, confirmar no piloto"); zero erros, não testável hoje (com ressalva se menos de 15 entradas distintas). Antes de fechar um zero, conferir que a sonda não falhou | [a regra](passo-4-sonda.md#a-regra-qualquer-erro-segue), [o que sai](passo-4-sonda.md#o-que-sai) | [entradas repetidas](metodologia.md#entradas-repetidas-na-sonda) |
| ☐ | ⚠️ Escrever o script do replay e o detector do erro no código, com testes | [o replay](passo-4-sonda.md#o-replay-de-passo) | [mecânica do replay](metodologia.md#mecânica-do-replay-de-passo) |
| ☐ | ⚠️ Ter o formato da injeção fechado antes do replay com memória | [injeção](passo-4-sonda.md#o-replay-de-passo) | [passo 0](passo-0-ambiente.md) |
| ☐ | Anotar a regra do replay antes de rodar (até 3 passos, 20 reenvios por versão em cada; referência: queda de 3 em cada 20 respostas; o pesquisador decide) | [a regra](passo-4-sonda.md#quando-há-sinal-uma-regra-de-referência), [quantos passos](passo-4-sonda.md#quantos-passos-se-reenviam) | [a regra e as tabelas](metodologia.md#a-regra-de-referência-do-sem-sinal), [quantos passos](metodologia.md#quantos-passos-se-reenviam-no-replay), [porta zero](../02-fase-1-mitiga-erro.md#L556) |
| ☐ | Rodar o replay (até 3 passos, 20 sem e 20 com memória) e gravar o resultado de cada passo e o somado | [o replay](passo-4-sonda.md#o-replay-de-passo) | [mecânica do replay](metodologia.md#mecânica-do-replay-de-passo) |
| ☐ | Registrar o desfecho do par (segue, adiado ou não testável hoje) e as conferências | [o que sai](passo-4-sonda.md#o-que-sai) | |

**Pronto quando:** cada par está como "segue", "adiado" ou "não testável hoje", com o número de execuções fixado antes de rodar e o resultado anotado.

## Passo 5 — Piloto: medir o agente de hoje (sem memória)
*Quais são os números reais?*

| ☐ | O que fazer | Entender | Mais detalhe |
|---|---|---|---|
| ☐ | ⚠️ Decidir quantas entradas e repetições o piloto roda, e rever o `p_mín` da sonda | [tamanho do piloto](passo-5-piloto.md#tamanho-do-piloto-a-definir) | [roadmap](roadmap.md#passo-5--piloto) |
| ☐ | Medir com que frequência o erro acontece hoje (entradas sorteadas, sem memória) | [o passo 5](passo-5-piloto.md) | [relatório da volumetria](../04-relatorio-volumetria.md) |
| ☐ | Medir quanto o erro volta nas entradas do gatilho (sem usar as execuções da sonda) | [o passo 5](passo-5-piloto.md) | [sonda](passo-4-sonda.md) |
| ☐ | Medir o quanto o resultado depende da entrada e escolher entradas × repetições | [o passo 5](passo-5-piloto.md) | [fórmula](metodologia.md#3-ρ-entre-e-dentro-de-inputs) |
| ☐ | Medir o custo da execução e do passo em que o erro acontece | [o passo 5](passo-5-piloto.md) | [script](../../../analysis/2026-10-trace-law-flow-third/pipeline/execucao/volumetria_custo_passo.py) |
| ☐ | ⚠️ Conferir o classificador contra dois leitores | [o passo 5](passo-5-piloto.md) | [classificador](passo-3-classificador.md) |
| ☐ | ⚠️ Conferir que o injetor entrega a memória no formato do passo 0 | [conferir o injetor](passo-5-piloto.md#conferir-o-injetor-) | [passo 0](passo-0-ambiente.md) |
| ☐ | Escrever o texto neutro (placebo) de cada memória | [o passo 5](passo-5-piloto.md) | |

**Pronto quando:** para cada par há a frequência do erro hoje, a reprodução no gatilho, as entradas e repetições escolhidas, o custo, o classificador conferido e o placebo escrito.

⚠️ Em aberto, sem ser tarefa: a análise de poder (Miller) pede também o braço com memória, que o piloto não mede ([roadmap](roadmap.md#adendo--05122026-lacuna-na-análise-de-poder)).

## Passo 6 — Pré-registro: travar as regras
*O que não pode mais mudar?*

| ☐ | O que fazer | Entender | Mais detalhe |
|---|---|---|---|
| ☐ | ⚠️ Fechar orçamento, limite de piora e levas | [em aberto](roadmap.md#14-em-aberto-não-muda-o-desenho) | [roadmap](roadmap.md) |
| ☐ | Ler Berger e Hsu (1996) | [em aberto](roadmap.md#em-aberto-no-texto-original) | [testes múltiplos](metodologia.md#L139) |
| ☐ | Congelar tudo por hash | [o que entra](passo-6-pre-registro.md#L5) | [plano §6.3](../02-fase-1-mitiga-erro.md#L614) |

**Pronto quando:** o documento está aprovado, com hash, antes de qualquer dado do experimento final.

## Passo 7 — Rodar o experimento
*O mesmo agente, a mesma entrada, só muda a memória.*

| ☐ | O que fazer | Entender | Mais detalhe |
|---|---|---|---|
| ☐ | Preparar os três braços | [braços](visao-geral.md#3-os-braços) | [plano §8.1](../02-fase-1-mitiga-erro.md#L652) |
| ☐ | Rodar intercalado, em ordem sorteada | [execução](passo-7-rodar.md#L9) | [plano §8.2](../02-fase-1-mitiga-erro.md#L702) |
| ☐ | Rotular cada execução | [rótulos](passo-7-rodar.md#L14) | |

**Pronto quando:** todas as execuções previstas existem e estão rotuladas.

## Passo 8 — Medir
*O erro caiu? Foi a lição? Quanto custou? Algo piorou?*

| ☐ | O que fazer | Entender | Mais detalhe |
|---|---|---|---|
| ☐ | Medir a eficácia | [eficácia](passo-8-medir.md#L5) | [análise](../02-fase-1-mitiga-erro.md#L847) |
| ☐ | Comparar com os dois controles | [significância](passo-8-medir.md#L10) | [testes múltiplos](metodologia.md#L139) |
| ☐ | ⚠️ Medir o custo líquido | [custo líquido](passo-8-medir.md#L15) | [medido e previsto](metodologia.md#L146) |
| ☐ | Conferir as guardas | [guardas](passo-8-medir.md#L20) | |

**Pronto quando:** há uma tabela por par, com intervalos.

## Passo 9 — Julgar
*Qual é o resultado de cada par?*

| ☐ | O que fazer | Entender | Mais detalhe |
|---|---|---|---|
| ☐ | ⚠️ Escolher um desfecho por par | [tabela](passo-9-julgar.md#L5) | [critério de sucesso](../02-fase-1-mitiga-erro.md#L747) |
| ☐ | Declarar até onde vale a conclusão | [escopo](passo-9-julgar.md#11-o-escopo-do-que-se-conclui) | |

**Pronto quando:** cada par tem um desfecho e o seu limite escrito.

---

## A ficha

Copie a tabela para cada par e preencha a última coluna. **O que é** leva à explicação; **De onde vem** leva ao arquivo com o dado.

| Campo | O que é e como calcular | De onde vem | Preencher |
|---|---|---|---|
| Agente, modelo e versão do prompt | [como preencher](passo-1-ficha.md#agente-modelo-e-versão-do-prompt) | [passo 1](passo-1-ficha.md#agente-modelo-e-versão-do-prompt) | |
| Memória (texto literal) | [como preencher](passo-1-ficha.md#memória-texto-literal) | [catálogo `memorias.json`](../../../analysis/registros/memorias.json) | |
| Erro-alvo | [como preencher](passo-1-ficha.md#erro-alvo) | catálogo (`description`, `nomes`) | |
| Como a regra reconhece o erro | [como preencher](passo-1-ficha.md#como-a-regra-reconhece-o-erro) | regra da mineração da unidade ([exemplo: sandbox](../../../analysis/2026-10-trace-law-flow-third/pipeline/especificas/mineracao_U_sandbox.py#L29)) | |
| Taxa histórica (`π`) e período | [o que é](passo-1-ficha.md#taxa-histórica), [como se contou](passo-1-ficha.md#frequência-do-erro-π), [fórmula](../04-relatorio-volumetria.md#L43) | volumetria da unidade ([exemplo: sandbox](../04-relatorio-volumetria.md#L54)), [script](../../../analysis/2026-10-trace-law-flow-third/pipeline/execucao/volumetria_memorias.py) | |
| Eficácia mínima inicial para compensar | [o que é, com exemplo](passo-1-ficha.md#eficácia-mínima-inicial-para-compensar), [a régua](visao-geral.md#4-a-régua-e_min-calculada-não-medida), [custo do passo](passo-1-ficha.md#custo-do-erro-s), [conta](metodologia.md#L36) | [volumetria, Tabela 3](../04-relatorio-volumetria.md#L100), [script](../../../analysis/2026-10-trace-law-flow-third/pipeline/execucao/volumetria_custo_passo.py) | |
| Onde roda e no que difere da produção | [como preencher](passo-1-ficha.md#onde-roda-e-no-que-difere-da-produção) | decisão sua | |
