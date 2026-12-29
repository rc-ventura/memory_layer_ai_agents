"""Produção x agente espelho (pocs/experimento-degrau-4/entradas/validar_espelho.py). Sintético."""
from contextlib import redirect_stderr, redirect_stdout
from importlib.util import module_from_spec, spec_from_file_location
import io
import json
from pathlib import Path
import tempfile
import unittest

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
spec = spec_from_file_location("validar_espelho", RAIZ / "pocs/experimento-degrau-4/entradas/validar_espelho.py")
ve = module_from_spec(spec)
spec.loader.exec_module(ve)


def tarefa(pergunta, dominios=("trabalhista",)):
    tab = "| nomeDominioIngestao | descricaoDominio |\n|:---|:---|\n" + "\n".join(f"| {d} | x |" for d in dominios)
    return (f"Regras\n- **User request:** `{pergunta}`\n- **Allowed domains:** `{tab}`\n\n"
            f"If not in `{tab}`, stop.\n")


def acao(code, obs="", erro=None, final=False):
    return {"__class__": "ActionStep", "code_action": code, "observations": obs, "is_final_answer": final,
            "error": {"message": erro} if erro else None, "token_usage": {"total_tokens": 10},
            "model_input_messages": [{"role": "system", "content": "def run_query(query: string)\ndef get_schema(x)"}],
            "model_output_message": {"raw": {"model": "m1"}}}


CONSULTA = 'from a.b import c\nr = run_query(query="""SELECT * FROM "db_x"."tb_1" t JOIN db_y.tb_2 u ON 1=1""")'


def trace(*execs, papel="JoogleAnalytics"):
    return pd.DataFrame([{"cod_idef_exeo": f"e{i}", "dat_hor_inio_exeo": "2026-08-01", "cod_idef_stat_exeo_aget": "3",
                          "txt_etap_memo": json.dumps({papel: passos})} for i, passos in enumerate(execs)])


def t(p, d=("trabalhista",)):
    return {"__class__": "TaskStep", "task": tarefa(p, d)}


class TestPerfil(unittest.TestCase):
    def test_tarefa(self):
        p, d, m1 = ve.ler_tarefa(tarefa("Quantos `casos`?\nem 2020", ("civel", "trabalhista")))
        self.assertEqual((p, d), ("Quantos `casos`?\nem 2020", ["civel", "trabalhista"]))
        self.assertEqual(m1, ve.ler_tarefa(tarefa("outra", ("seguros",)))[2])   # o modelo ignora pergunta e domínios

    def test_tarefa_em_outro_formato(self):
        self.assertEqual(ve.ler_tarefa("texto livre")[:2], (None, []))

    def test_tabelas_so_do_sql(self):
        self.assertEqual(ve.ler_codigo(CONSULTA, {"run_query"}), (["run_query"], {"db_x.tb_1", "db_y.tb_2"}))
        quebrado = CONSULTA + "\nif:"
        self.assertEqual(ve.ler_codigo(quebrado, {"run_query"}), (["run_query"], {"db_x.tb_1", "db_y.tb_2"}))

    def test_coluna_inexistente_nao_e_acesso_negado(self):
        coluna = "Query falhou: COLUMN_NOT_FOUND: Column 'a' cannot be resolved or requester is not authorized to access requested resources"
        negado = "Query falhou: Insufficient permissions to execute the query"
        r = ve.perfil(tarefa("x"), [acao(CONSULTA, coluna), acao(CONSULTA, negado)])
        self.assertEqual((r["consultas_com_falha"], r["acesso_negado"]), (2, 1))

    def test_fluxo_e_erros(self):
        self.assertEqual(ve.perfil(tarefa("x"), [acao("final_answer('sem acesso')")])["fluxo"], "não consultou")
        self.assertEqual(ve.perfil(tarefa("x"), [acao("get_schema(x=1)")])["fluxo"], "só procurou a base")
        r = ve.perfil(tarefa("x"), [acao(CONSULTA, erro="The variable `pd` is not defined.")])
        self.assertEqual((r["fluxo"], r["erro_pandas"], r["erro_json"], r["modelos"]), ("consultou", True, False, ["m1"]))

    def test_cada_tarefa_e_uma_chamada(self):
        linhas, _, _ = ve.chamadas_do_papel(trace([t("a"), acao(CONSULTA), t("b"), acao("x=1")]), "JoogleAnalytics")
        self.assertEqual([(l["chamada"], l["pergunta"], l["passos"]) for l in linhas], [(1, "a", 1), (2, "b", 1)])


