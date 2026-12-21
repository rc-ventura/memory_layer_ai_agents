# Fase 1 — literatura

[Checklist](checklist.md) · [Visão geral](visao-geral.md) · [Metodologia](metodologia.md) · [Roadmap](roadmap.md)

## 13. A literatura, por categoria (o que sustenta o quê)

*Marcas de leitura (escala da `papers/reading-queue.md`): 📝 verificação bibliográfica · 🔎 texto completo lido por agente · ✅ lido pelo Rafael.*

**Fundamentação do desenho (top 5 — ler antes do pré-registro):**

| Paper | O que fundamenta | Nível |
|---|---|---|
| **Miller (2024)** — arXiv:2411.00640 | **o critério estatístico** (decidido em 21/12/2026): erro-padrão sobre as entradas, score fracionário, pareamento, erro agrupado, tamanho pela Eq. 9, reporte | 🔎✅ fichamento feito, lido pelo Rafael em 21/12/2026 |
| **Wittes & Brittain (1990)**, *Statistics in Medicine* 9 · **Kieser & Friede (2003)**, *Statistics in Medicine* 22 | o **piloto interno** (21/12/2026): o piloto conta no final e o tamanho se recalcula pela variância; sem separar os braços, o recálculo não infla o sinal à toa | 📝 só referência e resumo conferidos (21/12/2026) |
| **Mishra & Mishra, "When Does Memory Help?" (MERIT)** — arXiv:2609.05441 | o antecedente mais próximo do desenho inteiro: memória em agente com ferramenta, utilidade marginal por dólar, taxa de uso da memória recuperada, dano por memória errada, pareado + bootstrap + Holm | 📝 só página do arXiv |
| **Holm (1979) + Berger & Hsu (1996)** | a máquina do veredito: correção entre pares + interseção-união dentro do par | 📝 Holm; Berger & Hsu **pendente obrigatório** |
| **Gloaguen et al., "Evaluating AGENTS.md"** — arXiv:2602.11988 | o RCT mais próximo de "injetar texto de contexto ajuda?": sem × gerado por LLM × humano — ecoa o placebo (o braço gerado por LLM corresponde à autogerada, em espera desde 21/12/2026) | 📝🔎 |
| **Shi et al., "Easily Distracted by Irrelevant Context"** — arXiv:2302.00093 | a justificativa empírica do placebo: contexto irrelevante já muda o comportamento — "prompt inchado" é efeito real a controlar | 📝 |

**Custo (a medida da pergunta 2):**

| Paper | O que fundamenta | Nível |
|---|---|---|
| **Erol et al., Cost-of-Pass** — arXiv:2504.13359 | o framework econômico accuracy × custo — a família do `e_min` | 📝 |
| **Token Reduction Is Not Cost Reduction** — arXiv:2607.12161 | redução local de token pode *aumentar* a fatura → medir custo **total** da execução | novo (14/11) |
| **TCA — Total Cost of Agency** — arXiv:2609.23790 | decompõe o custo de injeção de memória nó a nó — fundamenta o `c` | novo (14/11) |
| **Kapoor et al., "AI Agents That Matter"** — arXiv:2407.01502 | a disciplina de reportar custo junto com acerto, sem esconder | 📝 |
| **Measuring the Wrong Number** — ACM, DOI 10.1145/3843282.3844423 | harness A/B cost-aware com portão de correção — o irmão metodológico do desenho | novo (14/11) |

**Por braço e por guarda:**

| Paper | O que fundamenta | Nível |
|---|---|---|
| **SkillsBench** — arXiv:2602.12670 | skills autogeradas não ajudam; curadas, sim (sustenta o braço autogerado, em espera desde 21/12/2026: experimento alternativo, fora do principal) | 📝 |
| **Instruction (In)Stability** — arXiv:2402.10962 | placebo: até instruções válidas têm efeito instável → texto extra não é neutro | 🔎 |
| **Xiong et al., memory management** — arXiv:2505.16067 | guarda de dano: erro guardado na memória se propaga | 📝 |
| **Yuan et al., retrieval × utilization** — arXiv:2603.02473 | separa "a memória não chegou" de "chegou e o agente ignorou" — guarda de uso | 📝 |
| **Evo-Memory** — arXiv:2511.20857 | memória ajuda mas é frágil em estabilidade → a robustez por metades dos inputs | 📝 |
