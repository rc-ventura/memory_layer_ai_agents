"""Por que o `json.loads` falhou em valor das ferramentas do grupo (detalhar_falhas_json_tipo_retorno.py). Sintético."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import unittest

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
spec = spec_from_file_location(
    "detalhar_falhas_json_tipo_retorno",
    RAIZ / "analysis/2026-10-trace-law-flow-third/pipeline/validacao/detalhar_falhas_json_tipo_retorno.py")
dj = module_from_spec(spec)
spec.loader.exec_module(dj)

G = ("peticao",)
ERRO = "Code execution failed at line '{}' due to: JSONDecodeError: {}: line 1 column 1 (char {})"


def um(code, linha, anterior="", motivo="Expecting value", char=0):
    F = dj.medir(pd.DataFrame([{"exec_id": "e1", "err_msg": ERRO.format(linha, motivo, char), "code": code,
                                "anterior": anterior}]), G)
    return [tuple(x) for x in F[["ferramenta", "como_chegou", "chave", "motivo"]].itertuples(index=False)]


class TestDetalhar(unittest.TestCase):
    def test_retorno_direto(self):
        self.assertEqual(um("d = json.loads(peticao(n=1))", "d = json.loads(peticao(n=1))"),
                         [("peticao", "retorno direto", "—", "Expecting value (no 1o caractere)")])

    def test_campo_do_retorno_ja_convertido(self):
        linha = "x = json.loads(d['textos_filtered'])"
        self.assertEqual(um(linha, linha, anterior="d = json.loads(peticao(n=1))"),
                         [("peticao", "convertido > campo ou item", "textos_filtered",
                           "Expecting value (no 1o caractere)")])

    def test_chave_fora_do_contrato_nao_aparece(self):
        linha = "x = json.loads(d.get('Fulano de Tal'))"
        self.assertEqual(um(linha, linha, anterior="d = peticao(n=1)", motivo="Extra data", char=7)[0][1:],
                         ("campo ou item", "(outra chave)", "Extra data (no meio)"))

    def test_fora_do_grupo_nao_entra(self):
        self.assertEqual(um("d = json.loads(outra())", "d = json.loads(outra())"), [])


if __name__ == "__main__":
    unittest.main()
