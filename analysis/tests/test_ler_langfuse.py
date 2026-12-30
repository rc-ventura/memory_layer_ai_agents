"""Trace do Langfuse -> perfil do espelho (pocs/experimento-degrau-4/entradas/ler_langfuse.py). Sintético."""
from contextlib import redirect_stdout
from importlib.util import module_from_spec, spec_from_file_location
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

RAIZ = Path(__file__).resolve().parents[2]
spec = spec_from_file_location("ler_langfuse", RAIZ / "pocs/experimento-degrau-4/entradas/ler_langfuse.py")
lf = module_from_spec(spec)
spec.loader.exec_module(lf)
ve = lf.ve

SISTEMA = "# Regras\ndef run_query(query: string)\ndef get_schema(x)\nIt's \"assim\", tool_calls= não corta"
TAREFA = "Regras\n- **User request:** `@Espelho segredo do cliente`\n- **Allowed domains:** `| civel | x |`\n"
SQL = 'r = run_query(query="""SELECT * FROM db_x.tb_civel""")'


def msg(papel, t):
    return (f"ChatMessage(role=<MessageRole.{papel.upper().replace('-', '_')}: '{papel}'>, "
            f"content={[{'type': 'text', 'text': t}]!r}, tool_calls=None, raw=None, token_usage=None)")


def passo(codigo, obs=None, erro=None):
    chamada = [{"id": "call_1", "type": "function", "function": {"name": "python_interpreter", "arguments": codigo}}]
    m = [msg("assistant", f"penso\n<code>\n{codigo}\n</code>"), msg("tool-call", f"Calling tools:\n{chamada}")]
    if obs is not None:
        m.append(msg("tool-response", f"Observation:\n{obs}"))
    if erro:
        m.append(msg("tool-response", f"Call id: call_1\nError:\n{erro}\nNow let's retry"))
    return codigo, m


def trace(passos, refeita=False, modelo="gpt-x", sistema=SISTEMA):
    hist = [msg("system", sistema), msg("user", TAREFA)]
    obs = [{"id": "a", "traceId": "t1", "type": "AGENT", "name": "x.run", "startTime": "00", "parentObservationId": None,
            "input": json.dumps({"task": TAREFA}), "output": "fim",
            "metadata": json.dumps({"attributes": {"smolagents.tools_names": ["get_schema", "run_query"]}})}]
    for i, (codigo, novas) in enumerate(passos, start=1):
        g = {"id": f"g{i}", "traceId": "t1", "type": "GENERATION", "name": "m.generate", "parentObservationId": "a",
             "startTime": f"{i:02d}", "input": json.dumps({"messages": hist}),
             "metadata": {"attributes": {"llm.model_name": modelo}},
             "output": json.dumps({"role": "assistant", "content": f"penso\n<code>\n{codigo}\n", "token_usage": {"total_tokens": 5}})}
        obs.append(g)
        if refeita and i == 1:
            obs.append({**g, "id": "r", "startTime": "01b"})
        hist = hist + novas
    obs.append({"id": "f", "type": "TOOL", "name": "select_databases", "parentObservationId": "a", "startTime": "01c"})
    obs.append({"id": "n", "type": "GENERATION", "name": "outro", "parentObservationId": "f", "startTime": "01d",
                "input": json.dumps({"messages": ["x"]}), "output": "y"})
    return {"trace": {"id": "t1"}, "observations": obs}


PASSOS = [passo("import pandas as pd", erro="The variable `pd` is not defined."), passo(SQL, "Query falhou: x"),
          passo(SQL, "RAW_RESULT: []", "quebrou"), passo("final_answer('ok')")]


class TestLangfuse(unittest.TestCase):
    def test_remonta_os_passos(self):
        for refeita in (False, True):
            [(l, c)] = lf.chamadas_do_trace(trace(PASSOS, refeita))
            self.assertEqual((l["passos"], l["consultas"], l["erros"], l["consultas_com_falha"], l["consultas_vazias"], l["tokens"]),
                             (4, 2, 2, 1, 1, 20))
            self.assertEqual((l["erro_pandas"], l["respondeu"], l["fluxo"], l["tabelas"]), (True, True, "consultou", ["db_x.tb_civel"]))
            self.assertEqual((l["pergunta"], l["modelos"], l["dominios"]), ("@Espelho segredo do cliente", ["gpt-x"], ["civel"]))
            self.assertEqual(l["prompt_sistema"], ve.codigo_hash(SISTEMA))
            self.assertEqual((c["ilegiveis"], c["repetidas"], c["ferramentas"]), (0, int(refeita), ["get_schema", "run_query"]))

    def test_mensagem_em_outros_formatos(self):
        self.assertEqual(lf.mensagem({"role": "user", "content": "a"}), ("user", "a", True))
        self.assertEqual(lf.mensagem('{"role": "user", "content": [{"text": "a"}]}'), ("user", "a", True))
        self.assertFalse(lf.mensagem("qualquer coisa")[2])

    def comparar(self, d, producao, dados):
        (d / "t.json").write_text(json.dumps(dados), encoding="utf-8")
        (d / "p.jsonl").write_text(json.dumps(producao) + "\n", encoding="utf-8")
        tela = io.StringIO()
        with redirect_stdout(tela):
            lf.main(["--traces", str(d), "--producao", str(d / "p.jsonl"), "--saida", str(d / "saida" / "e.jsonl")])
        self.assertNotIn("segredo", tela.getvalue())
        return tela.getvalue()

    def test_ponta_a_ponta(self):
        [(prod, _)] = lf.chamadas_do_trace(trace(PASSOS, modelo="gpt-x-2025-04-14"))
        with tempfile.TemporaryDirectory() as d:
            tela = self.comparar(Path(d), prod, trace(PASSOS))
            self.assertIn("modelo: MESMO NOME, versão não registrada no espelho", tela)
            self.assertIn("resultado: igual no que o trace mostra; falta confirmar: modelo", tela)
            self.assertIn("resultado, por pergunta: {'passa': 1}", tela)
            tela = self.comparar(Path(d), prod, trace(PASSOS, sistema=SISTEMA + "\nsegredo novo"))
            self.assertIn("prompt de sistema: DIFERENTE", tela)
            self.assertIn("0 linhas a menos, 1 a mais | onde: {'Regras': 1}", tela)


if __name__ == "__main__":
    unittest.main()
