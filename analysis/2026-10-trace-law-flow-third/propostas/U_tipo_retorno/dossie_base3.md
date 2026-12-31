# Dossiê — "retorno pode chegar como string" (`U_tipo_retorno`) na base 3

> Códigos e siglas: [glossário](../../../glossario.md). Decisões: [`decisoes.md`](../../../decisoes.md) (09/12, 29/12 e 31/12).
> O que falta: [roadmap da base 3](../../docs/04-roadmap.md), #65 a #68.

**Rodada:** `observada_dbd40c0f4d3604b1` · **População:** 5.356 erros, 3.496 execuções · **Contagens:** 08 a 30/12/2026, no
ambiente da base, pelos scripts de [`pipeline/validacao/`](../../pipeline/validacao/) (nenhum muda a rodada nem grava caso).

**Estado:** 3.141 dos 5.356 erros têm destino, decidido pelo Rafael em 31/12 (**§7, o quadro que vale**). Faltam 2.215 sem
investigação. Nada entrou no catálogo, e o pipeline ainda conta os 5.356 aqui até os Ajustes e a rodada nova.

## 1 · As formas do erro

| Forma | Erros |
|---|---:|
| Texto tratado como dicionário | 2.685 |
| `json.loads` que falha no 1º caractere | 1.367 |
| Texto numa conta | 451 |
| Método em algo que parece lista | 338 |
| JSON com caractere de controle | 156 |
| Resto | 359 |

`contar_formas_tipo_retorno.py`. As partes abaixo **não somam a unidade**: são recortes por causa, não por forma.

## 2 · Problema 1 — o agente acessa o retorno sem converter (candidata a memória)

**O grupo:** 1.401 erros, 966 execuções, só no ContestacaoCivel, só em julho (368) e agosto (1.033) de 2026. Seis ferramentas
cujo contrato, lido no prompt da base 1, promete um texto JSON: `get_peticao_inicial_from_pasta`, `ingestao_peticao_inicial`,
`plano_mestre_contestacao`, `busca_hibrida`, `geracao_seccional_contestacao`, `auditoria_coerencia`. A base 3 não tem o prompt:
o contrato lá é suposto igual.

| Pergunta (limite fixado antes) | Resultado |
|---|---|
| A ferramenta é chamada no próprio passo do erro? (≥ 90%) | 1.392 de 1.401 |
| É só o ContestacaoCivel? (≥ 95%) | 1.401 de 1.401 |
| O tropeço seguinte do mesmo tipo é em outra das seis? (maioria) | 295 de 315 |
| As seis devolvem JSON válido? (falhas ≤ 5% do grupo) | **não:** 596 falhas, limite 70 → problema 2 |

`validar_hipotese_tipo_retorno.py`.

**A cascata: o passo seguinte** (`analisar_cascata_tipo_retorno.py`, versão 1; 736 dos 1.401 erram de novo):

| No passo seguinte, o agente | Casos | Sem erro |
|---|---:|---:|
| converte todas as que usa | 566 | 65% |
| converte só algumas | 254 | 6% |
| não converte | 305 | 23% |
| não usa ferramenta do grupo | 276 | 76% |

- **Converter tudo basta?** Parcial (65%; limites 75% e 50%). Quem converte todas quase não repete o erro (3 de 197 erros); o
  que sobra é sobretudo o problema 2 (113 de 197).
- **Uma lição geral serve?** Geral, mais notas por ferramenta: 59% dos 736 são da conversão (limites 70% e 40%).
- **Os outros se concentram?** Não: as duas ferramentas mais frequentes somam 20% de 304. A única nota específica visível é a
  de `plano_mestre_contestacao`, com 29 dos 32 erros de chave ou índice que não existe; as chaves não foram lidas.
- **Versão 2 (segue as funções auxiliares):** as falhas de `json.loads` sem ligação com as seis caem de 167 para 161. As linhas de
  veredito dela não foram transcritas; os números acima são da versão 1.

**Memória ou harness?** **Os dois** (31/12): candidata a memória, com sinal de harness registrado junto (§7). O que se sabia em 09/12: A favor da memória: o contrato
diz que é texto, e o agente converte no passo seguinte. A favor do harness: um papel só, um fato fixo da ferramenta, e o prompt
lido na base 1 não diz para converter. Na base 2, 12 de 223 execuções erraram, e o `json` estar ou não na lista de imports não
fez diferença (0 de 20 contra 12 de 203, p = 0,61). O que decide é o degrau 4. Consertos de harness a sugerir junto: dizer no
prompt que as seis devolvem texto, ou devolver um dicionário.

