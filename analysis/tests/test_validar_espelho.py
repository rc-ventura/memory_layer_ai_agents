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

    def test_so_a_mencao_ao_agente_nao_e_pergunta(self):
        self.assertIsNone(ve.perfil(tarefa("@JoogleAnalytics "), [])["chave"])
        self.assertIsNotNone(ve.perfil(tarefa("@JoogleAnalytics quantos?"), [])["chave"])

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
        self.assertEqual((l["mesmas_chamadas"], l["iguais"], l["chamadas_espelho"]), (1, [True, False], ["final_answer", "run_query"]))
        self.assertEqual((l["resultado"], l["mesmos_dominios"], sobra), ("não julgada (a conferir)", False, []))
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


class TestDuasOticas(unittest.TestCase):
    def test_julgar(self):
        S, N = True, False
        for iguais, esperado in (([], "não rodou"), ([S], "passa"), ([N], "repetir mais 4"), ([N, S, S], "repetir mais 2"),
                                 ([N, S, S, S, S], "passa"), ([N, S, N], "ler o trace"), ([N, S, S, S, N], "ler o trace")):
            self.assertEqual(ve.julgar(iguais), esperado, iguais)

    def test_enviar_grafico_nao_decide(self):
        p = {"fluxo": "consultou", "tabelas": ["a.b"], "ferramentas": ["run_query", "send_html_to_user"]}
        self.assertTrue(ve.bate({**p, "ferramentas": ["run_query"]}, [p]))
        self.assertFalse(ve.bate({**p, "ferramentas": ["run_query", "get_schema"]}, [p]))
        self.assertFalse(ve.bate({**p, "tabelas": ["a.c"]}, [p]))
        self.assertTrue(ve.bate({**p, "tabelas": ["outro_banco.b"]}, [p]))      # o banco muda com o ambiente

    def test_configuracao_usa_a_producao_mais_recente(self):
        base = {"chave": "c", "modelo_tarefa": "t", "prompt_sistema": "s", "declaradas": ["f"]}
        prod = [{**base, "inicio": "2026-08", "modelos": ["novo"]}, {**base, "inicio": "2026-03", "modelos": ["velho"]}]
        igual = lambda m, **k: [i[3] for i in ve.configuracao(prod, [{**base, "modelos": [m], **k}])[1]]
        prod.append({**base, "chave": None, "inicio": "2026-09", "modelos": ["continuação"], "modelo_tarefa": "x"})
        self.assertEqual(igual("novo"), [True] * 4)
        self.assertEqual(igual("velho", declaradas=["f", "g"]), [False, True, True, False])


