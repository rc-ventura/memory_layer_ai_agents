"""O que veio no lugar do JSON (classificar_retorno_nao_json.py). Sintético."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import unittest

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
spec = spec_from_file_location(
    "classificar_retorno_nao_json",
    RAIZ / "analysis/2026-10-trace-law-flow-third/pipeline/validacao/classificar_retorno_nao_json.py")
cr = module_from_spec(spec)
spec.loader.exec_module(cr)

G = ("peticao",)
ERRO = "Code execution failed at line '{}' due to: JSONDecodeError: {}: line 1 column 1 (char {})"
LINHA = "d = json.loads(peticao(n=1))"


def obs(texto):
    return f"Execution logs:\n{texto}\nLast output from code snippet:\nNone"


def falha(observacoes, seguinte="", seguinte_err=None, motivo="Expecting value", char=0, linha=LINHA):
    return {"exec_id": "e1", "err_msg": ERRO.format(linha, motivo, char), "code": linha, "anterior": "",
            "observations": observacoes, "seguinte_code": seguinte, "seguinte_err": seguinte_err}


def tabela(*linhas):
    return cr.medir(pd.DataFrame(linhas), G)


class TestClassificar(unittest.TestCase):
    def test_como_comeca_o_impresso(self):
        self.assertEqual(cr.primeira(""), cr.SEM_PRINT)
        self.assertEqual(cr.primeira("", tem_print=True), cr.LOG_VAZIO)
        self.assertEqual(cr.primeira("```json\n{}"), cr.MARKDOWN)
        self.assertEqual(cr.primeira('{"a": 1}'), cr.JSON)
        self.assertEqual(cr.primeira("Não foi possível"), cr.LETRA)
        self.assertEqual(cr.primeira("--- x"), cr.OUTRO)

    def test_impresso_so_o_log(self):
        self.assertEqual(cr.impresso(obs("oi")), "oi")
        self.assertEqual(cr.impresso(None), "")
        self.assertEqual(cr.impresso("Last output from code snippet:\nx"), "")

    def test_print_vazio_nao_e_o_mesmo_que_nao_olhar(self):
        com = "print(r)\n" + LINHA
        self.assertEqual(tabela(falha(obs(""), linha=LINHA) | {"code": com}).primeira[0], cr.LOG_VAZIO)
        self.assertEqual(tabela(falha(obs(""))).primeira[0], cr.SEM_PRINT)
        depois = LINHA + "\nprint(d)"        # print depois da linha que falhou não rodou
        self.assertEqual(tabela(falha(obs(""), linha=LINHA) | {"code": depois}).primeira[0], cr.SEM_PRINT)

    def test_so_retorno_direto_entra(self):
        campo = "x = json.loads(peticao(n=1)['a'])"
        self.assertEqual(len(tabela(falha(None, linha=campo), falha(None))), 1)

    def test_sinais_e_passo_seguinte(self):
        F = tabela(falha(obs("```json\n{}\n```"), seguinte="x = r.strip('```')\npeticao(n=1)", seguinte_err="E"))
        r = F.iloc[0]
        self.assertEqual((r.primeira, r["cerca em algum ponto"], r["palavra de erro"]), (cr.MARKDOWN, True, False))
        self.assertTrue(r["seguinte trata a cerca"] and r["seguinte chama a ferramenta de novo"]
                        and r["seguinte também erra"])
        self.assertFalse(r["seguinte chama de novo e não erra"])
        self.assertFalse(r["seguinte usa outro decodificador"])

    def test_leitura_pelos_limites(self):
        bloco = [falha(obs("```json\n{}")) for _ in range(8)] + [falha(obs("Erro ao ler"))] * 2 + [falha(None)] * 2
        self.assertIn("BLOCO MARKDOWN", cr.leitura(tabela(*bloco)))
        texto = [falha(obs("Erro ao ler")) for _ in range(8)] + [falha(obs('{"a": 1}'))] * 2
        self.assertIn("TEXTO COMUM", cr.leitura(tabela(*texto)))
        misto = [falha(obs("Erro")) for _ in range(5)] + [falha(obs("```json")) for _ in range(5)]
        self.assertIn("MISTO", cr.leitura(tabela(*misto)))
        pouco = [falha(obs("Erro"))] + [falha(None) for _ in range(9)]
        self.assertIn("SEM RESPOSTA", cr.leitura(tabela(*pouco)))

    def test_extra_data_nao_entra_na_leitura(self):
        F = tabela(falha(obs("Erro"), motivo="Extra data", char=9), falha(obs("```x")))
        self.assertIn("BLOCO MARKDOWN", cr.leitura(F))
        self.assertIn("1 de 1", cr.leitura(F))


if __name__ == "__main__":
    unittest.main()
