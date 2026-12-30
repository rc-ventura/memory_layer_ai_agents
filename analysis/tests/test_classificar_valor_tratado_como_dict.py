"""O que veio no lugar do dicionário (classificar_valor_tratado_como_dict.py). Sintético."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import unittest

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
PIPE = RAIZ / "analysis/2026-10-trace-law-flow-third/pipeline"
spec = spec_from_file_location("classificar_valor_tratado_como_dict",
                               PIPE / "validacao/classificar_valor_tratado_como_dict.py")
cv = module_from_spec(spec)
spec.loader.exec_module(cv)

FALHA = "Error calling tool 'draft_resposta': assunto fora da lista"


def indexa(v, linha="x = r['a']"):
    return (f"Code execution failed at line '{linha}' due to: InterpreterError: Could not index {v} with 'a': "
            "TypeError: string indices must be integers, not 'str'")


def atributo(v, nome="get", linha="x = r.get('a')"):
    return f"Code execution failed at line '{linha}' due to: InterpreterError: Object {v} has no attribute {nome}"


def caso(msg, code="r = draft_resposta(1)\nx = r['a']", seguinte_err=""):
    return {"exec_id": "e1", "role": "R", "err_msg": msg, "code": code, "anterior": "", "seguinte_err": seguinte_err,
            "tem_seguinte": True}


def um(*a, **k):
    return cv.medir(pd.DataFrame([caso(*a, **k)]), lambda m: "grupo:" + m).iloc[0]


class TestClasse(unittest.TestCase):
    def test_cada_classe(self):
        for v, esperado in ((FALHA, cv.FALHOU), ("Input validation error: None is not of type 'string'", cv.RECUSADO),
                            ('{"a": 1}', cv.JSON_OK), ('```json\n{"a": 1}\n```', cv.JSON_OK), ("{'a': None}", cv.REPR),
                            ('{"a": 1', cv.PARTIDO), ("Erro ao buscar", cv.PARECE_ERRO), ("ValueError: x", cv.PARECE_ERRO),
                            ("Prezada cliente", cv.OUTRO), ("[", cv.LETRA_JSON), ("E", cv.LETRA), (None, cv.SEM_VALOR)):
            self.assertEqual(cv.classe(v), esperado, v)

    def test_valor_com_as_palavras_da_mensagem_dentro(self):
        self.assertEqual(cv.valor(indexa('{"a": "ir with ele: já"}')), '{"a": "ir with ele: já"}')
        self.assertEqual(cv.valor(atributo('{"a": "x has no attribute y"}')), '{"a": "x has no attribute y"}')

    def test_o_codigo_da_linha_nao_e_o_valor(self):
        self.assertEqual(cv.valor(indexa(FALHA, "x = 'Could not index z'")), FALHA)

    def test_recusado_sem_mostrar_o_valor(self):
        self.assertEqual(cv.motivo_do_recusado("Input validation error: [{'n': 'segredo'}] is not of type 'string'"),
                         "esperava string, veio lista")
        self.assertEqual(cv.motivo_do_recusado("Input validation error: 'b' is a required property"),
                         "falta campo obrigatório")


class TestMedir(unittest.TestCase):
    def test_fatia_pela_origem(self):
        for ferramenta, f in (("draft_resposta", cv.F_BACEN), ("busca_hibrida", cv.F_SEIS), ("outra", cv.F_OUTRAS)):
            self.assertEqual(um(indexa(FALHA), f"r = {ferramenta}(1)\nx = r['a']")["fatia"], f)
        self.assertEqual(um(indexa(FALHA), "x = r['a']")["fatia"], cv.F_SEM)

    def test_motivo_e_ferramenta_da_mensagem(self):
        r = um(indexa(FALHA), "x = r['a']")
        self.assertEqual((r["classe"], r["nomeada"], r["motivo"]),
                         (cv.FALHOU, "draft_resposta", "grupo:assunto fora da lista"))

    def test_formas_de_atributo(self):
        self.assertEqual(um(atributo("[1, 2]", "keys"))["fatia"], cv.F_LISTA)
        self.assertEqual(um(atributo(FALHA))["fatia"], cv.F_ATRIBUTO)
        self.assertEqual(um(atributo('{"a": 1}'), "r = busca_hibrida(1)\nx = r.get('a')")["fatia"], cv.F_SEIS)

    def test_outras_formas_ficam_de_fora(self):
        t = pd.DataFrame([caso("at line 'x' due to: JSONDecodeError: Expecting value: line 1 column 1 (char 0)"),
                          caso("at line 'x' due to: InterpreterError: 'NoneType' object has no attribute 'get'")])
        self.assertEqual(len(cv.medir(t, str)), 0)


class TestVeredito(unittest.TestCase):
    def v(self, **n):
        nomes = {"erro": cv.FALHOU, "json": cv.JSON_OK, "incerto": cv.PARECE_ERRO}
        return cv.veredito(pd.DataFrame({"classe": [nomes[k] for k, q in n.items() for _ in range(q)]}))[0]

    def test_faixas(self):
        self.assertEqual(self.v(erro=70, json=30), "A FERRAMENTA FALHOU")
        self.assertEqual(self.v(erro=40, json=60), "MISTO")
        self.assertEqual(self.v(erro=39, json=61), "É TIPO DE RETORNO")

    def test_sem_resposta(self):
        self.assertEqual(self.v(erro=29), "SEM RESPOSTA")
        self.assertEqual(self.v(erro=60, json=25, incerto=15), "SEM RESPOSTA")


if __name__ == "__main__":
    unittest.main()
