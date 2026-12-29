"""A cascata das ferramentas depois da lição "converta cada retorno" (analisar_cascata_tipo_retorno.py). Sintético."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import unittest

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
spec = spec_from_file_location(
    "analisar_cascata_tipo_retorno",
    RAIZ / "analysis/2026-10-trace-law-flow-third/pipeline/validacao/analisar_cascata_tipo_retorno.py")
ac = module_from_spec(spec)
spec.loader.exec_module(ac)

G = ("peticao", "ingestao")
FALHA = "Code execution failed at line '{}' due to: {}"
ACESSO = "TypeError: string indices must be integers, not 'str'"
LOADS = "JSONDecodeError: Expecting value: line 1 column 1 (char 0)"


def erro(linha, causa):
    return FALHA.format(linha, causa)


class TestCategoria(unittest.TestCase):
    def test_converte_todas(self):
        self.assertEqual(ac.categoria([], "r = peticao(n=1)\nd = json.loads(r)", G), ac.TODAS)
        self.assertEqual(ac.categoria([], "d = json.loads(peticao(n=1))", G), ac.TODAS)

    def test_converte_algumas(self):
        c = "a = peticao(n=1)\nb = ingestao(t=1)\nd = json.loads(a)"
        self.assertEqual(ac.categoria([], c, G), ac.ALGUMAS)

    def test_nao_converte(self):
        self.assertEqual(ac.categoria([], "r = peticao(n=1)\nprint(r)", G), ac.NENHUMA)

    def test_sem_ferramenta_do_grupo(self):
        self.assertEqual(ac.categoria([], "x = 1", G), ac.SEM_GRUPO)
        self.assertEqual(ac.categoria([], "r = outra(n=1)\nd = json.loads(r)", G), ac.SEM_GRUPO)

    def test_converte_o_que_veio_do_passo_anterior(self):
        self.assertEqual(ac.categoria(["r = peticao(n=1)"], "d = json.loads(r)", G), ac.TODAS)


class TestFamilia(unittest.TestCase):
    def f(self, causa, linha, anterior=(), seguinte=None, erro_antes=""):
        return ac.familia(erro(linha, causa), list(anterior), erro_antes, seguinte or linha, G)

    def test_conversao(self):
        self.assertEqual(self.f(ACESSO, "x = r['a']", ["r = peticao(n=1)"]), ac.F_TEXTO)
        self.assertEqual(self.f(LOADS, "d = json.loads(peticao(n=1))"), ac.F_LOADS)

    def test_origem_fora_do_grupo(self):
        self.assertEqual(self.f(ACESSO, "x = r['a']", ["r = outra(n=1)"]), ac.F_TEXTO_FORA)
        self.assertEqual(self.f(LOADS, "d = json.loads(outra(n=1))"), ac.F_LOADS_FORA)

    def test_json_indisponivel(self):
        self.assertEqual(self.f("InterpreterError: The variable `json` is not defined.", "d = json.loads(r)"),
                         ac.F_JSON)

    def test_outras_familias(self):
        self.assertEqual(self.f("KeyError: 'fatos'", "x = d['fatos']"), ac.F_CHAVE)
        self.assertEqual(self.f("TypeError: peticao() got an unexpected keyword argument 'x'", "peticao(x=1)"),
                         ac.F_ARGUMENTO)
        self.assertEqual(self.f("InterpreterError: The variable `y` is not defined.", "x = y"), ac.F_NOME)
        self.assertEqual(self.f("RecoverableToolError: Invalid structured content returned by tool peticao",
                                "peticao(n=1)"), ac.F_FERRAMENTA)
        self.assertEqual(self.f("ValueError: coisa estranha", "x = int('a')"), ac.F_OUTRO)

    def test_argumento_vem_antes_de_ferramenta(self):
        causa = "Error when executing tool peticao with arguments {}: TypeError: unexpected keyword argument 'x'"
        self.assertEqual(self.f(causa, "peticao(x=1)"), ac.F_ARGUMENTO)


class TestFerramentaDoErro(unittest.TestCase):
    def test_pela_mensagem(self):
        msg = "Error calling tool 'ingestao' with arguments {}: timeout"
        self.assertEqual(ac.ferramenta_do_erro(msg, [], "", "x = 1"), "ingestao")

    def test_pela_chamada_na_linha(self):
        msg = erro("r = peticao(n=1)", "ValueError: x")
        self.assertEqual(ac.ferramenta_do_erro(msg, [], "", "r = peticao(n=1)"), "peticao")

    def test_pelo_valor_vindo_de_outro_passo(self):
        msg = erro("x = r['a']", "KeyError: 'a'")
        self.assertEqual(ac.ferramenta_do_erro(msg, ["r = ingestao(t=1)"], "", "x = r['a']"), "ingestao")

    def test_sem_ferramenta_e_sem_linha(self):
        self.assertEqual(ac.ferramenta_do_erro(erro("x = 1 / 0", "ZeroDivisionError: x"), [], "", "x = 1 / 0"),
                         ac.SEM_FERRAMENTA)
        self.assertEqual(ac.ferramenta_do_erro("ValueError: x", [], "", "x = 1"), ac.SEM_LINHA)

    def test_na_linha_da_conversao(self):
        self.assertTrue(ac.na_linha_da_conversao(erro("d = json.loads(r)", LOADS)))
        self.assertFalse(ac.na_linha_da_conversao(erro("x = d['a']", "KeyError: 'a'")))


def linha_do_grupo(seguinte="", seguinte_err="", seguinte2_err="", tem=True):
    return {"exec_id": "e1", "role": "ContestacaoCivel", "err_msg": erro("x = r['a']", ACESSO),
            "code": "x = r['a']", "anterior": "r = peticao(n=1)", "seguinte_code": seguinte,
            "seguinte_err": seguinte_err, "seguinte2_err": seguinte2_err, "tem_seguinte": tem}


def medir(*linhas):
    return ac.medir(pd.DataFrame(linhas), G)


class TestMedir(unittest.TestCase):
    def test_so_o_grupo_entra(self):
        fora = linha_do_grupo() | {"err_msg": erro("x = r['a']", "KeyError: 'a'")}
        self.assertEqual(len(medir(linha_do_grupo(), fora)), 1)

    def test_converte_e_passa(self):
        r = medir(linha_do_grupo("r = peticao(n=1)\nd = json.loads(r)")).iloc[0]
        self.assertEqual((r["categoria"], r["erra"], r["familia"]), (ac.TODAS, False, None))

    def test_converte_e_tropeca_em_outra(self):
        seg = "a = json.loads(peticao(n=1))\nb = ingestao(t=1)\nx = b['k']"
        r = medir(linha_do_grupo(seg, erro("x = b['k']", ACESSO))).iloc[0]
        self.assertEqual((r["categoria"], r["erra"], r["familia"], r["ferramenta"]),
                         (ac.ALGUMAS, True, ac.F_TEXTO, "ingestao"))

    def test_erro_so_no_depois(self):
        r = medir(linha_do_grupo("d = json.loads(peticao(n=1))", "", "KeyError: 'a'")).iloc[0]
        self.assertEqual((r["erra"], r["erra_em_2"]), (False, True))

    def test_sem_passo_seguinte(self):
        r = medir(linha_do_grupo(tem=False)).iloc[0]
        self.assertEqual((r["tem_seguinte"], r["categoria"], r["familia"]), (False, None, None))


LER = "def ler(x):\n    s = x.strip()\n    return json.loads(s)\n"


class TestFuncoesAuxiliares(unittest.TestCase):
    def test_funcao_que_converte_o_parametro(self):
        seg = LER + "d = ler(peticao(n=1))"
        dados = pd.DataFrame([linha_do_grupo(seg)])
        self.assertEqual(ac.medir(dados, G).iloc[0]["categoria"], ac.TODAS)
        self.assertEqual(ac.medir(dados, G, seguir=False).iloc[0]["categoria"], ac.NENHUMA)

    def test_falha_dentro_da_funcao(self):
        r = medir(linha_do_grupo(LER + "d = ler(x=peticao(n=1))", erro("d = ler(x=peticao(n=1))", LOADS))).iloc[0]
        self.assertEqual((r["categoria"], r["familia"]), (ac.TODAS, ac.F_LOADS))

    def test_funcao_que_recebe_ou_chama_a_ferramenta(self):
        recebe = "def usar(f, n):\n    r = f(n)\n    return json.loads(r)\nd = usar(peticao, 1)"
        chama = "def pegar():\n    return json.loads(peticao(n=1))\nd = pegar()"
        for seg in (recebe, chama):
            linha = seg.splitlines()[-1]
            self.assertEqual(medir(linha_do_grupo(seg, erro(linha, LOADS))).iloc[0]["familia"], ac.F_LOADS)

    def test_funcao_que_nao_converte(self):
        seg = "def limpar(x):\n    return x.strip()\nd = limpar(peticao(n=1))"
        self.assertEqual(medir(linha_do_grupo(seg)).iloc[0]["categoria"], ac.NENHUMA)

    def test_sem_auxiliar_nada_muda(self):
        self.assertEqual(ac.seguir_auxiliares(["x  =  1"], "m", G), (["x  =  1"], "m"))

    def test_motivo_sem_origem(self):
        def m(linha):
            return medir(linha_do_grupo(linha, erro(linha, LOADS))).iloc[0]["motivo"]
        self.assertEqual(m("d = json.loads(velho)"), "(sem atribuição nos dois passos)")
        self.assertEqual(m("d = json.loads(outra(n=1))"), "chamada de fora do grupo")
        self.assertEqual(m("d = desconhecida(n=1)"), "a linha não tem json.loads")


def serie(**colunas):
    n = len(next(iter(colunas.values())))
    base = {"exec_id": list(range(n)), "tem_seguinte": [True] * n, "categoria": [None] * n, "erra": [False] * n,
            "erra_em_2": [False] * n, "familia": [None] * n, "ferramenta": [None] * n,
            "na_linha_da_conversao": [False] * n, "classe": [None] * n, "motivo": [None] * n, "role": ["R"] * n}
    return pd.DataFrame(base | colunas)


class TestVereditos(unittest.TestCase):
    def a(self, n, erros):
        return ac.veredito_a(serie(categoria=[ac.TODAS] * n, erra=[i < erros for i in range(n)]))[0]

    def test_a_pelos_limites(self):
        self.assertEqual(self.a(40, 10), "BASTA")            # 75% sem erro
        self.assertEqual(self.a(40, 11), "PARCIAL")          # 72,5%
        self.assertEqual(self.a(40, 20), "PARCIAL")          # 50%
        self.assertEqual(self.a(40, 21), "INSUFICIENTE")     # 47,5%
        self.assertEqual(self.a(29, 0), "SEM RESPOSTA")      # abaixo do mínimo

    def b(self, conversao, outras):
        familias = [ac.F_TEXTO] * conversao + [ac.F_CHAVE] * outras
        return ac.veredito_b(serie(familia=familias))[0]

    def test_b_pelos_limites(self):
        self.assertEqual(self.b(70, 30), "UMA LIÇÃO GERAL SERVE")
        self.assertEqual(self.b(69, 31), "LIÇÃO GERAL MAIS NOTAS POR FERRAMENTA")
        self.assertEqual(self.b(40, 60), "LIÇÃO GERAL MAIS NOTAS POR FERRAMENTA")
        self.assertEqual(self.b(39, 61), "OUTRA NATUREZA: LIÇÕES POR FERRAMENTA")
        self.assertEqual(self.b(10, 10), "SEM RESPOSTA")

    def test_b_nao_conta_texto_de_fora_do_grupo(self):
        familias = [ac.F_TEXTO_FORA] * 65 + [ac.F_LOADS] * 35
        self.assertEqual(ac.veredito_b(serie(familia=familias))[0], "OUTRA NATUREZA: LIÇÕES POR FERRAMENTA")

    def c(self, nomes):
        return ac.veredito_c(serie(familia=[ac.F_CHAVE] * len(nomes), ferramenta=nomes))[0]

    def test_c_concentra_em_duas(self):
        self.assertEqual(self.c(["a"] * 20 + ["b"] * 10 + ["c"] * 5 + ["d"] * 5 + ["e"] * 5 + ["f"] * 5), "CONCENTRAM")
        self.assertEqual(self.c(["a"] * 10 + ["b"] * 9 + ["c"] * 8 + ["d"] * 8 + ["e"] * 8 + ["f"] * 7), "ESPALHADOS")

    def test_c_ferramenta_desconhecida_nao_concentra(self):
        self.assertEqual(self.c([ac.SEM_FERRAMENTA] * 40 + ["a"] * 10), "ESPALHADOS")

    def test_c_so_olha_o_que_nao_e_conversao(self):
        F = serie(familia=[ac.F_TEXTO] * 100 + [ac.F_CHAVE] * 10, ferramenta=["a"] * 100 + ["b"] * 10)
        self.assertEqual(ac.veredito_c(F)[0], "SEM RESPOSTA")


class TestTabelas(unittest.TestCase):
    def test_imprime_sem_quebrar(self):
        F = serie(categoria=[ac.TODAS, ac.NENHUMA, ac.TODAS], erra=[True, False, False], erra_em_2=[True, False, True],
                  familia=[ac.F_CHAVE, None, None], ferramenta=["a", None, None], classe=["KeyError", None, None])
        self.assertIn(ac.TODAS, ac.tabela_a(F))
        self.assertIn(ac.F_CHAVE, ac.tabela_b(F))
        self.assertIn("a", ac.tabela_c(F))
        self.assertEqual(ac.classes_do_outro(F), "(nenhuma)")
        self.assertEqual(ac.tabela_d(F), "(nenhum)")
        D = serie(categoria=[ac.TODAS], familia=[ac.F_LOADS_FORA], motivo=["a linha não se lê"])
        self.assertIn("a linha não se lê", ac.tabela_d(D))


if __name__ == "__main__":
    unittest.main()
