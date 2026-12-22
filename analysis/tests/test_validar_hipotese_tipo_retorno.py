"""Os quatro itens da hipótese de `U_tipo_retorno` (validar_hipotese_tipo_retorno.py). Sintético."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import unittest

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
spec = spec_from_file_location(
    "validar_hipotese_tipo_retorno",
    RAIZ / "analysis/2026-10-trace-law-flow-third/pipeline/validacao/validar_hipotese_tipo_retorno.py")
vh = module_from_spec(spec)
spec.loader.exec_module(vh)

G = ("peticao", "ingestao")
INDICE = "Code execution failed at line '{}' due to: TypeError: string indices must be integers, not 'str'"
JSON = "Code execution failed at line '{}' due to: JSONDecodeError: Expecting value: line 1 column 1 (char 0)"


def linha(code, err, anterior="", seguinte_code="", seguinte_err="", role="ontestacaoCivel"):
    return {"role": role, "err_msg": err, "code": code, "anterior": anterior, "seguinte_code": seguinte_code,
            "seguinte_err": seguinte_err}


class TestHipotese(unittest.TestCase):
    def setUp(self):
        self.t = pd.DataFrame([
            # chamou e acessou no mesmo passo; no seguinte conserta a petição e tropeça na ingestão
            linha("r = peticao(n=1)\nr['x']", INDICE.format("r['x']"),
                  seguinte_code="d = json.loads(r)\ni = ingestao(t=1)\ni['y']", seguinte_err=INDICE.format("i['y']")),
            # o valor veio do passo anterior
            linha("r['x']", INDICE.format("r['x']"), anterior="r = peticao(n=1)", role="Outro"),
            linha("d = json.loads(ingestao(t=1))", JSON.format("d = json.loads(ingestao(t=1))")),
            linha("d = json.loads(z)", JSON.format("d = json.loads(z)")),
            linha("d = json.loads(buscar())", JSON.format("d = json.loads(buscar())")),
        ])

    def test_contagens(self):
        m = vh.medir(self.t, G)
        self.assertEqual((m["tamanho"], m["no_passo"]), (2, 1))
        self.assertEqual(dict(m["loads"]), {"ingestao": 1, vh.SEM_ORIGEM: 1, "fora do grupo": 1})
        self.assertEqual(dict(m["seguinte"]), {"outra das seis": 1})

    def test_vereditos_pelos_limites(self):
        v = {item[0]: veredito for item, veredito, _ in vh.vereditos(vh.medir(self.t, G), G)}
        self.assertEqual(v, {"1": "falha", "2": "falha", "3": "falha", "4": "confirma"})

    def test_item_1_sem_resposta_quando_o_sem_origem_pode_estourar(self):
        m = {"tamanho": 100, "no_passo": 100, "papeis": vh.Counter({"ontestacaoCivel": 100}),
             "loads": vh.Counter({"peticao": 3, vh.SEM_ORIGEM: 4}), "seguinte": vh.Counter()}
        v = {item[0]: veredito for item, veredito, _ in vh.vereditos(m, G)}
        self.assertEqual(v, {"1": "sem resposta", "2": "confirma", "3": "confirma", "4": "sem resposta"})


if __name__ == "__main__":
    unittest.main()
