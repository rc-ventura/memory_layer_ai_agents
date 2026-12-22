> **Sub-atividade:** 2.2 / 3.x · **Type:** Design hypothesis, from a conversation about the phase-1 experiment, not decided and not tested · **Logged:** 22/12/2026

# Can memory validation run on its own? A production trigger for the phase-1 calculations

**The question (Rafael, 22/12/2026).** Every calculation the phase-1 experiment makes by hand (rate, cost, `e_min`, efficacy, net token cost) could become a trigger. In production, the classifier keeps classifying and the volumetry keeps running. When the metrics hit the thresholds, the system creates the memory. Could all of it be automatic?

**Short answer.** Almost all of it, but not in that order. The trigger cannot be "efficacy passed, so create the memory". Efficacy does not exist until the memory exists and is compared with its absence. The trigger can only open a test, and the test still needs a concurrent control.

The phase-1 design this note builds on is in [`../../pocs/experimento-degrau-4/fase-1/`](../../pocs/experimento-degrau-4/fase-1/visao-geral.md). The four steps a memory climbs (minerada, conferida, revisada, validada) are in [`17-validacao-memorias.md`](../../analysis/2026-09-trace-law-flow/docs/17-validacao-memorias.md).

## 1. What production alone can measure

Running continuously in production, the classifier and the volumetry give three numbers per agent-and-error pair:

- **π**: the share of executions that make the error today.
- **c**: what the memory costs per execution (the extra tokens).
- **s**: what each error costs.

From them comes **`e_min = c / (π·s)`**, the minimum efficacy the memory would need to pay for itself. This can be an automatic trigger. For example: "π went above 25% and `e_min` fell below 1/3, so a memory for this error is worth testing."

## 2. What production alone cannot measure

**Efficacy needs the memory to exist and to be compared with not having it.** So the trigger cannot fire on efficacy; it fires a test that measures efficacy.

**A before-and-after comparison in production is not enough.** The project's own data shows why. On JoogleAnalytics, the `pandas` error ran at 57% in June, 49% in July and 13% in August ([`04-relatorio-volumetria.md`](../../pocs/experimento-degrau-4/04-relatorio-volumetria.md)). Suppose an automatic trigger had fired at the June peak and the memory went in during July. In August the rate drops to 13%, and the system would conclude that the memory worked, although the rate was falling on its own.

This is **regression to the mean**: a trigger that fires at a peak almost always sees a drop afterwards, with or without the memory. It is why phase 1 draws inputs at random, has a placebo arm, and runs the same inputs in all three arms.

## 3. How the automatic loop would look

1. **Watch.** The classifier and the volumetry run continuously and compute π, c, s and `e_min` per pair.
2. **Fire.** When a pair crosses the threshold, and the test fits the budget (today, 1,000 executions per experiment), a test opens.
3. **Generate the memory.** An agent writes the lesson from the traces. Whether a self-written lesson works as well as one reviewed by the researcher is exactly phase 2's "origin" question (the autogerado arm, which is waiting).
4. **Test.** A randomized experiment. It can run inside production: for a while, half the executions get the memory and half don't, at the same time. Randomizing executions at the same moment is what removes regression to the mean.
5. **Judge.** Apply the same rules as phase-1 step 9 ([`passo-9-julgar.md`](../../pocs/experimento-degrau-4/fase-1/passo-9-julgar.md)): "mitiga e compensa", "mitiga, compensação incerta", "mitiga, mas não compensa", inconclusive, worse. If it is "mitiga e compensa", the memory is promoted.
6. **Keep watching.** When the model or the prompt changes, the agent is a different agent, so the test runs again.

**Our reading, not a decision:** these steps map onto the components of the [architecture hypothesis](knowledge-as-infra-architecture-hypothesis.md). Watching feeds signal capture (B), generating is the update engine (C), promoting after judging is the commit gate (D), and re-testing after a change is close to forgetting and revalidation (E). The new piece is that the gate decides on a measured, randomized efficacy, not only on the quality of the signal.

## 4. Three guards the automatic loop needs

- **Many tests at once.** If the system tests 20 memories, one of them will "work" by luck. The alpha has to be corrected across them (Holm; see [`03-conceitos.md`](../../pocs/experimento-degrau-4/03-conceitos.md#7-o-que-é-holm)).
- **Cost.** Every firing spends an experiment budget, so the trigger itself needs a cap: how many tests per period, and per pair.
- **A human before promotion.** In a legal flow, a person approving the promotion probably makes sense, at least at first. Today the researcher already holds the gate of step 3 (the lesson's text and destination) and the design of step 4 ([`17-validacao-memorias.md`](../../analysis/2026-09-trace-law-flow/docs/17-validacao-memorias.md#o-que-é-humano-e-o-que-não-é)).

## 5. Why phase 1 comes first

This loop is, in essence, the project's vision: the memory-update mechanism running on its own. Phase 1 is the manual proof that each piece works: the checked classifier, the injector, the `e_min` arithmetic and the judging rules. Without it, the automatic loop would automate pieces that nobody checked. Phase 1 also gives the loop its first real numbers (today's rate, ρ, the real cost).

## Open

- **Not decided:** whether the loop runs its test inside production (half and half) or by replay on a mirror agent. This is the same production-or-mirror question still open for phase 1 ([`roadmap.md`](../../pocs/experimento-degrau-4/fase-1/roadmap.md)).
- **Not decided:** what the firing threshold is, and how it relates to the 1,000-execution budget. With that cap, a pair whose rate is too low for the drop to be visible should not fire at all (see the budget paragraph and the minimum visible drop per rate in [`metodologia.md`](../../pocs/experimento-degrau-4/fase-1/metodologia.md)).
- **Not decided:** whether promotion stays human or becomes automatic after some track record.
- **Not tested:** whether a self-generated memory (step 3 of the loop) passes as often as a reviewed one. That answer comes from phase 2.
