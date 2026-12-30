"""O voto da maioria e a cópia dos casos (desempatar_leitura.py). Dados sintéticos."""
import contextlib
from importlib.util import module_from_spec, spec_from_file_location
import io
from pathlib import Path
import tempfile
import unittest

RAIZ = Path(__file__).resolve().parents[2]
spec = spec_from_file_location("desempatar_leitura", RAIZ /
                               "analysis/2026-10-trace-law-flow-third/pipeline/validacao/desempatar_leitura.py")
de = module_from_spec(spec)
spec.loader.exec_module(de)
ASSUNTO = "Error calling tool 'f': Assunto não previsto, apenas ['a-b']"


class TestVoto(unittest.TestCase):
    def test_maioria(self):
        self.assertEqual(de.maioria(["instrucao", "ferramenta", "agente"]), de.HARNESS)
        self.assertEqual(de.maioria(["agente", "agente", "instrucao"]), de.AGENTE)
        self.assertEqual(de.maioria(["agente", "instrucao", "nao_da_para_ver"]), de.SEM_LADO)

    def test_veredito(self):
        casos = [str(i) for i in range(10)]
        def l(n):
            return {c: "instrucao" if i < n else "agente" for i, c in enumerate(casos)}
        self.assertEqual(de.veredito([l(6)] * 3, casos)[0], "SINAL DE HARNESS")
        self.assertEqual(de.veredito([l(4)] * 3, casos)[0], "DO AGENTE")
        self.assertEqual(de.veredito([l(5)] * 3, casos)[0], "SEM DECISÃO")
        self.assertEqual(de.veredito([l(10), l(10), l(6)], casos)[0], "LEITURA INSTÁVEL")
        self.assertEqual(de.veredito([l(10), l(10), {}], casos)[0], "FALTA LER")


class TestPontaAPonta(unittest.TestCase):
    def test_separar_e_contar(self):
        with tempfile.TemporaryDirectory() as t, contextlib.redirect_stdout(io.StringIO()) as saida:
            pasta = Path(t)
            casos = {"base2_1": [("e1", "R:0", [("m", "x", 9)])], "base2_4": [("e9", "R:0", [("m", "fora", 9)])],
                     "base2_3": [("e2", "R:0", [("m", "segredo", 9)])]}
            de.sl.gravar(casos, pasta / "base2")
            de.separar(pasta)
            texto = (pasta / "desempate/lote_001.txt").read_text(encoding="utf-8")
            self.assertEqual((texto.count("===== CASO"), "fora" in texto), (2, False))
            ids = sorted(de.ler_indice(pasta))
            linhas = "caso,resposta,onde\n" + "\n".join(f"{c},instrucao,regra 5" for c in ids)
            (pasta / "base2/lote_001.csv").write_text(linhas, encoding="utf-8")
            for n in de.NOVOS:
                (pasta / f"desempate/lote_001_{n}.csv").write_text(linhas, encoding="utf-8")
            de.contar(pasta, [("e2", "R", "2026-03", "", "assunto DCR", [("f(assunto='DCR')", "", ASSUNTO)])])
        s = saida.getvalue()
        self.assertEqual(s.count("SINAL DE HARNESS"), 2)
        self.assertIn("o usuário escreveu assim → harness: 1", s)
        self.assertIn("instrucao · regra 9: 3", s)
        self.assertNotIn("segredo", s)


if __name__ == "__main__":
    unittest.main()
