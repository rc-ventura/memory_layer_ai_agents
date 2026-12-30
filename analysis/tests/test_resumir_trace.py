"""O formato de um trace do Langfuse sem o conteúdo (pocs/experimento-degrau-4/entradas/resumir_trace.py). Sintético."""
from contextlib import redirect_stdout
from importlib.util import module_from_spec, spec_from_file_location
import io
import json
from pathlib import Path
import tempfile
import unittest

RAIZ = Path(__file__).resolve().parents[2]
spec = spec_from_file_location("resumir_trace", RAIZ / "pocs/experimento-degrau-4/entradas/resumir_trace.py")
rt = module_from_spec(spec)
spec.loader.exec_module(rt)

TRACE = {"id": "t1", "name": "Fulano pergunta", "observations": [
    {"id": "b", "parentObservationId": "a", "type": "GENERATION", "name": "Model.generate", "startTime": "2", "model": "gpt-x",
     "input": json.dumps({"messages": [{"role": "system", "content": "def run_query(query)"}]}),
     "output": "<code>SELECT nome FROM segredo</code>", "metadata": {f"Coluna {i}": "segredo" for i in range(40)}},
    {"id": "a", "parentObservationId": None, "type": "SPAN", "name": "Fulano de Tal", "startTime": "1",
     "input": {"task": "- **User request:** `segredo`", "Nome do Cliente": 1}, "output": None}]}


class TestResumir(unittest.TestCase):
    def test_formato_sem_conteudo(self):
        tela = "\n".join(rt.resumir(TRACE))
        for proibido in ("segredo", "Fulano", "Cliente", "Coluna"):
            self.assertNotIn(proibido, tela)
        self.assertIn("  SPAN · (outro nome)\n    GENERATION · Model.generate", tela)       # na ordem e no nível certos
        self.assertIn("observations[GENERATION].input.messages[].content: texto · 1x · 20 · prompt de sistema", tela)
        self.assertIn("  modelo: achado em 1 campo(s)\n  tarefa: achado em 1 campo(s)", tela)
        self.assertIn("  erro do passo: NÃO ACHADO\n  nomes de modelo: ['gpt-x']", tela)
        self.assertIn("observations[SPAN].input.task: texto · 1x · 29 · tarefa", tela)
        self.assertIn("observations[GENERATION].output: texto · 1x · 37 · SQL, código", tela)
        self.assertIn("observations[GENERATION].metadata.<chave>: texto · 40x", tela)

    def test_um_objeto_por_linha(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "t.jsonl"
            f.write_text("\n".join(json.dumps(o) for o in TRACE["observations"]), encoding="utf-8")
            tela = io.StringIO()
            with redirect_stdout(tela):
                rt.main([str(f)])
        self.assertIn("observações: 2", tela.getvalue())


if __name__ == "__main__":
    unittest.main()
