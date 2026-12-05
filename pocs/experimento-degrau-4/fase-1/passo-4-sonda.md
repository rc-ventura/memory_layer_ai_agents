# Fase 1 — passo 4: sonda

[Checklist](checklist.md) · [Visão geral](visao-geral.md) · [Metodologia](metodologia.md) · [Roadmap](roadmap.md)

## 8. Estágio 0 — a sonda (triagem de viabilidade)

**Por quê:** o erro pode não existir mais — o agente de hoje não é o do histórico (P1: modelo e prompt mudam sob nossos pés; *exemplo, unidade sandbox:* num agente, o erro "usar o `pandas` sem importar" caiu de 49% para 13% de um mês para o outro — [relatório da volumetria](../04-relatorio-volumetria.md)). A sonda é a checagem barata dessa suspeita: descobrir "não há o que testar" aqui custa poucas execuções — da ordem de dez, pela conta logo abaixo; descobrir depois custaria o orçamento inteiro, porque ela roda **antes** de a infraestrutura ser construída e de tudo ser congelado no **pré-registro** (o documento que trava amostra, réguas e textos *antes* de qualquer dado existir, para que a régua não possa ser ajustada depois de ver o resultado — §9).

**Como:** a sonda roda **só no gatilho** — o conjunto de inputs que já fizeram o agente errar em produção (input = a tarefa que o usuário dá ao agente; se o erro tem mecanismo — P3 —, quem disparou uma vez tem a maior chance de disparar de novo). A pergunta é simples: *rodando esses inputs no agente de hoje, sem memória, o erro volta?*

Quantas execuções bastam para responder? Depende da **taxa de reprodução `p`** — a chance de um input que já errou errar de novo. O que a volumetria mediu foi o `π` (a taxa na população inteira); o `p` ainda não temos — é o que a sonda estima.

