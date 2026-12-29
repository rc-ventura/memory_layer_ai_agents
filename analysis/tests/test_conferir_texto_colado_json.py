"""O texto dentro do json.loads é cópia do que o agente viu? (conferir_texto_colado_json.py). Sintético."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import re
import unittest

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
PIPE = RAIZ / "analysis/2026-10-trace-law-flow-third/pipeline"
spec = spec_from_file_location("conferir_texto_colado_json", PIPE / "validacao/conferir_texto_colado_json.py")
ct = module_from_spec(spec)
spec.loader.exec_module(ct)

G = ("peticao", "ingestao")
VISTO = '{"fatos": "o autor comprou uma geladeira azul em março", "pedidos": "troca do produto e desconto no preço"}'
ERRO = "Code execution failed at line '{}' due to: JSONDecodeError: Expecting ',' delimiter: line 1 column 9 (char 8)"


def caso(code, linha, visto=VISTO, anterior=""):
    return {"exec_id": "e1", "role": "R", "err_msg": ERRO.format(linha), "code": code, "anterior": anterior, "visto": visto}


def um(*a, **k):
    return ct.medir(pd.DataFrame([caso(*a, **k)]), G).iloc[0]


class TestClassificar(unittest.TestCase):
    def test_copia_do_trecho_apesar_de_escape_e_acento(self):
        colado = VISTO.replace("ç", "\\u00e7").replace("geladeira azul", "geladeira\\nazul").replace('"', "'")
        self.assertEqual(ct.classificar(colado, "Execution logs:\n" + VISTO), ct.TRECHO)

    def test_copia_pelas_chaves(self):
        texto = '{"fatos": "resumo novo que ninguém imprimiu antes", "pedidos": "outra coisa bem diferente aqui"}'
        self.assertEqual(ct.classificar(texto, VISTO), ct.CHAVES)

    def test_curto_diferente_e_sem_saber(self):
        self.assertEqual(ct.classificar("", VISTO), ct.CURTO)
        self.assertEqual(ct.classificar("x" * 80, VISTO), ct.DIFERENTE)
        self.assertEqual(ct.classificar("x" * 80, ""), ct.SEM_SABER)
        self.assertEqual(ct.classificar(None, VISTO), ct.SEM_SABER)

    def test_padrao_igual_ao_do_pipeline(self):
        fonte = (PIPE / "base_pipeline.py").read_text(encoding="utf-8")
        achou = re.search(r"^PAR_CHAVE_TEXTO = re\.compile\(r(.+)\)", fonte, re.M)
        self.assertEqual(eval("r" + achou.group(1)), ct.PAR_CHAVE_TEXTO.pattern)


class TestMedir(unittest.TestCase):
    def test_literal_por_variavel(self):
        r = um(f"s = '''{VISTO}'''\nd = json.loads(s)", "d = json.loads(s)")
        self.assertEqual((r["origem"], r["classe"], r["motivo"]), (ct.TEXTO, ct.TRECHO, "Expecting ',' delimiter (no meio)"))

    def test_literal_do_passo_anterior_e_com_metodo(self):
        r = um("s = s.strip()\nd = json.loads(s)", "d = json.loads(s)", anterior=f"s = '''{VISTO}'''")
        self.assertEqual(r["classe"], ct.TRECHO)

    def test_valor_inicial_nao_e_copia(self):
        self.assertEqual(um("s = ''\nd = json.loads(s)", "d = json.loads(s)")["classe"], ct.CURTO)

    def test_outras_origens_sem_classe(self):
        for code, de in (("d = json.loads(peticao(1))", "retorno de uma das seis ferramentas"),
                         ("d = json.loads(outra(1))", "chamada de fora das seis"),
                         ("d = json.loads(velho)", "sem origem visível")):
            r = um(code, code)
            self.assertEqual((r["origem"], r["classe"]), (de, None))

    def test_so_json_entra(self):
        self.assertEqual(len(ct.medir(pd.DataFrame([caso("x", "x") | {"err_msg": "KeyError: 'a'"}]), G)), 0)


class TestHistorico(unittest.TestCase):
    def test_so_o_que_veio_antes_do_mesmo_papel(self):
        def p(ref, step, obs, err="", role="R"):
            return {"exec_id": "e1", "agente": 1, "role": role, "step": step, "step_ref": ref, "observations": obs, "err_msg": err}
        steps = pd.DataFrame([p("a", 2, "obs2", "erro2"), p("b", 5, "obs5", "erro5"), p("c", 9, "obs9"),
                              p("d", 1, "outro papel", role="X")])
        slots = {("b", -1): {"step": 4, "observations": "obs4"}, ("a", 1): {"step": 3, "observations": "obs3"},
                 ("b", 1): {"step": 6, "observations": "obs6"}}
        visto = ct.historico(["b"], steps, slots)["b"]
        for x in ("obs2", "erro2", "obs3", "obs4"):
            self.assertIn(x, visto)
        for x in ("obs5", "erro5", "obs6", "obs9", "outro papel"):
            self.assertNotIn(x, visto)


class TestVeredito(unittest.TestCase):
    def v(self, **n):
        classes = [c for nome, q in n.items() for c in [getattr(ct, nome)] * q]
        return ct.veredito(pd.DataFrame({"origem": ct.TEXTO, "classe": classes}))[0]

    def test_limites(self):
        self.assertEqual(self.v(TRECHO=40, CHAVES=30, DIFERENTE=30), "SÃO DA U_repr_colado")
        self.assertEqual(self.v(TRECHO=69, DIFERENTE=31), "MISTO")
        self.assertEqual(self.v(TRECHO=40, CURTO=60), "MISTO")
        self.assertEqual(self.v(TRECHO=39, CURTO=61), "NÃO SÃO DA U_repr_colado")
        self.assertEqual(self.v(TRECHO=60, SEM_SABER=20, CURTO=20), "SEM RESPOSTA")
        self.assertEqual(self.v(TRECHO=29), "SEM RESPOSTA")


if __name__ == "__main__":
    unittest.main()
