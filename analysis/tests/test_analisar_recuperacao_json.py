"""O que o agente faz e escreve depois do json.loads que falhou (analisar_recuperacao_json.py). Sintético."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import unittest

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
spec = spec_from_file_location(
    "analisar_recuperacao_json",
    RAIZ / "analysis/2026-10-trace-law-flow-third/pipeline/validacao/analisar_recuperacao_json.py")
ar = module_from_spec(spec)
spec.loader.exec_module(ar)

G = ("peticao", "ingestao")
LINHA = "d = json.loads(peticao(n=1))"
ERRO = "Code execution failed at line '{}' due to: JSONDecodeError: Expecting value: line 1 column 1 (char 0)"


def falha(seguinte="", pensou="", seguinte_err=None, code=LINHA):
    return {"exec_id": "e1", "err_msg": ERRO.format(LINHA), "code": code, "anterior": "", "seguinte_code": seguinte,
            "seguinte_thought": pensou, "seguinte_err": seguinte_err}


def um(**kw):
    return ar.medir(pd.DataFrame([falha(**kw)]), G).iloc[0]


class TestRecuperacao(unittest.TestCase):
    def test_estrategias(self):
        e = ar.estrategia
        self.assertEqual(e(LINHA, "r = peticao(n=1)", "peticao", G), ar.MESMA)
        self.assertEqual(e(LINHA, "r = peticao(n=2)", "peticao", G), ar.ARGUMENTOS)
        self.assertEqual(e(LINHA, "r = ingestao(t=1)", "peticao", G), ar.OUTRA)
        self.assertEqual(e(LINHA, "print(r)", "peticao", G), ar.INSPECIONA)
        self.assertEqual(e(LINHA, "final_answer('x')", "peticao", G), ar.DESISTE)
        self.assertEqual(e(LINHA, "x = 1", "peticao", G), ar.NADA)
        self.assertEqual(e(LINHA, "", "peticao", G), ar.SEM_SEGUINTE)

    def test_sinais_do_codigo(self):
        s = ar.sinais_do_codigo("for i in range(3):\n    try:\n        r = peticao(n=1)\n    except Exception:\n"
                                "        pass\nif not r:\n    time.sleep(1)\nd = json.loads(r)", "peticao", G)
        self.assertTrue(all(s[k] for k in ("protege com try/except", "repete em laço", "espera antes (sleep)",
                                           "converte de novo com json.loads",
                                           "confere o retorno (tipo, vazio, início)")))
        self.assertFalse(s["usa outro decodificador"] or s["trata a cerca"] or s["imprime"])

    def test_linha_completa(self):
        r = um(seguinte="r = peticao(n=1)\nprint(r)", pensou="A ferramenta devolveu vazio, vou tentar novamente",
               seguinte_err="")
        self.assertEqual((r["estratégia"], r["erra no seguinte"]), (ar.MESMA, False))
        self.assertTrue(r["raciocínio · diz que veio vazio"] and r["raciocínio · diz que vai tentar de novo"])
        self.assertFalse(r["raciocínio · fala em erro ou falha da ferramenta"])

    def test_so_primeiro_caractere_entra(self):
        outro = falha() | {"err_msg": "Code execution failed at line '{}' due to: JSONDecodeError: Extra data: line 1 "
                           "column 3 (char 2)".format(LINHA)}
        self.assertEqual(len(ar.medir(pd.DataFrame([outro]), G)), 0)

    def test_leitura_pelos_limites(self):
        def serie(estrategia, n, erros):
            return [{"estratégia": estrategia, "erra no seguinte": i < erros} for i in range(n)]
        F = pd.DataFrame(serie(ar.MESMA, 40, 4) + serie(ar.INSPECIONA, 40, 36))
        self.assertIn(ar.MESMA, ar.leitura(F))
        self.assertIn("SE DESTACAM", ar.leitura(F))
        F = pd.DataFrame(serie(ar.MESMA, 40, 20) + serie(ar.INSPECIONA, 40, 22))
        self.assertIn("NENHUMA SE DESTACA", ar.leitura(F))
        pouco = pd.DataFrame(serie(ar.MESMA, 10, 0) + serie(ar.INSPECIONA, 40, 40))     # 10 casos: abaixo de 30
        self.assertIn("NENHUMA SE DESTACA", ar.leitura(pouco))

    def test_amostra_fora_do_repositorio(self):
        import tempfile
        t = pd.DataFrame([falha(seguinte="r = peticao(n=1)")])
        F = ar.medir(t, G)
        with tempfile.TemporaryDirectory() as d:
            saida = Path(d) / "amostra.txt"
            self.assertEqual(ar.escrever_amostra(t, F, G, saida, 5), 1)
            self.assertIn("código do passo seguinte", saida.read_text(encoding="utf-8"))
        self.assertEqual(ar.main(["--amostra", "3", "--saida", str(RAIZ / "analysis" / "x.txt")]), 1)


if __name__ == "__main__":
    unittest.main()
