"""Onde uma versão do prompt difere das sem erro (comparar_versao_prompt.py). Sintético."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import unittest

RAIZ = Path(__file__).resolve().parents[2]
spec = spec_from_file_location(
    "comparar_versao_prompt",
    RAIZ / "analysis/2026-10-trace-law-flow-third/pipeline/validacao/comparar_versao_prompt.py")
cv = module_from_spec(spec)
spec.loader.exec_module(cv)

BASE = """Você faz X.
def peticao(n: string) -> object:
    devolve texto JSON
1. peticao(n=1)
   converta com json.loads
"""


class TestComparar(unittest.TestCase):
    def test_lugar_so_com_numero_e_ferramenta(self):
        self.assertEqual([l for l, _ in cv.linhas_com_lugar(BASE + "2. Nome De Pessoa\n")],
                         ["começo do prompt", "declaração de peticao", "declaração de peticao", "etapa 1: peticao",
                          "etapa 1: peticao", "item numerado 2"])

    def test_so_na_alvo_e_faltando(self):
        alvo = BASE.replace("   converta com json.loads\n", "   guarde textos\n")
        so_alvo, falta = cv.comparar(alvo, [BASE, BASE + "outra linha\n"])
        self.assertEqual(so_alvo, [("etapa 1: peticao", "guarde textos")])
        self.assertEqual(falta, [("etapa 1: peticao", "converta com json.loads")])
        self.assertIn("etapa 1: peticao", cv.por_lugar(so_alvo))
        self.assertNotIn("guarde", cv.por_lugar(so_alvo))        # na tela não sai texto do prompt


if __name__ == "__main__":
    unittest.main()
