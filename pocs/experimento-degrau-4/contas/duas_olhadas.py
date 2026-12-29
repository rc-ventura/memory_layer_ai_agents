"""Olhar o resultado duas vezes (rodar, olhar, e rodar mais se der inconclusivo) aumenta o "sinal à toa"?

Simulação de 21/12/2026, usada para comparar o desenho em duas etapas com o desenho fixo (escolhido).
Mundo: a memória NÃO faz nada. A estatística de teste de cada etapa é normal padrão; a segunda olhada usa
as duas etapas juntas (mesmo tamanho cada). Conta-se a chance de algum teste dar "funciona".

Resultado (semente 2, 200 mil rodadas): 5% em cada olhada -> 8,3%; Pocock (2,94% e 2,94%) -> 5,0%;
O'Brien-Fleming (0,52% e 4,80%) -> 4,9%. Os limites de Pocock e O'Brien-Fleming são os valores de tabela
para duas olhadas, citados de memória (referências não conferidas); a simulação confirma que dão ~5% no total.
Uso: python3 duas_olhadas.py
"""
import math
import random
from statistics import NormalDist

random.seed(2)
R = 200000
z = NormalDist().inv_cdf


def sinal_a_toa(limite1, limite2):
    acertos = 0
    for _ in range(R):
        a = random.gauss(0, 1)              # 1ª etapa
        b = random.gauss(0, 1)              # o que a 2ª etapa acrescenta
        z1 = a
        z2 = (a + b) / math.sqrt(2)         # 2ª olhada: as duas etapas juntas
        if abs(z1) > limite1 or abs(z2) > limite2:
            acertos += 1
    return acertos / R


if __name__ == "__main__":
    print(f"5% em cada olhada:               {sinal_a_toa(z(0.975), z(0.975)):.1%}")
    print(f"Pocock (2,94% e 2,94%):          {sinal_a_toa(z(1 - 0.0294 / 2), z(1 - 0.0294 / 2)):.1%}")
    print(f"O'Brien-Fleming (0,52% e 4,80%): {sinal_a_toa(z(1 - 0.0052 / 2), z(1 - 0.0480 / 2)):.1%}")
