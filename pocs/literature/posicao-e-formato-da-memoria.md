# Onde a memória fica no prompt e como é apresentada — triagem de literatura

**Pergunta:** quando uma memória (lição) é injetada no contexto do agente, **onde** ela deve ficar (prompt de sistema, mensagem do usuário, mensagem no fim) e **em que forma** (rótulo, tags, lista, texto corrido)? Isso decide o "formato da injeção" do [passo 0 do experimento do degrau 4](../experimento-degrau-4/fase-1/passo-0-ambiente.md).

**Data da busca:** 16/12/2026. **Método:** `WebSearch` (`WebFetch` em `arxiv.org` é bloqueado neste ambiente).

## Nível de leitura — importante

Tudo abaixo é **🔍 achado por busca**: título, autores e achado vêm do **resultado da busca** (resumo, trecho ou página), e **nenhum PDF foi aberto**. É mais fraco que 📝 (verificação bibliográfica contra a fonte primária), que 🔎 (texto completo lido por agente) e que ✅ (Rafael leu) — escala em [`papers/reading-queue.md`](../../papers/reading-queue.md). **Não citar em entregável antes de conferir cada item contra o PDF.** Onde a busca não trouxe o dado (título, autores, venue), está escrito "a confirmar".

## Resultado principal: não há estudo direto

**Nenhum resultado compara, com recuperação fixa, a mesma memória em lugares diferentes do prompt** (sistema × usuário × mensagem no fim) medindo acerto da tarefa. O que existe é **indireto**, em quatro eixos. Para a pergunta do experimento, a resposta honesta é que a literatura achada **não decide** o formato: ela mostra que o formato **pode** mudar o resultado, e que é preciso **fixá-lo e relatá-lo**.

## Por eixo

### 1. Posição da informação relevante no contexto

| Fonte | O que a busca mostrou |
|---|---|
| **Lost in the Middle** — Liu et al., arXiv:2307.03172 (TACL 2024, venue a confirmar) | acerto máximo quando a informação relevante está no **começo ou no fim** da entrada, e cai mais de 30% quando está no **meio** (curva em U) |
| **Positional Biases Shift as Inputs Approach Context Window Limits** — Veseli et al., arXiv:2508.07479 | medindo a posição **relativa à janela do modelo**, o viés do começo cai e o efeito do meio some perto do limite da janela; fica um viés de **distância**: melhor quanto mais perto do fim |
| **What Works for 'Lost-in-the-Middle' in LLMs? A Study on GM-Extract and Mitigations** — arXiv:2511.13900 (autores a confirmar) | a curva em U **não aparece de forma consistente**; o padrão se correlaciona com a perplexidade dos modelos |

Leitura para nós: o efeito é real, mas **não universal**; depende de quão cheio está o contexto. Uma memória curta num prompt curto está longe do regime onde o efeito é forte (hipótese nossa, não testada).

### 2. Papel da mensagem (sistema × usuário × histórico × ferramenta)

| Fonte | O que a busca mostrou |
|---|---|
| **Control Illusion: The Failure of Instruction Hierarchies in LLMs** — arXiv:2502.15851 (autores a confirmar; revisão v4) | a **separação sistema/usuário não produz uma hierarquia confiável**; os modelos seguem mais restrições apresentadas como autoridade, perícia ou consenso do que as postas no papel "sistema" |
| **IHEval: Evaluating Language Models on Following the Instruction Hierarchy** — arXiv:2502.08745 (autores a confirmar) | benchmark com quatro tipos de entrada (sistema, usuário, histórico, saída de ferramenta); os modelos **não seguem bem a hierarquia** |

Leitura para nós: **colocar a memória no prompt de sistema não garante que ela pese mais** que no usuário. Nenhum dos dois compara a mesma instrução nos dois lugares, medindo acerto.

### 3. Forma: formato, rótulo e tags

| Fonte | O que a busca mostrou |
|---|---|
| **Quantifying Language Models' Sensitivity to Spurious Features in Prompt Design** — Sclar, Choi, Tsvetkov, Suhr, arXiv:2310.11324 (ICLR 2024) | mudanças de formatação **sem mudar o sentido** deslocam o acerto em até 76 pontos (LLaMA-2-13B); a correlação do desempenho de um formato entre modelos é fraca |
| **Does Prompt Formatting Have Any Impact on LLM Performance?** — He et al., arXiv:2411.10541 | texto, Markdown, JSON e YAML dão desempenhos **significativamente diferentes**; nenhum formato vence em tudo |
| **Discourse-Role Labels as Presentation-Time Variables for Context Use in Language Models** — Jianguo Zhu, arXiv:2606.04109 | rótulos como "Instruction:" e "Reference:" em volta de conteúdo recuperado **aumentam muito a adoção** do conteúdo (inclusive errado); "Example:" suprime. Recomenda **relatar e controlar os rótulos** |
| **Prompt Design at Scale: How Format, Instruction Count, and Context Length Shape Instruction Adherence and Hallucination in LLMs** — arXiv:2607.19257 (autores a confirmar) | formato interage com número de instruções e tamanho do contexto |
| arXiv:2603.23530 — Mittal (título a confirmar) | trata violações de formato como falha de "memória prospectiva"; um prompt com **saliência reforçada** recupera boa parte da conformidade |

