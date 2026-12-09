"""De qual ferramenta veio o texto que o agente tratou como dicionário, na base 3 (contar_origem_texto_como_dict.py).
Sintético."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import unittest

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
spec = spec_from_file_location(
    "contar_origem_texto_como_dict",
    RAIZ / "analysis/2026-10-trace-law-flow-third/pipeline/validacao/contar_origem_texto_como_dict.py")
co = module_from_spec(spec)
spec.loader.exec_module(co)

INDICE = "Code execution failed at line '{}' due to: TypeError: string indices must be integers, not 'str'"
METODO = "Code execution failed at line '{}' due to: InterpreterError: Object {} has no attribute {}"


def um(code, err, anterior=""):
    E = co.medir(pd.DataFrame([{"exec_id": "e1", "role": "P", "err_msg": err, "code": code, "anterior": anterior}]))
    return [tuple(x) for x in E[["forma", "origem", "como_chegou"]].itertuples(index=False)]


class TestOrigem(unittest.TestCase):
    def test_retorno_direto_do_passo_anterior(self):
        self.assertEqual(um("print(r['nome'])", INDICE.format("print(r['nome'])"), "r = buscar(chave='a')"),
                         [("indexado por chave", "buscar", "retorno direto")])

    def test_campo_do_retorno_em_mais_de_um_nivel(self):
        linha = "v = d['a']['b']"
        self.assertEqual(um(f"d = r['doc']\n{linha}", INDICE.format(linha), "r = listar(x='a')"),
                         [("indexado por chave", "listar", "mais de um nível")])

    def test_metodo_num_texto_que_parece_dict_e_item_de_laco(self):
        linha = "for item in r:\n    item.get('x')"
        self.assertEqual(um(f"r = listar(x='a')\n{linha}", METODO.format(linha, '{"x": 1}', "get")),
                         [(".get", "listar", "campo ou item")])

    def test_atribuicao_depois_da_linha_que_falhou_nao_conta(self):
        self.assertEqual(um("r = buscar(x=1)\nr['a']\nr = listar(x='b')", INDICE.format("r['a']"))[0][1], "buscar")

    def test_o_que_nao_e_ferramenta(self):
        for code in ["from m import f\nr = f(1)\nr['a']", "def f(x):\n    return x\nr = f(1)\nr['a']",
                     "r = sorted([1])\nr['a']"]:
            self.assertEqual(um(code, INDICE.format("r['a']"))[0][1], "(outra função)", code)
        self.assertEqual(um("t = 'abc'\nt['a']", INDICE.format("t['a']"))[0][1], "(texto escrito pelo agente)")

    def test_sem_origem(self):
        self.assertEqual(um("z['a']", INDICE.format("z['a']"), "x = 1")[0][1], co.SEM_ATRIBUICAO[0])
        self.assertEqual(um("z['a']", INDICE.format("z['a']"), float("nan"))[0][1], "(o passo anterior não veio)")

    def test_duas_origens_na_mesma_linha_sao_nomeadas(self):
        linha = "f(a['x'], b['y'])"
        self.assertEqual(um(linha, INDICE.format(linha), "b = listar()\na = buscar()")[0][1], "mais de uma: buscar + listar")

    def test_o_que_nao_entra(self):
        # método num objeto que parece lista, e método que o texto teria: não são texto tratado como dicionário
        self.assertEqual(um("a.get('x')", METODO.format("a.get(1)", "[1]", "get")), [])
        self.assertEqual(um("a.split()", METODO.format("a.split()", "{1: 2}", "split")), [])


if __name__ == "__main__":
    unittest.main()