**Texto da candidata, aprovado pelo Rafael em 29/12:** "Estas ferramentas devolvem texto JSON:
`get_peticao_inicial_from_pasta`, `ingestao_peticao_inicial`, `plano_mestre_contestacao`, `busca_hibrida`,
`geracao_seccional_contestacao`, `auditoria_coerencia`. Converta cada retorno com `json.loads`, a partir da variável, antes de
acessar as chaves. Não copie o texto impresso para o código."

É o texto do degrau 1. A aprovação do degrau 3 vem depois da leitura de casos. O texto não resolve o problema 2: quando a
ferramenta não devolve JSON, converter também falha.

## 3 · Problema 2 — a ferramenta não devolve JSON (harness)

584 falhas de `json.loads` no retorno direto das seis (a primeira contagem deu 583); 529 falham no 1º caractere.
**Destino: `H_contrato_ferramenta`** (09/12, confirmado pelo Rafael em 31/12 depois da leitura de casos, §7).

| O que se mediu | Resultado | Script |
|---|---|---|
| O que veio no lugar do JSON | **sem resposta:** 81% não imprimiram antes da falha | `classificar_retorno_nao_json.py` |
| Alguma recuperação funciona melhor? | nenhuma: erro geral de 28% no passo seguinte. A regra apontou "desiste" (5%), que é artefato: a resposta final quase nunca erra | `analisar_recuperacao_json.py` |
| A mesma chamada, convertida de novo, passa? | 118 de 213 (55%, limite 50%): falha passageira, por pouca margem | `fechar_hipotese_json_tipo_retorno.py` |
| Como a execução termina | quem desiste (94): 78% pausada; quem tenta de novo (427): 90% encerrada. Associação, não causa | idem |
| Concentração por dia | **sem resposta:** a primeira rodada usou a data do lote; o script foi corrigido e não rodou de novo | idem |

**Hipótese em aberto:** o que a ferramenta devolve quando falha. O trace não mostra; a pergunta é para a equipe dela. O subtipo
(contrato, tempo esgotado ou infra de LLM) depende disso.

## 4 · Problema 3 — o agente cola o retorno impresso no código

Em vez de converter a variável, o agente escreve o texto do retorno dentro do código e passa esse texto ao `json.loads`.
`conferir_texto_colado_json.py` comparou o texto com as observações e as mensagens de erro dos passos anteriores, em todas as
falhas de `json.loads` da unidade:

- **156 de 156 textos escritos no código são cópia** do que o agente já tinha visto (limite 70% para "são da `U_repr_colado`");
- 153 no ContestacaoCivel e 1 em cada um de AgenteTestemunhas, JoogleAnalytics e OBFCivel;
- **151 falham por caractere de controle**. É compatível com a quebra de linha do JSON (`\n`), que vira quebra real quando o
  texto é colado numa string comum do Python; esse passo não foi reproduzido.

Na cascata, 150 das 161 falhas sem ligação com as seis são deste tipo.

**Limite:** as mensagens de erro anteriores entram na comparação, e a mensagem traz a linha que falhou. Quando o agente cola pela
segunda vez, a cópia pode ser do próprio texto dele; isso não muda o gesto, mas os 156 não são 156 cópias independentes.

