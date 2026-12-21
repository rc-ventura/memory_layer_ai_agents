"""Reaproveitar as execuções do piloto no experimento final infla o "sinal à toa"?

Simulação da decisão de 21/12/2026 (piloto interno). Mundo: a memória NÃO faz nada.
Chance de erro de cada entrada x_i ~ Beta (média 0,3, correlação intraclasse 0,3); K = 3 por braço.
Piloto: 20 entradas. Final: 60 entradas novas. Teste pareado unilateral (sem - com) > 0, limite de 5%,
erro-padrão pelo TCL sobre as diferenças por entrada (Miller 2024, Eq. 7).

Três maneiras de tratar o piloto:
- descartá-lo (só o final conta);
- reaproveitá-lo sem que o piloto decida nada pelo efeito;
- reaproveitá-lo, mas só seguir com o par se o piloto mostrou queda (o que a decisão proíbe).

Resultado de 21/12/2026 (semente 1, 20 mil rodadas): 5,4% / 5,3% / 9,2% dos pares que seguiram.
Uso: python3 reuso_piloto.py
"""
import math
import random
from statistics import NormalDist, mean, stdev

random.seed(1)
P, RHO, K = 0.3, 0.3, 3
A = P * (1 / RHO - 1)
B = (1 - P) * (1 / RHO - 1)


def diferenca_de_uma_entrada():
    x = random.betavariate(A, B)
    sem = sum(random.random() < x for _ in range(K)) / K
    com = sum(random.random() < x for _ in range(K)) / K   # mesma chance: memória inútil
    return sem - com


def rejeita(diferencas):
    se = stdev(diferencas) / math.sqrt(len(diferencas))
    return se > 0 and mean(diferencas) / se > NormalDist().inv_cdf(0.95)


if __name__ == "__main__":
    R = 20000
    so_final = reusa = reusa_portao = seguiram = 0
    for _ in range(R):
        piloto = [diferenca_de_uma_entrada() for _ in range(20)]
        final = [diferenca_de_uma_entrada() for _ in range(60)]
        so_final += rejeita(final)
        reusa += rejeita(piloto + final)
        if mean(piloto) > 0:
            seguiram += 1
            reusa_portao += rejeita(piloto + final)
    print(f"só o final (piloto descartado):            {so_final / R:.1%}")
    print(f"reaproveita, sem olhar o efeito no piloto: {reusa / R:.1%}")
    print(f"reaproveita, segue só se o piloto caiu:    {reusa_portao / seguiram:.1%} dos que seguiram")
