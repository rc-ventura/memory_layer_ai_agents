"""De quem é o erro quando a ferramenta devolve uma frase de erro (investigar_falha_da_ferramenta.py). Sintético."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import unittest

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
PIPE = RAIZ / "analysis/2026-10-trace-law-flow-third/pipeline"
spec = spec_from_file_location("investigar_falha_da_ferramenta", PIPE / "validacao/investigar_falha_da_ferramenta.py")
fx = module_from_spec(spec)
spec.loader.exec_module(fx)


def recusa(ferramenta, *codigos):
    return f"Error calling tool '{ferramenta}': Assunto não previsto, apenas {list(codigos)}"


def erro(v):
    return (f"Code execution failed at line 'x = r['a']' due to: InterpreterError: Could not index {v} with 'a': "
            "TypeError: string indices must be integers, not 'str'")


def caso(v, code, seguinte="", seguinte_err="", seguinte_obs="", anterior="", obs=""):
    return {"exec_id": "e1", "role": "R", "mes": "2026-08", "err_msg": erro(v), "code": code, "anterior": anterior,
            "observations": obs, "seguinte_code": seguinte, "seguinte_err": seguinte_err, "seguinte_obs": seguinte_obs}


JUROS = recusa("responde", "dcr-discorda_de_juros", "dcr-negociar")
CARTAO = recusa("redige", "discorda_debito", "cartoes")


class TestCodigo(unittest.TestCase):
    def classe(self, assunto, code=None):
        t = pd.DataFrame([caso(JUROS, code or f"r = responde(assunto='{assunto}')\nx = r['a']"),
                          caso(CARTAO, "r = redige(assunto='zzz')\nx = r['a']")])
        return fx.medir_assunto(t)[0].iloc[0]["classe"]

    def test_classes(self):
        for assunto, esperado in (("discorda_juros", fx.QUASE), ("DCR", fx.QUASE), ("discorda_debito", fx.DE_OUTRA),
                                  ("fraude", fx.OUTRO), ("dcr-negociar", fx.NA_LISTA)):
            self.assertEqual(self.classe(assunto), esperado, assunto)

    def test_codigo_por_variavel_e_ilegivel(self):
        self.assertEqual(self.classe("", "s = 'discorda_debito'\nr = responde(tipo_assunto=s)\nx = r['a']"), fx.DE_OUTRA)
        self.assertEqual(self.classe("", "r = responde(assunto=calcula())\nx = r['a']"), fx.SEM_LER)

    def test_lista_ausente(self):
        self.assertEqual(fx.aceitos("Assunto não previsto"), frozenset())


class TestSeguinte(unittest.TestCase):
    def um(self, **k):
        return fx.medir_assunto(pd.DataFrame([caso(JUROS, "r = responde(assunto='x')\nx = r['a']", **k)]))[0].iloc[0]

    def test_troca_e_a_recusa_some(self):
        r = self.um(seguinte="r = responde(assunto='dcr-negociar')")
        self.assertEqual((r["seguinte"], r["recusa_de_novo"]), (fx.SEG_ACEITO, False))

    def test_recusa_de_novo_impressa_ou_no_erro(self):
        for k in ({"seguinte_obs": JUROS}, {"seguinte_err": erro(JUROS)}):
            r = self.um(seguinte="r = responde(assunto='y')", **k)
            self.assertEqual((r["seguinte"], r["recusa_de_novo"]), (fx.SEG_OUTRO, True))
        self.assertFalse(self.um(seguinte="print(1)", seguinte_obs=CARTAO)["recusa_de_novo"])
        self.assertEqual(self.um(seguinte="print(1)")["seguinte"], fx.SEG_SEM)


class TestVereditos(unittest.TestCase):
    def test_codigo(self):
        def v(**n):
            nomes = {"trocado": fx.DE_OUTRA, "outro": fx.OUTRO, "sem": fx.SEM_LER}
            return fx.veredito_codigo(pd.DataFrame({"classe": [nomes[k] for k, q in n.items() for _ in range(q)]}))[0]
        self.assertEqual(v(trocado=70, outro=30), "CÓDIGO TROCADO")
        self.assertEqual(v(trocado=39, outro=61), "A FERRAMENTA NÃO ATENDE O CASO")
        self.assertEqual(v(trocado=50, outro=50), "MISTO")
        self.assertEqual(v(trocado=60, outro=20, sem=20), "SEM RESPOSTA")
        self.assertEqual(v(trocado=29), "SEM RESPOSTA")

    def test_troca(self):
        def v(some, volta):
            return fx.veredito_troca(pd.DataFrame({"seguinte": fx.SEG_ACEITO,
                                                   "recusa_de_novo": [False] * some + [True] * volta}))[0]
        self.assertEqual((v(75, 25), v(50, 50), v(49, 51), v(29, 0)),
                         ("TROCAR RESOLVE", "PARCIAL", "NÃO RESOLVE", "SEM RESPOSTA"))


class TestResto(unittest.TestCase):
    def test_plataforma_e_nao_reconhecido(self):
        t = pd.DataFrame([caso("Error calling tool 'f': Failed to fetch x", "x"),
                          caso("Error calling tool 'g': KeyError: segredo", "x"), caso(JUROS, "x")])
        grupo = lambda m: "plataforma" if "fetch" in m else "fora" if "previsto" in m else "nao_reconhecido"
        B = fx.medir_plataforma(t, grupo, [("plataforma", "failed to fetch", "b1")], lambda m: "m")
        self.assertEqual(list(B["regra_ou_excecao"]), ["failed to fetch", "KeyError"])

    def test_visibilidade(self):
        t = pd.DataFrame([caso(JUROS, "r = responde()\nx = r['a']"), caso(JUROS, "x = r['a']", anterior="r = responde()"),
                          caso(JUROS, "if isinstance(r, dict): x = r['a']")])
        onde, confere = fx.medir_visibilidade(t)
        self.assertEqual(sorted(onde.values()), [1, 1, 1])
        self.assertEqual(confere["tem alguma conferência"], 1)

    def test_json_com_a_frase(self):
        msg = ("Code execution failed at line 'd = json.loads(r)' due to: JSONDecodeError: Expecting value: line 1 "
               "column 1 (char 0)")
        base = caso("", "r = pet()\nd = json.loads(r)") | {"err_msg": msg}
        t = pd.DataFrame([base | {"observations": "Execution logs:\nError calling tool 'pet': x"},
                          base | {"seguinte_obs": "Error calling tool 'pet': x"}, base,
                          base | {"seguinte_obs": "Error calling tool 'outra': x"}])
        self.assertEqual(list(fx.medir_json(t, ("pet",))["frase"]),
                         ["impressa no próprio passo", "aparece no passo seguinte", "não aparece", "não aparece"])


if __name__ == "__main__":
    unittest.main()
