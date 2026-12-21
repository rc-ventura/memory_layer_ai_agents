"""Tamanho do experimento pela Eq. 9 de Miller (2024), arXiv:2411.00640, p. 9.

    entradas = (z_{alfa/2} + z_beta)^2 * (omega2 + sigmaA2/K_A + sigmaB2/K_B) / delta^2

O que é cada peça (explicado na metodologia da fase 1, seção "O tamanho do experimento pela Eq. 9"):
- delta: o efeito que se quer enxergar, em pontos de taxa (decidido em 21/12/2026: uma queda de 1/4 da taxa sem
  memória; reserva de 1/3 se não couber no orçamento);
- omega2: o quanto o efeito da memória muda de uma entrada para outra (só se mede com os dois braços);
- sigmaA2, sigmaB2: o quanto a mesma entrada oscila de uma execução para outra, em cada braço;
- K: repetições de cada entrada; alfa e poder: a confiança.

Antes do piloto o ruído é HIPÓTESE. Modelo usado aqui para ilustrar: a chance de erro de cada entrada, x_i,
segue uma Beta de média p e correlação intraclasse rho (rho = Var(x) / (p(1-p))), e a memória multiplica
x_i por (1 - e) em TODA entrada (efeito proporcional igual). Com esse modelo, omega2 = e^2 * Var(x).
Depois do piloto, omega2, sigmaA2 e sigmaB2 entram medidos (passo 5) e este modelo sai da conta.

Uso: python3 miller_eq9.py
"""
from statistics import NormalDist

z = NormalDist().inv_cdf


def entradas_eq9(p, rho, e, K, alfa=0.05, poder=0.8):
    """Entradas distintas por braço (n da Eq. 9) sob o modelo ilustrativo descrito acima."""
    var_x = rho * p * (1 - p)
    ex2 = var_x + p * p                 # E[x^2]
    sigma_a2 = p - ex2                  # E[x(1-x)]: oscilação dentro da entrada, sem memória
    q = 1 - e
    sigma_b2 = q * p - q * q * ex2      # E[qx(1-qx)]: com memória
    omega2 = e * e * var_x              # variância do efeito entre entradas
    delta = e * p
    confianca = (z(1 - alfa / 2) + z(poder)) ** 2
    return confianca * (omega2 + sigma_a2 / K + sigma_b2 / K) / delta ** 2


if __name__ == "__main__":
    # JoogleAnalytics, erro do pandas, entradas sorteadas, um agente (alfa de 5%, sem divisão entre pares), K = 5.
    # Queda que se quer enxergar (decidido em 21/12/2026): 1/4; reserva de 1/3 se não couber no orçamento.
    # Para cada taxa, vale o maior número entre rho de 0,2 e 0,5 (o ruído é hipótese até o piloto).
    print("taxa sem memória | queda 1/4: entradas, por braço, total | queda 1/3: entradas, por braço, total")
    for p in (0.40, 0.35, 0.25, 0.20, 0.13):    # 35% = julho-agosto e 13% = agosto, da volumetria
        linha = []
        for e in (1 / 4, 1 / 3):
            n = max(entradas_eq9(p, rho, e=e, K=5) for rho in (0.2, 0.5))
            linha.append(f"{n:5.0f} {n * 5:6.0f} {n * 15:6.0f}")
        print(f"{p:16.0%} | {linha[0]}           | {linha[1]}")
