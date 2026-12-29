# Fase 1 — passo 6: congelar o tamanho (o pré-registro de depois do piloto)

[Checklist](checklist.md) · [Visão geral](visao-geral.md) · [Metodologia](metodologia.md) · [Roadmap](roadmap.md)

> **Desde 21/12/2026.** A segunda parte do pré-registro. As regras já congelaram antes do piloto ([passo 4](passo-4-pre-registro.md)); aqui se aplica a regra escrita lá, com os números medidos no piloto, e o resultado congela **antes** de rodar o resto.

**Pronto quando:** o total de entradas, o `e_min` e o classificador estão congelados por hash, antes da primeira execução do [passo 7](passo-7-rodar.md).

## O que congela aqui (por hash)

```
π de hoje + s de hoje + c (tamanho da memória)            → e_min recalculado
ruído medido (Var das diferenças por entrada) + δ + K = 5  → total de entradas (Eq. 9; nunca menos que 20)
                                                            δ = π/4; se não couber no orçamento, δ = π/3 (a reserva)
braços × total × K × custo por execução (média)           → orçamento final
+ classificador congelado (as execuções do piloto são rotuladas de novo com ele)
+ hash do arquivo fechado com os resultados por braço do piloto (só se abre no passo 8)
```

A conta está na [metodologia](metodologia.md#o-tamanho-do-experimento-pela-eq-9): `total = (z_{α/2} + z_β)² · Var(d̂) / δ²`, para as duas comparações (memória × sem memória, memória × placebo), e vale a maior.

**As saídas possíveis:**

| A conta dá | O que acontece |
|---|---|
| até 20 entradas | o piloto já basta: não há passo 7, vai-se direto ao [passo 8](passo-8-medir.md) |
| mais que 20, dentro do orçamento | o [passo 7](passo-7-rodar.md) roda as entradas que faltam |
| para 1/4, mais do que o orçamento aceita (1.000 execuções, piloto incluído) | refaz-se a conta com a **reserva de 1/3** (decidida antes do piloto, no [passo 4](passo-4-pre-registro.md)) |
| nem a reserva cabe | roda-se o teto de 1.000 execuções mesmo assim: antes de rodar o resto, declara-se a **menor queda visível** com 1.000, calculada só pela taxa sem memória e pelo ruído do piloto (`δ_min = (z_{α/2} + z_β)·√(Var(d̂)/n)`, com `n` ≈ 66 entradas; a Eq. 10 do Miller), nunca pelo efeito visto; um resultado negativo vira "inconclusivo para quedas menores que essa" (decidido em 22/12/2026) |
