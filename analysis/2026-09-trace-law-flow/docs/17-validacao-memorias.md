# Validação — da candidata à memória validada

> **Códigos e siglas** (`U_…`/`H_…`, Ajuste N, roadmap #N, `b3 #N`): o que cada um quer dizer está no
> [glossário](../../glossario.md).

**Para que serve este documento:** o que acontece **depois** da mineração. A mineração
([`16-procedimento-mineracao-candidatas.md`](16-procedimento-mineracao-candidatas.md)) termina numa **candidata**: um
arquivo de memória com a lição, o escopo, a evidência e o destino, e com cada número conferido por uma auditoria
independente. Isso prova que **o erro existe, assim e com essa frequência**. Não prova que a lição está certa para o
ambiente, que a causa é a que a regra supõe, nem que a memória, injetada, reduz o erro. Este documento é a escada que
leva a candidata até **memória validada**, em quatro degraus. Vale para qualquer lição, em qualquer base.

Proposto e aprovado em 19/10/2026, depois do piloto do sandbox (`U_sandbox`, base 3): as 14 candidatas do piloto passaram
na mineração, mas a releitura mostrou que várias não estavam prontas — uma mandava importar um módulo proibido em parte
dos papéis, outra mandava chamar uma ferramenta que não existe, outra brigava com o prompt (dossiê do sandbox, §2e;
`decisoes.md`, 19/10).

## Os quatro degraus

```mermaid
flowchart LR
    M["mineração<br/>(16)"] --> D1["1 · candidata<br/>o erro existe?"]
    D1 --> D2["2 · conferida<br/>a lição é coerente<br/>com o ambiente?"]
    D2 --> D3["3 · revisada<br/>a causa é essa?"]
    D3 --> D4["4 · validada<br/>injetada, reduz o erro?"]
    D2 -. "falha: corrige o script<br/>ou muda o destino" .-> D1
    D3 -. "causa outra: divide<br/>ou vira harness" .-> D1
```

| Degrau | A pergunta | Natureza | Como | Sai com |
|---|---|---|---|---|
| **1 · candidata** | o erro existe, assim e com essa frequência? | determinístico | a mineração (`16`): regras sobre a mensagem e a linha que falhou, auditoria independente, encontro medida a medida | o arquivo final e a entrada no catálogo (`registros/memorias.json`) |
| **2 · conferida** | a lição é coerente com o ambiente e com o prompt? | determinístico | as cinco checagens abaixo, por script, sem ler caso | cada memória com as checagens passando, ou a correção decidida |
| **3 · revisada** | a causa é mesmo a que a regra supõe? | investigação com agentes + o pesquisador | leitura de uma amostra por regra fixa: um leitor, um segundo leitor às cegas, concordância medida (skill `mineracao-investigacao`); o gate do pesquisador aprova o texto e o destino | a lição e o destino aprovados, com as palavras do pesquisador |
| **4 · validada** | injetada, ela reduz o erro sem criar outro? | experimento, com medida determinística | o experimento da [fase 1](../../../pocs/experimento-degrau-4/02-fase-1-mitiga-erro.md): entradas sorteadas, as mesmas rodadas sem memória, com um placebo e com a memória, ao mesmo tempo; a eficácia e o custo líquido medidos contra o braço sem memória ([desenho](../../../pocs/experimento-degrau-4/fase-1/visao-geral.md)) | a eficácia e o custo líquido medidos; **só aqui a candidata vira memória validada** |

**Até o degrau 4, a memória é hipótese com evidência.** O que se pode afirmar em cada degrau é só a pergunta dele.

**Por que o degrau 4 não é antes × depois** (decisão do Rafael, 22/12/2026). Até então esta linha dizia "primeiro em
reprodução (os casos que falharam, de novo, com a memória); depois o teste de compensação, antes × depois". As duas
comparações enganam pelo mesmo motivo, a **regressão à média**. Um período escolhido porque o erro estava alto tende a
vir seguido de um período mais baixo, com ou sem memória: no JoogleAnalytics, o erro do `pandas` foi de 57% em junho a
13% em agosto sem memória nenhuma ([volumetria](../../../pocs/experimento-degrau-4/04-relatorio-volumetria.md)). Um
caso que falhou uma vez muitas vezes passa quando roda de novo, por sorte. Sem um braço sem memória rodando as mesmas
entradas ao mesmo tempo, essa queda seria creditada à memória. A linha de base congelada do `b3 #39` continua, com
outro papel: o teto de economia, a taxa e o custo de cada papel, e o **acompanhamento depois da adoção** (notar quando
o modelo ou o prompt mudam). Ela não é a prova de que a memória funciona.

## Degrau 2 · as cinco checagens

Todas determinísticas, sobre o arquivo final da memória, as listas de imports autorizados (que a mensagem de erro traz)
e o prompt de cada papel. Nenhuma lê texto de caso.

| # | Checagem | A regra | Falha quando | Exemplo (piloto do sandbox) |
|---|---|---|---|---|
| 1 | **coerência com o ambiente** | todo nome que a memória manda usar ou importar existe no papel: o **interpretador** aceita o módulo (está em todas as listas da mensagem de erro do papel, ou, sem lista, um import dele rodou), ou é ferramenta declarada no prompt (os `def`), ou é função do Python que o interpretador aceita (testada); sem nada do interpretador sobre o papel, vale a lista do prompt, e o resultado diz a fonte (Ajuste 28) | a memória manda usar o que o papel não tem | a memória global "importe `pd`" valeria também em papéis sem `pandas` na lista |
| 2 | **conflito com o prompt** | o prompt do papel não manda o contrário do que a memória diz | a memória proíbe o que o prompt pede (ou o prompt manda usar o que a memória diz que não existe) | a memória "não chame `globals`" no papel cujo prompt manda verificar se a variável existe |
| 3 | **repete o prompt** | o conteúdo da memória não está já escrito no prompt do papel | o prompt já diz isso e o agente ignora — a memória repetiria a mesma instrução | a lista de imports autorizados já está nos 16 prompts (base 1) |
| 4 | **recorrência** | a memória passa na régua de memória rara: pelo menos 3 execuções em pelo menos 2 meses | poucos casos: a memória fica monitorada, não injetada | 6 das 14 memórias do piloto |
| 5 | **uma causa só** | a memória não junta sub-causas com lições diferentes (por exemplo, o mesmo nome barrado usado para depurar e para verificar) | a parte mistura causas: divide-se antes de injetar | a parte E junta a depuração e a verificação com valor padrão |

**O que cada falha pede:** a 1 e a 5 corrigem o script específico (com nova validação pelo `validador-de-script`); a 2
costuma mudar o destino para harness; a 3 e a 4 são decisão do pesquisador (manter, monitorar ou descartar).

**A checagem 5 hoje (30/10/2026).** Nenhum script de mineração grava o campo `causas`; por isso o `conferir_memorias.py`
a devolve "não verificável" e o pesquisador a decide com a evidência (`decisoes_degrau2.json`). O script que minera não
pode ser também quem prova que a memória tem uma causa só (seria circular): a confirmação independente é a leitura do
degrau 3, que registra `causa` e `licao` de cada caso. Quando for automatizada, `causas` entra na granularidade da lição da
memória — a lição é o que a memória carrega, e causas com a mesma lição levam o mesmo rótulo —, e a classificação nasce da
investigação e é recalculada pela auditoria independente (roadmap da base 3, #59; `decisoes.md`, 30/10).

**Limite:** as checagens 1 (ferramentas), 2 e 3 precisam do prompt; a 1 (módulos e funções do Python) confere pelo
interpretador onde ele mostra o papel, e cai no prompt onde não mostra. Numa base sem prompt (a base 3), usa-se o prompt
de uma base com trace completo (base 1 ou 2), do mesmo papel e, se possível, do mesmo período — é aproximação, e o
resultado diz qual prompt usou.

## O que é humano e o que não é

- **Script:** os degraus 1 e 2, e a medida do 4.
- **Agentes, com regra fixa e segundo leitor:** a leitura de casos do degrau 3.
- **O pesquisador:** o destino quando a evidência é ambígua, o texto da lição (gate do degrau 3), a decisão sobre as
  falhas 3 e 4 do degrau 2, o desenho do experimento do degrau 4 e a severidade (`impact`), que espera o gold-standard
  anotado (`b1 #11`).

## Onde o degrau fica registrado

O catálogo das memórias (`analysis/registros/memorias.json`) registra cada memória fechada na mineração, isto é, no
degrau 1. O degrau 2 roda por script (Ajuste 25, 20/10/2026):

```
uv run python analysis/2026-09-trace-law-flow-second/scripts/extrair_prompts_base2.py --trace <trace com prompt> --saida <fora do repo>/prompts.jsonl
uv run python analysis/2026-09-trace-law-flow-second/scripts/extrair_ambiente_base2.py --trace <trace> --saida <ambiente.json>
uv run python .claude/skills/mineracao-candidata/scripts/conferir_memorias.py --prompts <fora do repo>/prompts.jsonl \
    --ambiente <ambiente.json> --funcoes analysis/registros/funcoes_sandbox.json --saida <conferencia.json> [--registrar]
```

O primeiro extrai o prompt de cada papel e versão (o texto fica fora do repositório). O segundo grava o que o
interpretador mostrou de cada papel: as listas da mensagem de erro "Authorized imports are: [...]" e os módulos
importados em passos sem erro (só nomes, meses e contagens). Na base 3, que só guarda erros, o ambiente sai da tabela
`imports_autorizados.csv` da mineração do sandbox (`pipeline/validacao/ambiente_da_mineracao.py`). O terceiro roda as
cinco checagens sobre o catálogo e, com `--registrar`, grava em cada entrada a `conferencia` (o resultado de cada
checagem, os arquivos e a régua usados) e o `degrau` (2 só se as cinco passam ou são decididas pelo pesquisador).

**Por que o interpretador e não o prompt (Ajuste 28, 21/10/2026):** na mesma execução, o prompt não lista o `json` e o
`import json` roda — 531 de 531 nas bases 1 e 2 — e o smolagents permite isso (um interpretador passado de fora não
recebe a lista do agente; dossiê do sandbox, §2h, 18–21). Pelo prompt, a memória "importe `json`" seria reprovada estando
certa. As checagens 2 e 3 continuam pelo prompt: são o conflito e a repetição *do prompt*.

**A decisão do pesquisador:** numa checagem que o script não fecha — a 5 sem a classificação de uso, ou um "parcial"
que o pesquisador lê como ruído — ele aceita o resultado com o motivo:
`conferir_memorias.py --prompts … --decidir <id> <checagem> --motivo "…" --por <quem>`. O script grava, em
`analysis/registros/decisoes_degrau2.json`, o resultado e os motivos daquele momento; depois a checagem sai "decidido
pelo pesquisador" (nunca "passa"), e só enquanto o script der o mesmo resultado com os mesmos motivos — se mudar, a
decisão deixa de valer e o resultado diz por quê.

**Um papel em que a memória global não vale** (Ajuste 30, 26/10/2026): quando o pesquisador decide que uma memória global
não deve valer num papel — o bilhete mandaria fazer o que o ambiente desse papel barra, por evidência que a base da
mineração não vê —, `catalogar_memoria.py --excluir <id> <papel> --motivo "…"` grava na entrada do catálogo o
`nao_vale_em` (o papel, a data, o porquê). A exclusão passa de uma mineração para a outra; o degrau 2 não confere a
memória nesse papel (o resultado diz quais foram excluídos), e um injetor de memórias não a injeta nele. O primeiro caso:
a memória C do sandbox no managerAgent (dossiê do sandbox, §2h, 27–28).

**Uma memória que só vale junto com outra** (Ajuste 31, 30/10/2026): quando o erro é uma linha com dois problemas e cada
memória cobre um, o pesquisador pode deixar o texto de cada uma como está e escrever a dependência:
`catalogar_memoria.py --junto-com <id> <outro_id> --motivo "…"` grava o `vale_junto_com` na entrada. Passa de uma
mineração para a outra, e o catálogo avisa (`ALARME`) se a outra deixar de chegar aonde esta vale — sumir, ficar
monitorada, ser excluída do papel. O primeiro caso: a C.JoogleAnalytics do sandbox (o `pandas`) só vale junto com a C
(o `json`), porque a linha que falha no JoogleAnalytics esquece os dois imports (dossiê do sandbox, §2h, 31). Os nomes que cada memória manda usar ou evitar vêm do campo
`validation.nomes` do arquivo final (esquema 0.4), que o catálogo copia. A instrução do prompt que induz um nome (a
checagem 2) fica no item do sinal de harness no `monitoramento.json` (`instrucao_prompt`, `nomes_induzidos`).

**O degrau 3 no catálogo** (Ajuste 32, 09/11/2026): depois da leitura dos dois leitores e do gate do pesquisador,
`catalogar_memoria.py --revisar <id> --causa <casos>/<lidos> --motivo "…" --evidencia "…"` grava na entrada o `revisao`
(a data, a causa confirmada nos casos lidos, a decisão, onde está a evidência e o texto aprovado) e põe o `degrau` em 3.
A revisão vale para aquele texto: se o `correction_guidance` mudar, o `--conferir` recusa o degrau 3 e o
`conferir_memorias.py` volta a dar 2. Uma mineração nova começa sem revisão, como começa sem conferência.

## O primeiro caso

O sandbox (`U_sandbox`, base 3): 14 candidatas no degrau 1 (19/10), 16 entradas no catálogo depois da divisão pelo
ambiente. As 3 que vão para o agente (C, C.JoogleAnalytics e E) chegaram ao degrau 3 em 09/11: a causa se confirmou em
30 de 30, 30 de 30 e 27 de 30 casos lidos, e o pesquisador aprovou o texto de cada uma. As outras 13 seguem monitoradas.
O caminho está no [dossiê](../../2026-10-trace-law-flow-third/propostas/U_sandbox/dossie_base3.md), §2f a §2h, e no
roadmap da base 3, `b3 #50`. O degrau 4 é o experimento da [fase 1](../../../pocs/experimento-degrau-4/02-fase-1-mitiga-erro.md),
com a C.JoogleAnalytics e a C juntas; o `b3 #39` guarda a linha de base e o acompanhamento depois da adoção.
