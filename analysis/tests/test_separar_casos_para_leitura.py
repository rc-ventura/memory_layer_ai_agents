"""Os montes de casos para leitura e a conta das respostas (separar_casos_para_leitura.py). Dados sintéticos."""
import contextlib
from importlib.util import module_from_spec, spec_from_file_location
import io
from pathlib import Path
import tempfile
import unittest

RAIZ = Path(__file__).resolve().parents[2]
spec = spec_from_file_location("separar_casos_para_leitura", RAIZ /
                               "analysis/2026-10-trace-law-flow-third/pipeline/validacao/separar_casos_para_leitura.py")
sl = module_from_spec(spec)
spec.loader.exec_module(sl)


def indexado(linha, valor):
    return f"Code execution failed at line '{linha}' due to: InterpreterError: Could not index {valor} with 'a': TypeError: string indices must be integers, not 'str'"


def do_json(linha):
    return f"Code execution failed at line '{linha}' due to: JSONDecodeError: Expecting value: line 1 column 1 (char 0)"


def motivo(texto):
    return "argumento_do_agente" if "deve passar" in texto else "sem_resultado"


class TestMonte(unittest.TestCase):
    def monte(self, codigo, msg):
        return sl.monte("", codigo, msg, motivo)

    def test_frases_de_erro(self):
        c = "r = draft_resposta(assunto='x')\nx = r['a']"
        for valor, esperado in (("Error calling tool 'draft_resposta': Assunto não previsto, apenas ['a']", "monte_3"),
                                ("Error calling tool 'draft_resposta': deve passar versao", "monte_4"),
                                ("Input validation error: None is not of type 'string'", "monte_4"),
                                ("Error calling tool 'draft_resposta': nada", "monte_5")):
            self.assertEqual(self.monte(c, indexado("x = r['a']", valor)), esperado, valor)

    def test_json(self):
        c = "r = get_peticao_inicial_from_pasta(pasta='1')\nx = r['a']"
        self.assertEqual(self.monte(c, indexado("x = r['a']", '{"a": 1}')), "monte_1")
        c = "r = get_peticao_inicial_from_pasta(pasta='1')\nd = json.loads(r)"
        self.assertEqual(self.monte(c, do_json("d = json.loads(r)")), "monte_6")
        self.assertEqual(self.monte("r = '{x}'\nd = json.loads(r)", do_json("d = json.loads(r)")), "monte_2")

    def test_sem_destino(self):
        self.assertIsNone(self.monte("x = a + 1", "due to: TypeError: can only concatenate str"))


class TestBase2(unittest.TestCase):
    def test_todos_os_grupos(self):
        c = "r = get_peticao_inicial_from_pasta(pasta='1')\n"
        passos = [(c + "x = r['a']", indexado("x = r['a']", '{"a": 1}'), ""),
                  ("r = '{x}'\nd = json.loads(r)", do_json("d = json.loads(r)"), ""),
                  ("print(f())", "", "Error calling tool 'f': Assunto não previsto, apenas ['a']"),
                  ("print(f())", "", "Input validation error: None is not of type 'string'"),
                  ("print(f())", "", "Error calling tool 'f': deve passar versao"),
                  ("print(f())", "", "Error calling tool 'f': nada"),
                  (c + "d = json.loads(r)", do_json("d = json.loads(r)"), ""),
                  ("x = 1", "", "ok")]
        prompts = {}
        montes = sl.casos_base2([("e1", "R", "2026-03", "PROMPT", "tarefa", passos)], prompts, motivo)
        self.assertEqual({m: len(c) for m, c in montes.items()},
                         {"base2_1": 1, "base2_2": 1, "base2_3": 1, "base2_4": 2, "base2_5": 1, "base2_6": 1})
        self.assertEqual(prompts, {"PROMPT": "prompt_001.txt"})


class TestConta(unittest.TestCase):
    def test_veredito(self):
        def v(certo, errado, nao_ve, total=999):
            return sl.veredito(["a"] * certo + ["b"] * errado + [sl.NAO_VE] * nao_ve, ("a",), total)
        self.assertEqual((v(32, 8, 0), v(20, 20, 0), v(19, 21, 0)), ("CONFIRMADO", "REVER", "DERRUBADO"))
        self.assertEqual(v(20, 0, 20), "SEM RESPOSTA")
        self.assertEqual((v(20, 3, 0), v(20, 3, 0, 23), v(9, 0, 0, 9)), ("POUCOS CASOS", "CONFIRMADO", "POUCOS CASOS"))

    def test_mistura_os_grupos(self):
        ordem = [g for g, _ in sl.misturar({"a": [(i, 0, []) for i in range(3)], "b": [(9, 0, [])]})]
        self.assertEqual(ordem, ["a", "b", "a", "a"])
        self.assertEqual(sl.misturar({"a": []}), [])

    def test_gravar_e_contar(self):
        with tempfile.TemporaryDirectory() as t, contextlib.redirect_stdout(io.StringIO()) as saida:
            d = Path(t) / "base3"
            casos = {m: [(f"e{i}", str(i), [("mensagem de erro", "segredo", 50)]) for i in range(n)]
                     for m, n in (("monte_3", 45), ("monte_2", 5))}
            sl.gravar(casos, d)
            self.assertEqual(len(list(d.glob("lote_*.txt"))), 3)
            self.assertNotIn("monte", (d / "lote_001.txt").read_text(encoding="utf-8"))
            linhas = [f"base3-{i:04d},codigo_recusado" for i in range(1, 21)]
            (d / "lote_001.csv").write_text("caso,resposta\n" + "\n".join(linhas), encoding="utf-8")
            (d / "lote_002.csv").write_text("\n".join(f"base3-{i:04d},codigo_recusado" for i in range(21, 40))
                                            + "\nbase3-0040,inventada\nbase3-9999,outro", encoding="utf-8")
            (d / "lote_001_leitor2.csv").write_text("\n".join(linhas[:10]) + "\nbase3-0011,outro", encoding="utf-8")
            sl.contar(Path(t))
            with self.assertRaises(SystemExit):
                sl.gravar(casos, d)
        texto = saida.getvalue()
        for trecho in ("código de assunto: CONFIRMADO", "lidos 34 de 45", "texto colado: POUCOS CASOS", "lidos 39 de 50",
                       "respostas inválidas: 2", "dois leitores: 10 de 11 iguais"):
            self.assertIn(trecho, texto)
        self.assertNotIn("segredo", texto)

    def test_corta_guarda_o_fim(self):
        self.assertTrue(sl.corta("a" * 500 + "FIM", 90).endswith("FIM"))


if __name__ == "__main__":
    unittest.main()
