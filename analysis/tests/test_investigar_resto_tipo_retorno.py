"""Quem errou nos erros sem destino de U_tipo_retorno (investigar_resto_tipo_retorno.py). Dados sintéticos."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import re
from types import SimpleNamespace
import unittest

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
spec = spec_from_file_location("investigar_resto_tipo_retorno", RAIZ /
                               "analysis/2026-10-trace-law-flow-third/pipeline/validacao/investigar_resto_tipo_retorno.py")
ir = module_from_spec(spec)
spec.loader.exec_module(ir)

BP = SimpleNamespace(TEXTO_NUMA_CONTA=re.compile("can only concatenate str"),
                     motivo_da_falha=lambda m: "argumento_do_agente" if "deve passar" in m else "sem_resultado")
CONTRATOS = {"dic": ir.C_DICT, "lis": ir.C_LISTA, "jso": ir.C_JSON, "tex": ir.C_TEXTO, "num": ir.C_NUMERO, "nao": ir.C_NAO_DIZ}


def falha(linha, motivo):
    return f"Code execution failed at line '{linha}' due to: {motivo}"


def indexado(linha, valor, chave="a"):
    return falha(linha, f"InterpreterError: Could not index {valor} with '{chave}': TypeError: string indices must be integers")


def um(codigo, msg, anterior=""):
    t = pd.DataFrame([{"exec_id": "e", "role": "R", "err_msg": msg, "code": codigo, "anterior": anterior,
                       "seguinte_code": "x = json.loads(r)", "seguinte_err": None}])
    return ir.medir(t, CONTRATOS, BP).iloc[0]


class TestContrato(unittest.TestCase):
    def test_promete(self):
        for assinatura, doc, esperado in (
                ("object", "Returns: dict: {'a': float} Args: x", ir.C_DICT), ("object", "Returns: str: JSON com a. Args: x", ir.C_JSON),
                ("object", "Returns: str: o total. Args: json", ir.C_TEXTO), ("object", "returns a list of documents", ir.C_LISTA),
                ("dict", "Returns: x (list): A json string of a list", ir.C_JSON), ("object", "faz algo", ir.C_NAO_DIZ),
                ("str", "chama o agente", ir.C_TEXTO), ("object", "Returns:\n   float: o valor", ir.C_NUMERO)):
            self.assertEqual(ir.promete(assinatura, doc), esperado, doc)

    def test_prompt_e_versoes(self):
        p = 'def f(a: str) -> object:\n    """Returns: dict: x"""\n\ndef g(b: int) -> str:\n    """nada"""\n'
        self.assertEqual(ir.contratos_dos_prompts([p, None]), {"f": {ir.C_DICT}, "g": {ir.C_TEXTO}})
        junto = ir.juntar({"1": {"f": [ir.C_DICT], "g": [ir.C_NAO_DIZ]}, "2": {"f": [ir.C_TEXTO], "g": [ir.C_LISTA]}})
        self.assertEqual(junto, {"f": ir.C_MUDA, "g": ir.C_LISTA})


class TestQuem(unittest.TestCase):
    def caso(self, codigo, msg, leitura, quem, **k):
        e = um(codigo, msg, **k)
        self.assertEqual((e.leitura, e.quem), (leitura, quem), codigo)
        return e

    def test_texto_como_dicionario(self):
        for f, quem in (("dic", ir.FERRAMENTA), ("tex", ir.AGENTE), ("nao", ir.INCERTO), ("sumiu", ir.INCERTO)):
            self.caso(f"r = {f}(x=1)\nv = r['a']", indexado("v = r['a']", '{"a": 1}'), ir.L_JSON, quem)
        e = self.caso("r = dic(x=1)\nv = r['b']['a']", indexado("v = r['b']['a']", "oi"), ir.L_COMUM, ir.INCERTO)
        self.assertEqual(e.como, ir.CAMPO)

    def test_letra_por_letra(self):
        c = "for d in {}:\n    v = d['a']"
        e = self.caso("r = lis(x=1)\n" + c.format("r"), indexado(c.format("r"), "["), ir.L_LETRA, ir.FERRAMENTA)
        self.assertEqual(e.como, ir.DIRETO)
        self.caso("r = lis(x=1)\n" + c.format("r[0]"), indexado(c.format("r[0]"), "["), ir.L_LETRA, ir.INCERTO)

    def test_a_chave_da_mensagem_escolhe_a_origem(self):
        c = "a = dic(x=1)\nb = tex(x=1)\nv = a['a'] + b['b']"
        e = um(c, indexado("v = a['a'] + b['b']", "oi", "b"))
        self.assertEqual((e.origem, e.quem), ("tex", ir.AGENTE))

    def test_lista_de_verdade(self):
        def msg(v):
            return falha("v = r.get('a')", f"InterpreterError: Object {v} has no attribute get")
        self.caso("r = lis(x=1)\nv = r.get('a')", msg("[{'a': 1}]"), ir.L_LISTA, ir.AGENTE)
        self.caso("r = lis(x=1)\nv = r.get('a')", msg('[{"a": 1}]'), ir.L_JSON, ir.FERRAMENTA)

    def test_json(self):
        erro = falha("d = json.loads(r)", "JSONDecodeError: Expecting value: line 1 column 1 (char 0)")
        for f, quem in (("jso", ir.FERRAMENTA), ("tex", ir.AGENTE), ("dic", ir.FERRAMENTA)):
            self.caso(f"r = {f}(x=1)\nd = json.loads(r)", erro, ir.L_NAO_JSON, quem)
        ja_era = falha("d = json.loads(r)", "TypeError: the JSON object must be str, bytes or bytearray, not dict")
        self.caso("r = dic(x=1)\nd = json.loads(r)", ja_era, ir.L_JA_ERA, ir.AGENTE)
        self.caso("r = jso(x=1)\nd = json.loads(r)", ja_era, ir.L_JA_ERA, ir.FERRAMENTA)
        self.caso("r = '{}'\nd = json.loads(r)", erro, ir.L_NAO_JSON, ir.AGENTE)

    def test_funcao_auxiliar(self):
        c = "def ler(t):\n    return json.loads(t)\nd = ler(jso(x=1))"
        e = um(c, falha("d = ler(jso(x=1))", "JSONDecodeError: Expecting value: line 1 column 1 (char 0)"))
        self.assertEqual((e.origem, e.quem), ("jso", ir.FERRAMENTA))

    def test_conta(self):
        msg = falha("t = 'R$ ' + v * 2", "TypeError: can only concatenate str")
        for f, quem in (("num", ir.FERRAMENTA), ("tex", ir.AGENTE)):
            self.caso(f"v = {f}(x=1)\nt = 'R$ ' + v * 2", msg, ir.L_CONTA, quem)
        frase = "ValueError: could not convert string to float: \"Error calling tool 'num': {}\""
        c = "v = num(x=1)\nt = float(v)"
        self.caso(c, falha("t = float(v)", frase.format("nada")), ir.L_ERRO, ir.FERRAMENTA)
        self.caso(c, falha("t = float(v)", frase.format("deve passar x")), ir.L_ERRO, ir.AGENTE)

    def test_sem_origem(self):
        self.assertEqual(um("v = r['a']", indexado("v = r['a']", "oi")).origem, ir.SEM_ORIGEM)
        e = um("v = r['a']", indexado("v = r['a']", "oi"), anterior="r = tex(x=1)")
        self.assertEqual((e.origem, e.converte, e.seguinte_erra), ("tex", True, False))


class TestVereditos(unittest.TestCase):
    def v(self, ag, fe, sem):
        return ir.veredito(pd.DataFrame({"quem": [ir.AGENTE] * ag + [ir.FERRAMENTA] * fe + [ir.INCERTO] * sem}))[0]

    def test_quem(self):
        self.assertEqual((self.v(70, 30, 0), self.v(0, 70, 30), self.v(50, 50, 0)), ("O AGENTE", "A FERRAMENTA", "MISTO"))
        self.assertEqual((self.v(40, 0, 60), self.v(10, 10, 9)), ("SEM RESPOSTA", "SEM RESPOSTA"))

    def test_recusas(self):
        def r(v, codigo):
            return {"exec_id": "e", "role": "R", "err_msg": indexado("v = r['a']", "Input validation error: " + v), "code": codigo,
                    "anterior": None}
        X = ir.medir_recusas(pd.DataFrame([r("None is not of type 'string'", "r = f(x=None)"), r("None is not of type 'string'", "r = f(x=y)"),
                                           r("'z' is not one of ['a']", "r = f(x='z')"), r("'z' is a required property", "r = f()")]))
        self.assertEqual(list(X.motivo), ["esperava string, veio None"] * 2 + ["outra: valor fora da lista aceita", "falta campo obrigatório"])
        self.assertEqual(list(X.none_escrito), [True, False, False, False])
        self.assertEqual([ir.veredito_recusas(pd.DataFrame({"motivo": ["esperava a"] * a + ["outra"] * b}))[0]
                          for a, b in ((70, 30), (39, 61), (50, 50), (5, 5))], ["O TEXTO COBRE", "NÃO COBRE", "EM PARTE", "SEM RESPOSTA"])


if __name__ == "__main__":
    unittest.main()