Leitura para nós: o **rótulo** que envolve a memória é uma variável de apresentação que **muda o quanto o modelo a obedece**. O `<memory>` do plano é uma escolha que precisa ser **declarada como parte do tratamento**.

### 4. Memória de agente e prática de provedores

| Fonte | O que a busca mostrou |
|---|---|
| **ExpeL: LLM Agents Are Experiential Learners** — arXiv:2308.10144 (AAAI 2024) | as ablações variam a **qualidade e a origem** das lições, e não o lugar; segundo uma resenha de terceiros, o código põe as regras como lista numerada **antes da tarefa** (detalhe de implementação, não ablação) |
| **Experiential Reflective Learning for Self-Improving LLM Agents** — arXiv:2603.24639 (ICLR 2026 MemAgents Workshop) | injeta as heurísticas recuperadas (top-k) no **prompt de sistema**; as ablações mostram que a **seleção** importa, e não ablam o lugar |
| **Long context prompting tips** — documentação da Anthropic ([link](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/long-context-tips)) | orienta pôr documentos longos **no topo** e a pergunta **no fim**, e envolver documentos em tags XML; o ganho de "até 30%" é de versão antiga da página e pode não valer para modelos novos |
| **Where you put memory in the prompt can cut your token bill up to 2x** — blog da Zep ([link](https://blog.getzep.com/where-you-put-memory-in-the-prompt-can-cut-your-token-bill-up-to-2x/)) | **fonte de fornecedor, sobre custo e não sobre acerto:** memória que muda a cada turno no prompt de sistema invalida o cache; propõe anexá-la como mensagem final |

## O que isso significa para o experimento

1. **Não há resposta pronta** para "onde a memória deve ficar". A busca não achou estudo que isole o lugar.
2. **O formato é parte do tratamento.** Como o rótulo e o lugar podem mudar a adoção, o formato escolhido no passo 0 deve ser **congelado, descrito e relatado**, e a conclusão vale **só para ele**.
3. **O replay de passo é uma ferramenta barata para testar o lugar** (inferência nossa, não está nas fontes): reenviar o mesmo passo com a memória em dois ou três lugares diferentes custa poucas chamadas e isola o efeito do lugar. Fica como ideia para o passo 0, não como decisão.
4. **O custo muda com o lugar:** memória no prompt de sistema pode quebrar o cache de prompt do provedor (fonte de fornecedor). Isso afeta o `c` do `e_min`, e vale conferir na plataforma.

## ⚠️ Item da fila de leitura a conferir

A [fila de leitura](../../papers/reading-queue.md) (item 18) cita "**Self-Correction Illusion**, arXiv:2606.05976", com o achado de que os modelos corrigem mais quando a afirmação aparece como `<user>` ou `<memory>` do que como `<thought>`. A busca por esse identificador e por esse título **não achou o artigo**: só trouxe o *Self-Correction Bench* (Tsui, arXiv:2507.02778), que descreve um fenômeno parecido (os modelos corrigem erros de fonte externa e não os próprios). **Conferir o identificador e o título antes de citar o item 18**; se o artigo existir, é o mais diretamente ligado a esta pergunta.

## Links para ler na íntegra

**Posição**
- Liu et al., *Lost in the Middle*: <https://arxiv.org/abs/2307.03172>
- Veseli et al., *Positional Biases Shift as Inputs Approach Context Window Limits*: <https://arxiv.org/abs/2508.07479>
- *What Works for 'Lost-in-the-Middle' in LLMs?*: <https://arxiv.org/abs/2511.13900>

**Papel da mensagem**
- *Control Illusion: The Failure of Instruction Hierarchies in LLMs*: <https://arxiv.org/abs/2502.15851>
- *IHEval*: <https://arxiv.org/abs/2502.08745>

**Forma e rótulo**
- Sclar et al., *Quantifying Language Models' Sensitivity to Spurious Features in Prompt Design*: <https://arxiv.org/abs/2310.11324>
- He et al., *Does Prompt Formatting Have Any Impact on LLM Performance?*: <https://arxiv.org/abs/2411.10541>
- Zhu, *Discourse-Role Labels as Presentation-Time Variables for Context Use in Language Models*: <https://arxiv.org/abs/2606.04109>
- *Prompt Design at Scale*: <https://arxiv.org/abs/2607.19257>
- Mittal (título a confirmar): <https://arxiv.org/abs/2603.23530>

**Memória de agente e provedores**
- *ExpeL*: <https://arxiv.org/abs/2308.10144>
- *Experiential Reflective Learning for Self-Improving LLM Agents*: <https://arxiv.org/abs/2603.24639>
- Anthropic, *Long context prompting tips*: <https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/long-context-tips>
- Zep, *Where you put memory in the prompt can cut your token bill up to 2x*: <https://blog.getzep.com/where-you-put-memory-in-the-prompt-can-cut-your-token-bill-up-to-2x/>

**A conferir (item 18 da fila de leitura)**
- Tsui, *Self-Correction Bench* (parecido, não é o mesmo): <https://arxiv.org/abs/2507.02778>
