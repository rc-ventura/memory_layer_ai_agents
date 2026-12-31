"""O prompt e a tarefa induzem a recusa da ferramenta? (evidencia_harness_falha_como_texto.py). Sintético."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import unittest

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
PIPE = RAIZ / "analysis/2026-10-trace-law-flow-third/pipeline"
spec = spec_from_file_location("evidencia_harness_falha_como_texto", PIPE / "validacao/evidencia_harness_falha_como_texto.py")
eh = module_from_spec(spec)
spec.loader.exec_module(eh)

PROMPT = '''
def busca(id: string, doc: string) -> object:
    """Busca.

    Args:
        id: codigo. Se não for usar mande como None.
        doc: Referencia no formato {"hash": ""}
    Args:
        id: see tool description
    """
def redige(assunto: string, informacoes_evidencias: object) -> object:
    """Redige.

    Args:
        assunto: Assunto.
        evidencias: Lista das evidencias, no formato [{"hash": ""}]
    """
def certa(docs: array, nome: string) -> object:
    """Certa.

    Args:
        docs: Lista de docs, no formato [{"hash": ""}]
        nome: O nome.
    """
'''
ASSUNTO = "Error calling tool 'redige': Assunto não previsto, apenas ['dcr-juros', 'dcr-negociar']"


def erro(v):
    return f"Code execution failed at line 'x = r['a']' due to: InterpreterError: Could not index {v} with 'a': TypeError: string indices"


def medir(passos, usuario=""):
    return eh.medir([("e1", "R", "2026-03", PROMPT, usuario, passos)])


class TestContradicoes(unittest.TestCase):
    def test_pares(self):
        self.assertEqual(eh.contradicoes(PROMPT, "busca"), {("string", "None"), ("string", "dicionário")})
        self.assertEqual(eh.contradicoes(PROMPT, "redige"), {("object", "lista")})
        self.assertEqual(eh.contradicoes(PROMPT, "certa"), set())
        self.assertEqual(eh.contradicoes(PROMPT, "ausente"), set())


class TestOrigem(unittest.TestCase):
    def origem(self, code, frase, usuario=""):
        return medir([(code, "", frase)], usuario).iloc[0]["origem"]

    def test_assunto_do_usuario_ou_do_agente(self):
        code = "r = redige(assunto='DCR')\nprint(r)"
        self.assertEqual(self.origem(code, ASSUNTO, "responda no assunto DCR"), eh.USUARIO)
        self.assertEqual(self.origem(code, ASSUNTO, "use dcr-DCR"), eh.AGENTE)
        self.assertEqual(self.origem("r = redige(assunto=f())", ASSUNTO), eh.SEM_LER)

    def test_validacao(self):
        for code, frase, esperado in (("busca(id=None)", "None is not of type 'string'", eh.CONTRATO),
                                      ("certa(nome=None)", "None is not of type 'string'", eh.AGENTE),
                                      ("redige(x)", "[{'a': 1}] is not of type 'object'", eh.CONTRATO),
                                      ("busca()", "'id' is a required property", eh.SEM_LER)):
            self.assertEqual(self.origem(code, "Input validation error: " + frase), esperado, code)

    def test_plano_do_agente_nao_e_do_usuario(self):
        m = [{"role": "system", "content": "DCR"}, {"role": "user", "content": [{"text": "tarefa"}]},
             {"role": "assistant", "content": [{"text": "assunto DCR"}]}]
        self.assertEqual(eh.texto_do_usuario(m), "tarefa")


class TestPassos(unittest.TestCase):
    def test_quebrou_ou_so_imprimiu(self):
        F = medir([("r = redige()\nx = r['a']", erro(ASSUNTO), ""), ("print(redige())", "", ASSUNTO), ("x = 1", "", "ok")])
        self.assertEqual(list(F["abriu_a_frase"]), [True, False])
        self.assertTrue(F.iloc[0]["no_mesmo_passo"])

    def test_frase_na_linha_do_codigo_nao_conta(self):
        self.assertIsNone(eh.falha("failed at line 'Error calling tool 'f': x' due to: KeyError: 1", ""))

    def test_veredito(self):
        def v(induz, agente):
            return eh.veredito(pd.DataFrame({"origem": [eh.USUARIO] * induz + [eh.AGENTE] * agente}))[0]
        self.assertEqual((v(7, 3), v(4, 6), v(3, 7), v(9, 0)), ("INDUZIDO", "MISTO", "DO AGENTE", "POUCOS CASOS"))


if __name__ == "__main__":
    unittest.main()