A conta é a do dado: se cada execução tem chance `p` de mostrar o erro, a chance de `n` execuções seguidas virem **sem o erro** é `(1−p)ⁿ`. Para que "não ver o erro nenhuma vez" seja evidência forte de que ele sumiu, essa chance tem que ser pequena — fixamos 5% (ou seja, 95% de certeza de ver o erro ao menos uma vez, se ele ainda existe): é a convenção de confiança do desenho inteiro, a mesma dos intervalos de Wilson que aparecem adiante. Resolvendo `1−(1−p)ⁿ ≥ 95%`, sai **`n ≈ 3÷p`**: `p` de 50% → ~5 execuções; de 30% → ~9; de 10% → ~30. É daí que vem o "da ordem de dez" do parágrafo acima — uma ordem de grandeza esperada, não um número fechado. (A álgebra — binomial elementar, a "regra do 3" — e a ligação com a saída do `volumetria_memorias.py` ficam na [metodologia](metodologia.md#L47).)

Tem um círculo aparente aí: o `n` depende do `p`, que é exatamente o que não temos. A saída é **rodar em lotes**.

O primeiro lote sai com um palpite conservador: o `π` histórico no lugar do `p`. Por que conservador? No gatilho, a chance de errar de novo tende a ser **maior** que a taxa da população (esses inputs foram escolhidos justamente por já terem errado) — então o `n` calculado com `π` sai **grande demais**: gasta um pouco mais, mas nunca peca por rodar de menos.

Daí em diante, cada lote tem só dois resultados possíveis:

- **apareceu o erro** → pronto: a contagem já é a primeira estimativa de `p`, e a sonda cumpriu o papel;
- **não apareceu nada** → o lote não foi perdido: zero erros em `n` tentativas prova, com 95% de confiança, que `p` é **menor que `3/n`**. Não é uma medida de `p` — é um teto, que aperta a cada lote limpo (rodou 10 → `p` < 30%; rodou mais 20 → `p` < 10%).

E é esse teto que decide o que vem depois:

- **o teto já é baixo demais** — nem no melhor caso `p` chega ao que o experimento precisa para medir → o par fecha com **"não testável hoje"**;
- **o teto ainda deixa dúvida** — `p` ainda pode ser viável ou não → roda-se mais um lote; se continuar limpo, o teto desce mais, até fechar a questão.

**Exemplo, só para ilustrar (unidade sandbox, um agente e a memória do `pandas`).** O `π` histórico do par é 35%, então o primeiro lote sai com `n ≈ 3÷0,35 ≈ 9` execuções sobre inputs do gatilho. Duas histórias possíveis:

- **apareceu um erro nas 9** → o erro voltou rápido demais para `p` ser pequeno: aparecer já nas primeiras tentativas diz que `p` está na casa das dezenas por cento (um `p` de 5% quase nunca se mostraria tão cedo) — o par segue vivo, e o piloto afina o `p` depois;
- **as 9 vieram limpas** → o lote entrega o teto: `p` < 3/9 = **33%**. Ainda dúvida — `p` pode ser 30% (viável) ou 3% (inviável) → roda-se mais. Se as 21 seguintes também vierem limpas (30 no total), o teto cai para `p` < **10%** — reprodução rara demais para o confirmatório medir → o par fecha com **"não testável hoje"**, e a resposta inteira custou 30 execuções.

(Como os lotes se encadeiam na prática e a justificativa formal de `p > π`: [metodologia](metodologia.md#L47).)

Dois cuidados com essa conta:

- **é `p`, não `π`:** o `π` é a taxa na população **inteira** (conta todos os inputs, inclusive os que nunca erram); no gatilho a chance é muito maior, justamente porque os inputs foram escolhidos por já terem errado. Os números 7/12/159 do documento base usavam o `π` histórico porque assumiam sorteio da população — não servem para este desenho;
- **por que 95%, e por que isso não é um intervalo de confiança:** o 95% é a convenção do desenho inteiro (a mesma dos intervalos de Wilson que vêm depois) — alto o bastante para "não apareceu nenhuma vez" ser evidência forte de que o erro sumiu ou ficou raro, baixo o bastante para a sonda continuar barata. E ele não é a margem de incerteza de uma medida: é uma **meta de planejamento**, calculada antes de rodar — depois que a sonda roda, ou o erro apareceu ou não apareceu, e não há número estimado para ter intervalo. Os dois conceitos ficam separados na [metodologia](metodologia.md#L12), a escrever.

*Sai (o que a sonda entrega ao desenho):*
- **a resposta binária** — o erro existe no agente de hoje, sim ou não (e, se não, o par fecha aqui com "não testável hoje");
- **o `p` medido em ordem de grandeza** — a primeira medida da taxa de reprodução, que o piloto refina e que dimensiona o resto do desenho (§9);
- **três checagens de graça** — as mesmas execuções já mostram se o classificador reconhece o erro no trace novo, se o invólucro da memória entra sem quebrar e se replay × execução contam a mesma história (os desfechos abaixo).

**Desfechos:**
- **não apareceu erro** → a sonda falhou ou o agente não erra mais? Checar: execuções completaram? chegaram ao ponto do erro? → "refazer a sonda" ou **"não testável hoje"** (memória monitorada, não julgada);
- **apareceu** → 3 checks de graça: (1) **classificador** detecta o erro no trace novo; (2) **injetor** — o invólucro da memória entra sem quebrar; (3) **convergência replay × execução** — contam a mesma história.

**O replay de passo:** o trace grava o pacote de mensagens exato que o modelo recebeu em cada passo. Replay = tirar o pacote do passo `t` que errou e reenviá-lo ao modelo — **uma chamada de LLM por repetição, sem ferramentas e sem continuação**: o modelo não executa ferramenta nenhuma nem segue para os passos seguintes, só responde aquele mesmo contexto outra vez. Detecção = leitura estática do código gerado quando o erro se vê no código (*exemplo:* na unidade sandbox, o import que falta aparece sem rodar ferramenta).

**Onde o replay entra na sequência:** não roda em paralelo nem substitui a execução — ele vem *depois* da execução inteira que a própria sonda já fez, em cima do trace que ela produziu. São duas levas sobre o mesmo passo `t`:

- **~10 reenvios sem memória** → o erro volta no contexto congelado? É a checagem de **convergência** com a execução real: se nem no replay o erro volta, ou o pacote congelado perdeu algo essencial, ou o erro não é reproduzível — e aí o instrumento inteiro está em dúvida;
- **~10 reenvios com memória** → a memória muda a resposta naquele passo? Se o erro volta em 8 de 10 sem e em 2 de 10 com, a memória faz diferença onde deveria; se volta na mesma proporção nas duas levas, ela não mudou nada ali.

E por que ~10? **Escolha de ordem de grandeza, não número calculado**: uma repetição só não prova nada (o modelo é estocástico — P2); dez já separam "o erro volta quase sempre" de "quase nunca volta", que é tudo o que a triagem precisa responder — e custam apenas dez chamadas de LLM cada. Contagem fina de taxa é trabalho do piloto e do confirmatório, não da triagem.

**O que essa comparação entrega — o "sinal direcional":** a diferença entre as duas levas é o que o desenho chama de *sinal direcional*: aponta a direção — "vale gastar na medida real" — sem ser veredito, porque o replay só mede aquele passo, naquele contexto congelado. Ficam de fora tudo o que só a execução inteira mede: as ferramentas respondendo de verdade, a cascata de passos depois do erro, os tokens e o tempo. A regra do desenho: **sem sinal no replay → o par é adiado antes de gastar o confirmatório; com sinal → segue para a execução inteira com memória** — nunca "mitiga" pelo replay.

**Se replay e execução discordarem** — um diz que o erro volta e o outro diz que não: investigar antes de gastar. Os suspeitos usuais: o erro depende de algo que o pacote congelado não tem (estado de ferramenta, contexto dos passos anteriores, que na execução nova muda); o erro acontece em outro passo na execução real, não no `t` replayado; ou o agente erra o passo mas se recupera na cascata — erro no passo, acerto na execução. (A mecânica completa e o catálogo de discordâncias: [metodologia](metodologia.md#L18), a escrever.)
