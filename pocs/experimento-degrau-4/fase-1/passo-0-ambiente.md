# Fase 1 — passo 0: ambiente

[Checklist](checklist.md) · [Visão geral](visao-geral.md) · [Metodologia](metodologia.md) · [Roadmap](roadmap.md)

## 6. Preparação — o que precisa estar fechado antes do piloto

**Por quê:** o agente real não é o agente-espelho do plano geral — tem ferramentas de verdade, dados de verdade e pode lembrar de execuções anteriores. Cinco coisas precisam estar decididas antes do primeiro disparo, e quem as fecha é a leitura do código e da infra do agente (roteiro do §3.1 do doc):

| O que fechar | Por que importa |
|---|---|
| **como a memória entra** | **pergunta aberta** — fechar estudando o framework: como a plataforma sugere injetar contexto/memória no agente (região nativa? parâmetro de instruções extras? `<memory>` é hipótese nossa, não confirmada). A regra do desenho: usar o que a plataforma sugerir — mesmo invólucro, sem marcador extra — porque o tratamento tem que ser igual ao que a injeção de produção seria; inventar formato/posição testaria outra intervenção (posição no contexto muda comportamento — literatura). Se não houver convenção nativa, formato e posição viram decisão de pré-registro. O placebo usa o **mesmo invólucro** — só o conteúdo difere |
| **o trace: captura local × banco de dev** | dois caminhos possíveis — o harness captura o trace, ou lê-se do banco da empresa em dev; depende da infra. O desenho fixa o **requisito**, não o caminho: execução recuperável por ID, ligada a (braço, input, repetição), inputs extraíveis. A escolha sai da análise da infra |
| **ferramentas: lê ou escreve?** | decide se repetir execução tem efeito colateral (expedir ofício, gravar no banco) → homologação, mocks ou só-leitura |
| **modelo e parâmetros fixados** | o modelo é um fator — o erro já mudou com troca de modelo; a versão de hoje precisa estar travada |
| **memória da plataforma** | a esteira **não tem memória de longo prazo** — o que existe são as memórias nativas de looping do próprio agente (o scratchpad da conversa), que morrem com a execução e não interferem. A única exigência: cada repetição roda em sessão/conversa nova |

**Desde 21/12/2026 o piloto roda os três braços** ([passo 5](passo-5-piloto.md)): o formato da injeção tem de estar fechado **antes do piloto**, e não só antes do experimento final.

E a regra de contenção, inegociável: **tudo roda dentro do ambiente da empresa, no gateway da própria plataforma** — de lá só saem contagens, hashes e nomes (inputs reais são conteúdo jurídico real). É aprovação a pedir (compliance + tutor), não decisão do desenho.
