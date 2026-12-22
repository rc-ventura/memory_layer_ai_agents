"""As três contas que fecham a hipótese das falhas de json.loads (fechar_hipotese_json_tipo_retorno.py). Sintético."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import unittest

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
spec = spec_from_file_location(
    "fechar_hipotese_json_tipo_retorno",
    RAIZ / "analysis/2026-10-trace-law-flow-third/pipeline/validacao/fechar_hipotese_json_tipo_retorno.py")
fh = module_from_spec(spec)
spec.loader.exec_module(fh)
ar = fh.ar


def linhas(estrategia, n, erros, converte=True, status="1"):
    return [{"estratégia": estrategia, fh.CONVERTE: converte, "erra no seguinte": i < erros, "status": status}
            for i in range(n)]


class TestFechar(unittest.TestCase):
    def test_item1_pelos_limites(self):
        self.assertIn("PASSAGEIRA", fh.item1(pd.DataFrame(linhas(ar.MESMA, 40, 10)))[2])        # 75% sem erro
        self.assertIn("DEPENDE DO CASO", fh.item1(pd.DataFrame(linhas(ar.MESMA, 40, 34)))[2])   # 15% sem erro
        self.assertIn("INCONCLUSIVO", fh.item1(pd.DataFrame(linhas(ar.MESMA, 40, 21)))[2])      # 47,5% sem erro
        self.assertIn("PASSAGEIRA", fh.item1(pd.DataFrame(linhas(ar.MESMA, 40, 20)))[2])        # 50% já é passageira
        self.assertIn("SEM RESPOSTA", fh.item1(pd.DataFrame(linhas(ar.MESMA, 10, 0)))[2])

    def test_item1_so_conta_mesma_chamada_que_converte(self):
        F = pd.DataFrame(linhas(ar.MESMA, 40, 0, converte=False) + linhas(ar.ARGUMENTOS, 40, 0))
        self.assertIn("SEM RESPOSTA", fh.item1(F)[2])

    def test_item2(self):
        F = pd.DataFrame(linhas(ar.DESISTE, 40, 0, status="7") + linhas(ar.MESMA, 40, 0, status="1"))
        t, v = fh.item2(F)
        self.assertIn("DIFERE no código", v)
        F = pd.DataFrame(linhas(ar.DESISTE, 40, 0, status="1") + linhas(ar.MESMA, 40, 0, status="1"))
        self.assertIn("NÃO DIFERE", fh.item2(F)[1])
        F = pd.DataFrame(linhas(ar.DESISTE, 5, 0) + linhas(ar.MESMA, 40, 0))
        self.assertIn("SEM RESPOSTA", fh.item2(F)[1])

    def test_item3_concentrado_e_espalhado(self):
        base_uniforme = pd.Series([f"2026080{d}" for d in range(1, 10)] * 100)
        pico = pd.Series(["20260801"] * 50 + ["20260802"] * 50 + ["20260803"] * 50 + ["20260804"] * 5)
        self.assertIn("CONCENTRADO", fh.item3(pico, base_uniforme)[1])
        espalhado = pd.Series([f"2026080{d}" for d in range(1, 10)] * 10)
        self.assertIn("ESPALHADO", fh.item3(espalhado, base_uniforme)[1])
        self.assertIn("SEM RESPOSTA", fh.item3(pd.Series([], dtype=object), base_uniforme)[1])
        um_dia = pd.Series(["20260801"] * 50)              # tudo em um dia: coluna de data errada, não é resposta
        self.assertIn("só dia", fh.item3(um_dia, um_dia)[1])

    def test_dia_vem_do_inicio_da_execucao(self):
        df = pd.DataFrame({"cod_idef_exeo": ["a", "a", "b"],
                           "dat_hor_inio_exeo": ["2026-08-03 10:00:00", "2026-08-03 10:00:00", "2026-07-30 23:59:59"]})
        self.assertEqual(fh.dia_da_execucao(df), {"a": "20260803", "b": "20260730"})

    def test_concentracao_acompanha_a_base_no_mesmo_pico(self):
        # o pico das falhas coincide com o pico de todos os erros: razão perto de 1, não é incidente
        dias = pd.Series(["20260801"] * 60 + ["20260802"] * 60)
        base = pd.Series(["20260801"] * 600 + ["20260802"] * 600)
        self.assertIn("ESPALHADO", fh.item3(dias, base)[1])


if __name__ == "__main__":
    unittest.main()