**Destino (aprovado pelo Rafael em 29/12):** `U_repr_colado`, candidata a memória, sem unidade nem memória nova. Até o Ajuste e a
rodada nova (#66), o pipeline ainda conta os 156 em `U_tipo_retorno`.

## 5 · O que ficou de fora (antes das medidas do §6)

| Fatia | Erros | O que se sabe |
|---|---:|---|
| Ferramentas sem retorno declarado (RespostaBacen) | 364 | pelo critério de 16/11, memória |
| Ferramentas que prometem dicionário e entregam texto | 200 | irmãs do problema 2 |
| Texto como dicionário, sem origem única | 649 | 521 têm duas origens na linha |
| Texto numa conta | 451 | 1 papel |
| Método em algo que parece lista | 338 | tipo não determinado |
| Outras falhas de `json.loads` | não recontadas | a contagem de 08/12 dava 807 fora do grupo e 219 sem origem, e incluía os 156 do §4 |

## 6 · A ferramenta devolveu uma frase de erro e o agente a usou como resultado

Quando a ferramenta falha, o embrulho dela devolve a falha como texto ("Error calling tool…", "Input validation error…") e o
código segue. O agente abre essa frase como dicionário, ou a passa ao `json.loads`, e o erro que aparece não diz a causa.
A mensagem do interpretador traz o valor aberto, então dá para contar (`classificar_valor_tratado_como_dict.py`, 30/12):

| Fatia | Erros | Frases de erro | Leitura (limites 70% e 40%, fixados antes) |
|---|---:|---:|---|
| As seis que prometem texto JSON | 1.401 | 31 (2%) | é tipo de retorno: 1.370 são JSON que converte (sustenta o §2) |
| As três do RespostaBacen (364 + 168 com duas delas na linha) | 532 | 518 (97%) | a ferramenta falhou |
| Outras ferramentas | 270 | 100 (37%) | é tipo de retorno, perto do limite |
| Sem origem única | 482 | 343 (71%) | a ferramenta falhou |
| Valor que parece lista | 339 | 0 | não é frase de erro; 242 são a letra `[`: o agente percorreu o texto |
| Outro valor sem o atributo | 181 | 40 (22%) | sem resposta: 73 incertos |

**São 1.032 frases de erro**, 864 no RespostaBacen. Os motivos: fora da cobertura 491, argumento recusado na validação 346, sem
resultado 85, outro argumento do agente 45, não reconhecido 39, plataforma 18, JSON inválido 8.

**De quem é o erro** (`investigar_falha_da_ferramenta.py`, 30/12):

- **"Assunto não previsto": 427 dos 491, só no RespostaBacen. É código trocado:** 377 (88%) passaram um código quase igual a um
  aceito (209) ou aceito por outra ferramenta (168). **Trocar resolve:** 400 usam um código da lista no passo seguinte e a recusa
  some em todos; 117 deles têm algum outro erro. Por mês: janeiro 116, março 167, julho 1, agosto 0; sem o total de chamadas, não
  se sabe se foi consertado. As listas somam a base inteira: não provam que as ferramentas divergiam no mesmo momento.
- **Plataforma (18):** `calculo_correcoes_monetarias` 9, falha ao buscar documento 6, `get_oficio_by_protocol` 3.
- **O agente não viu a falha antes de usar:** em 684 de 686, a chamada e o uso estão no mesmo passo; 665 não conferem o retorno.
- **Os `json.loads` do §3 (583 nesta contagem):** a frase de erro aparece em 290, 278 no passo seguinte e 12 no próprio. É um
  piso: nos outros 293 não se viu o que a ferramenta devolveu. No passo seguinte, a frase pode ser de uma chamada nova.

**Não é uma lição só.** O gesto do agente é o mesmo, mas a causa muda com o motivo da recusa. Por isso os 1.032 se dividem em
três destinos (§7): código de assunto, argumento errado e ferramenta que não entregou. O embrulho que devolve a falha como texto
fica como sugestão de harness.

**O que contradiz bases anteriores:** nas bases 1 e 2, no máximo 9% da unidade vinha depois de uma falha escondida. Aqui, o valor
aberto era a própria frase de erro em 1.032 de 5.356 (19%).

## 7 · Os destinos (decisões do Rafael, 31/12)

**O critério (Rafael, 30/12):** sinal de harness quando o prompt induz o erro, e os trechos têm de ser mostrados; memória quando o
erro é mais do agente; harness (`H_`) quando o contrato da ferramenta está errado ou não é cumprido.

| Grupo | Erros | Destino |
|---|---:|---|
| 1. JSON sem converter (§2) | 1.370 | **candidata a memória, com sinal de harness junto** |
| 2. Texto colado no código (§4) | 156 | `U_repr_colado` |
| 3. Código de assunto (§6) | 427 | sinal de harness |
| 4. Argumento errado (§6) | 399 | **candidata a memória**; texto no §8 |
| 5. A ferramenta não entregou (§6) | 206 | `H_contrato_ferramenta` |
| 6. JSON que não abre (§3) | 583 | `H_contrato_ferramenta` |
| Não investigados | 2.215 | sem destino: 451 texto em conta, 339 parecem lista, 1.425 outros |

O grupo 4 soma 346 recusas na validação, 45 outros argumentos do agente e 8 JSON inválidos. O grupo 5 soma 85 sem resultado, 64
fora da cobertura que não são código de assunto, 18 de plataforma e 39 de motivo não reconhecido. **Com esses destinos, a unidade
fica com 3.984 erros** (1.370 + 399 + 2.215); os 427 só saem da conta se ganharem unidade própria no pipeline.

**A leitura de casos (30/12), por agentes e sem a resposta esperada** (`separar_casos_para_leitura.py`; limites 80% e 50%, fixados
antes). Na base 3 a pergunta foi o que houve; na base 2, que tem o prompt, quem levou ao erro. Um leitor:

| Grupo | Base 3: é o que a regra diz | Base 2: quem levou ao erro |
|---|---:|---|
| 1 | 32 de 34 | instrução 8, agente 5 → desempate |
| 2 | 32 de 34 | agente 3 de 3 (poucos casos) |
| 3 | 0 de 33: duas categorias se sobrepunham, defeito da pergunta | instrução 7, ferramenta 5, agente 10, sem ver 1 → desempate |
| 4 | 32 de 33 | agente 100 de 112 |
| 5 | 28 de 33 | ferramenta 28 de 37 (76%), agente 7: **abaixo do limite de 80%, "rever"** |
| 6 | 25 de 33, sem ver 4 | ferramenta 9 de 12, sem ver 3: **sem resposta**, poucos casos |

**O desempate dos grupos 1 e 3** (`desempatar_leitura.py`; mais dois leitores nos mesmos 36 casos; maioria de três; limite 60%):
grupo 1, harness 13 de 13; grupo 3, harness 18 de 23, agente 5. Os dois leitores novos concordam em 36 de 36, mas são
o mesmo modelo (GPT Sol 6.1) em duas conversas: a concordância mostra que a leitura se repete, não que dois modelos diferentes
chegam ao mesmo lado. O primeiro leitor foi o Codex 5.4.

**Por que o grupo 1 tem os dois destinos, se o desempate deu harness.**

- **A favor do harness:** o contrato se contradiz. A assinatura diz `-> object` e a descrição diz "JSON string"; a regra geral 5
  fala em acessar o campo direto (`result['field_name']`).
- **A favor da memória:** a descrição diz que é texto; na base 2, 211 de 223 execuções não tiveram o erro; na base 3, em 820 de
  1.401 o agente já converte no passo seguinte.
- **O limite do desempate:** a instrução aos leitores mandava responder "instrução" quando o prompt tem os dois lados (o critério
  de 16/11 para contrato ambíguo), e eles só leram casos que deram errado.
- **O que não serve de prova:** a regra geral 9 não traz `json` entre os imports permitidos, mas isso não mostrou diferença na
  base 2 (§2), e as 223 execuções usam `json.loads`.

A parte de cada causa não foi medida. O degrau 4 decide se a memória reduz o erro; se o contrato mudar para `-> str`, ela pode
deixar de ser necessária. Precedente dos dois destinos: o `json_invalido` do `busca_obf`.

**Por que o grupo 3 é só harness:** na base 2, 20 dos 23 códigos recusados vieram do usuário, e nenhuma das 8 versões do prompt lista
os códigos aceitos.

**Limites:** a base 3 não tem o prompt, então a causa lá é inferida das bases 1 e 2. Os grupos 5 e 6 foram decididos com a leitura
abaixo do limite ou sem resposta, e isso fica registrado.

## 8 · O texto da candidata do argumento errado (aprovado pelo Rafael em 31/12)

"Antes de chamar uma ferramenta, confira na descrição dela o tipo de cada argumento e passe exatamente esse tipo. Só passe `None` se
a descrição daquele argumento permitir. Não passe um texto onde ela pede um objeto. Se o valor veio de outra ferramenta, confira se
não está vazio e passe só o campo pedido, não o retorno inteiro."

**De onde vem:** das 13 recusas da base 1 em que o erro foi do agente: `None` onde se pedia texto, lista ou objeto (5), texto no lugar
de objeto (5), o retorno inteiro de outra ferramenta (2) e lista no lugar de texto (1).

**Por que não diz "não passe `None`":** no RespostaBacen, a descrição de `get_reclamacao_text` manda passar `None` nos argumentos que
não forem usados. Nos 5 casos, a descrição do argumento não mandava; em pelo menos um, o `None` veio do retorno de outra ferramenta.

**Limite:** é o texto do degrau 1. Falta contar na base 3 se as mesmas trocas dominam os 399 (#70).

## 9 · Os 2.215 sem destino: o que se vai medir (ainda não rodou na base 3)

`investigar_resto_tipo_retorno.py` pergunta, erro a erro, se a ferramenta entregou o que o contrato promete. O contrato é lido nos
prompts das bases 1 e 2. Limite, fixado antes: 70% por grupo; os casos sem como saber não podem mudar a resposta.

**O ensaio na base 1 (37 erros sem destino; descrição, não teste):** ferramenta 20, agente 7, sem como saber 10.

- `calculo_correcoes_monetarias` e `calculo_correcoes_moratorias` prometem dicionário e entregam JSON em texto: 11 erros.
- `get_available_documents` promete lista e entrega texto: o agente o percorre letra por letra em 5; em outros 3, percorre o
  primeiro item do retorno, cujo tipo o contrato não diz.
- O gerente abre como dicionário a resposta de outro agente, declarada como texto: 7 erros, do agente.

**Limite:** o script não diz se o prompt induziu o erro. Isso pede ler os trechos do prompt depois.