class TestComparar(unittest.TestCase):
    def setUp(self):
        self.prod = ve.chamadas_do_papel(trace([t("@JoogleAnalytics Quantos?"), acao(CONSULTA)],
                                               [t("outra"), acao("x=1")]), "JoogleAnalytics")[0]
        self.esp = ve.chamadas_do_papel(trace([t("@Espelho  quantos?", ("civel",)), acao(CONSULTA)],
                                              [t("quantos?"), acao("final_answer('sem acesso')")], papel="E"), "E")[0]

    def test_junta_pela_pergunta(self):
        linhas, sobra = ve.comparar(self.prod, self.esp, ["civel"], {"db_x"})
        l = linhas[0]
        self.assertEqual((l["n_espelho"], l["mesmo_fluxo"], l["mesmas_tabelas"], l["acesso"]), (2, 1, 1, "a conferir"))
        self.assertEqual((l["mesmas_chamadas"], l["so_producao"], l["chamadas_espelho"]), (1, [], ["final_answer", "run_query"]))
        self.assertEqual((l["mesma_tarefa"], l["mesmos_dominios"], sobra), (True, False, 0))
        self.assertEqual((linhas[1]["n_espelho"], linhas[1]["acesso"]), (0, "indefinida"))

    def test_situacao(self):
        meus = ["civel", "analytics", "civelingestao", "teste_dimensoes", "cobranca"]
        self.assertEqual(ve.situacao({"db.tb_base_civel"}, meus), "liberada")
        self.assertEqual(ve.situacao({"db.tb_base_civel", "db.tb_base_trabalhista"}, meus), "sem acesso")
        self.assertEqual(ve.situacao({"db.tb_base_civel", "db.tb_1"}, meus), "a conferir")
        self.assertEqual(ve.situacao({"db.tb_1"}, meus, {"db"}), "liberada")
        self.assertEqual(ve.situacao(set(), meus), "indefinida")

    def test_consulta_vazia(self):
        r = ve.perfil(tarefa("x"), [acao(CONSULTA, "Empty DataFrame\nColumns: []"), acao(CONSULTA, "RAW_RESULT: []"),
                                    acao(CONSULTA, "[]"), acao(CONSULTA, "a\n0 1"), acao("print([])", "[]")])
        self.assertEqual((r["consultas"], r["consultas_vazias"]), (4, 3))


class TestComandos(unittest.TestCase):
    def test_ponta_a_ponta_sem_texto_na_tela(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            trace([t("segredo do cliente"), acao(CONSULTA)]).to_csv(d / "t.csv", index=False)
            (d / "lib.txt").write_text("# minhas\ndb_x\ndb_y.tb_2\n", encoding="utf-8")
            tela = io.StringIO()
            with redirect_stdout(tela):
                ve.main(["extrair", "--trace", str(d), str(d / "t.csv"), "--saida", str(d / "p.jsonl")])
                ve.main(["comparar", "--producao", str(d / "p.jsonl"), "--espelho", str(d / "p.jsonl"),
                         "--dominios", "civel", "--tabelas-liberadas", str(d / "lib.txt")])
                ve.main(["acesso", "--producao", str(d / "p.jsonl"), "--dominios", "civel",
                         "--tabelas-liberadas", str(d / "lib.txt"), "--saida", str(d / "ok.jsonl")])
            self.assertNotIn("segredo", tela.getvalue())
            self.assertIn("repetidas de outro arquivo: 1", tela.getvalue())
            self.assertEqual([l["pergunta"] for l in ve.ler_jsonl(d / "ok.jsonl")], ["segredo do cliente"])

    def test_recusa_gravar_no_repositorio(self):
        with self.assertRaises(SystemExit), redirect_stderr(io.StringIO()):
            ve.main(["extrair", "--trace", "x.csv", "--saida", str(RAIZ / "p.jsonl")])


if __name__ == "__main__":
    unittest.main()