class TestSortear(unittest.TestCase):
    def test_quase_igual(self):
        self.assertEqual(ve.quase_igual("Ações de 01/02/2025?"), ve.quase_igual("@Joogle acoes de 3/4/2026"))
        self.assertNotEqual(ve.quase_igual("ações por mês"), ve.quase_igual("ações por ano"))

    def test_listas_separadas_e_repetiveis(self):
        letras = "abcdefghijkl"
        g = {f"k{l}": [{"pergunta": f"pergunta {l}"}] for l in letras} | {"kz": [{"pergunta": "pergunta a 1"}],
                                                                         "ky": [{"pergunta": "pergunta a 2"}]}
        v, e, tiradas = ve.sortear(g, 4, 8, 1)
        self.assertEqual((len(v), len(e), tiradas, set(v) & set(e)), (4, 9, 1, set()))
        self.assertEqual(ve.sortear(dict(reversed(g.items())), 4, 8, 1), (v, e, tiradas))
        self.assertEqual([len(x) for x in ve.sortear(g, 4, 11, 1)[:2]], [2, 11])
        self.assertEqual(len(ve.sortear(g, 4, 66, 1)[0]), 0)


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
                sorteio = ["sortear", "--producao", str(d / "p.jsonl"), "--dominios", "civel", "--tabelas-liberadas",
                           str(d / "lib.txt"), "--pasta", str(d / "listas"), "--minimo-experimento", "0"]
                ve.main(sorteio)
            with self.assertRaises(SystemExit), redirect_stderr(io.StringIO()):
                ve.main(sorteio)                                   # não sorteia por cima
            self.assertEqual(len(ve.ler_jsonl(d / "listas" / "validacao.jsonl")), 1)
            self.assertIn("resultado, por pergunta: {'passa': 1}", tela.getvalue())
            self.assertNotIn("segredo", tela.getvalue())
            self.assertIn("repetidas de outro arquivo: 1", tela.getvalue())
            self.assertEqual([l["pergunta"] for l in ve.ler_jsonl(d / "ok.jsonl")], ["segredo do cliente"])

    def test_banco_diferente_e_pergunta_sem_par(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            dev = CONSULTA.replace("db_x", "dev").replace("db_y", "dev")
            for nome, passos in (("p", [[t("segredo um"), acao(CONSULTA)]]),
                                 ("e", [[t("segredo um"), acao(dev)], [t("segredo uns"), acao(dev)]])):
                linhas = ve.chamadas_do_papel(trace(*passos), "JoogleAnalytics")[0]
                (d / nome).write_text("".join(json.dumps(l) + "\n" for l in linhas), encoding="utf-8")
            (d / "lib").write_text("db_x\ndb_y\n", encoding="utf-8")
            tela = io.StringIO()
            with redirect_stdout(tela):
                ve.main(["comparar", "--producao", str(d / "p"), "--espelho", str(d / "e"), "--tabelas-liberadas", str(d / "lib")])
        tela = tela.getvalue()
        self.assertNotIn("segredo", tela)
        self.assertIn("resultado, por pergunta: {'passa': 1}", tela)
        self.assertIn("o nome completo não é o mesmo", tela)
        self.assertIn(f"a mais parecida da produção é a {ve.codigo_hash('segredo um')} (86% do texto igual)", tela)

    def test_bases_que_faltam_no_espelho(self):
        def sql(tab):
            return f'r = run_query(query="SELECT 1 FROM {tab}")'
        nomes = {"a": "p.x_civel", "b": "p.y_civel", "c": "p.w_civel", "d": "p.tb_z", "e": "p.k_trabalhista"}
        prod = [{"exec_id": q, "chamada": 1, "inicio": "1", **ve.perfil(tarefa(q), [acao(sql(tab))])} for q, tab in nomes.items()]
        esp = [("a", [acao('get_schema("dev.x_civel")', "{'c': 'd'}"), acao(sql("dev.x_civel"), "1")]),
               ("b", [acao(sql("dev.x_civel"), "1")]),
               ("d", [acao('get_schema(database_name="p.tb_z")', "Base não encontrada, verifique o nome")])]
        esp = [{"exec_id": q, "chamada": 1, "inicio": "2", **ve.perfil(tarefa(q), acoes)} for q, acoes in esp]
        self.assertEqual({t: (a, s) for t, a, s, _ in ve.bases(prod, esp, ["civel"])},
                         {"p.x_civel": ("liberada", "existe"), "p.y_civel": ("liberada", "não usada"),
                          "p.w_civel": ("liberada", "não testada"), "p.tb_z": ("a conferir", "não encontrada"),
                          "p.k_trabalhista": ("sem acesso", "não testada")})
        antigo = [{k: v for k, v in l.items() if k not in ("encontradas", "nao_encontradas")} for l in prod]
        self.assertEqual(len(ve.bases(antigo, esp, ["civel"])), 5)   # o producao.jsonl já extraído continua valendo

    def test_base_que_responde_depois_nao_falta(self):
        r = ve.perfil(tarefa("x"), [acao('get_schema("d.a"); get_schema("d.b")', "Base não encontrada"),
                                    acao('get_schema("d.a")', "{'c': 'd'}"),
                                    acao('run_query("SELECT 1 FROM d.c")', "Query falhou: TABLE_NOT_FOUND")])
        self.assertEqual((r["nao_encontradas"], r["encontradas"]), (["d.b", "d.c"], ["d.a"]))

    def test_conferir_sem_texto_na_tela(self):
        outra = t("segredo dois")
        outra["task"] = outra["task"].replace("Regras", "### Título secreto\nRegras")
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            trace([t("segredo um"), acao(CONSULTA), {"__class__": "TaskStep", "task": "segredo solto"}, acao("x=1")],
                  [outra, acao(CONSULTA)]).to_csv(d / "t.csv", index=False)
            (d / "outro.csv").write_text("a,b\n1,2\n", encoding="utf-8")
            tela = io.StringIO()
            with redirect_stdout(tela):
                ve.main(["extrair", "--trace", str(d), "--saida", str(d / "p.jsonl")])
                ve.main(["conferir", "--producao", str(d / "p.jsonl")])
        self.assertNotIn("segredo", tela.getvalue())
        self.assertIn("outro.csv: pulado", tela.getvalue())
        self.assertNotIn("secreto", tela.getvalue())
        self.assertIn("pergunta não lida: 1 | na 1ª chamada da execução: 0 | em continuação (2ª em diante): 1", tela.getvalue())
        self.assertIn("(1x): 0 linhas a menos, 1 a mais | onde: {'começo do texto': 1}", tela.getvalue())

    def test_recusa_gravar_no_repositorio(self):
        with self.assertRaises(SystemExit), redirect_stderr(io.StringIO()):
            ve.main(["extrair", "--trace", "x.csv", "--saida", str(RAIZ / "p.jsonl")])


if __name__ == "__main__":
    unittest.main()
