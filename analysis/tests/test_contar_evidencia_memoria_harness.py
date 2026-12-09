"""A evidência de memória × harness do grupo "promete texto JSON" (contar_evidencia_memoria_harness.py). Sintético."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import unittest

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
spec = spec_from_file_location(
    "contar_evidencia_memoria_harness",
    RAIZ / "analysis/2026-10-trace-law-flow-third/pipeline/validacao/contar_evidencia_memoria_harness.py")
ev = module_from_spec(spec)
spec.loader.exec_module(ev)

G = ("peticao", "ingestao")
INDICE = "Code execution failed at line '{}' due to: TypeError: string indices must be integers, not 'str'"
PROMPT = """def get_peticao_inicial_from_pasta(n: string) -> object:
    \"\"\"x

    Returns:
        str: JSON string.
    \"\"\"
You can use imports in your code, but only from the following list of modules: ['re', 'time']
"""


class TestEvidencia(unittest.TestCase):
    def test_do_grupo_so_se_todas_as_origens_forem_do_grupo(self):
        antes = ["a = peticao(n=1)\nb = ingestao(t=2)\nc = outra()"]
        self.assertTrue(ev.do_grupo(antes, "f(a['x'], b['y'])", INDICE.format("f(a['x'], b['y'])"), G))
        self.assertFalse(ev.do_grupo(antes, "f(a['x'], c['y'])", INDICE.format("f(a['x'], c['y'])"), G))
        self.assertFalse(ev.do_grupo(antes, "a['x']", "KeyError: 'x'", G))

    def test_por_versao_do_prompt(self):
        def passo(e, idx, code, err="", prompt=PROMPT, mes="2026-07"):
            return {"exec_id": e, "agente": 1, "role": "ontestacaoCivel", "idx": idx, "mes": mes, "code": code,
                    "err_msg": err, "sysprompt": prompt}
        S = pd.DataFrame([
            passo("e1", 0, "r = peticao(n=1)"), passo("e1", 1, "r['x']", INDICE.format("r['x']")),
            passo("e2", 0, "import json\nr = json.loads(peticao(n=1))\nr['x']"),
            passo("e3", 0, "x = 1", prompt=PROMPT.replace("'time'", "'json'") + "use json.loads", mes="2026-08"),
        ])
        R = ev.resumo_versoes(ev.por_versao(S, G, "ontestacao"))
        self.assertEqual(list(R.execs), [2, 1])
        self.assertEqual((R.chamaram.iloc[0], R.com_erro.iloc[0], R.converteram.iloc[0]), (2, 1, 1))
        self.assertEqual(list(R.json_lista), ["nao", "sim"])
        self.assertEqual(list(R["loads"]), [0, 1])
        self.assertEqual(R["returns"].iloc[0], "str")

    def test_contexto_e_passo_seguinte(self):
        t = pd.DataFrame([{
            "exec_id": "e1", "mes": "2026-07", "err_msg": INDICE.format("r['x']"), "code": "r = peticao(n=1)\nr['x']",
            "anterior": float("nan"), "seguinte_code": "r = json.loads(r)", "tem_seguinte": True,
            "seguinte_err": "InterpreterError: The variable `json` is not defined."}])
        C = ev.contexto(t, G, lambda m: "outro")
        linha = C.iloc[0]
        self.assertTrue(linha.chamou_no_proprio_passo)
        self.assertFalse(linha.ja_importava_json)
        self.assertTrue(linha.seguinte_converte and linha.seguinte_com_erro)
        self.assertEqual(linha.tipo_do_erro_seguinte, "json usado sem import")


if __name__ == "__main__":
    unittest.main()
