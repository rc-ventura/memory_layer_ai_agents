# Dossiê — "retorno pode chegar como string" (`U_tipo_retorno`) na base 3

> Códigos e siglas: [glossário](../../../glossario.md). Decisões: [`decisoes.md`](../../../decisoes.md) (09/12 e 29/12).
> O que falta: [roadmap da base 3](../../docs/04-roadmap.md), #65 a #68.

**Rodada:** `observada_dbd40c0f4d3604b1` · **População:** 5.356 erros, 3.496 execuções · **Contagens:** 08 a 29/12/2026, no
ambiente da base, pelos scripts de [`pipeline/validacao/`](../../pipeline/validacao/) (nenhum muda a rodada nem grava caso).

**Estado:** investigação. A unidade não é uma lição só. Um grupo virou candidata a memória, outro é da ferramenta e um
terceiro é cópia de retorno impresso. O resto ainda não foi investigado. Nada entrou no catálogo.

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

**Memória ou harness?** Decidido como **candidata a memória** (09/12), com a dúvida registrada. A favor da memória: o contrato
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
**Destino decidido (09/12): quarta causa da `H_contrato_ferramenta`.**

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

## 5 · O que ficou de fora

| Fatia | Erros | O que se sabe |
|---|---:|---|
| Ferramentas sem retorno declarado (RespostaBacen) | 364 | pelo critério de 16/11, memória |
| Ferramentas que prometem dicionário e entregam texto | 200 | irmãs do problema 2 |
| Texto como dicionário, sem origem única | 649 | 521 têm duas origens na linha |
| Texto numa conta | 451 | 1 papel |
| Método em algo que parece lista | 338 | tipo não determinado |
| Outras falhas de `json.loads` | não recontadas | a contagem de 08/12 dava 807 fora do grupo e 219 sem origem, e incluía os 156 do §4 |
