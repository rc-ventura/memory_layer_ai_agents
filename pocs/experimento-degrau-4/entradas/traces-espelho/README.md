# Traces do agente espelho

Um arquivo por execução, exportado do Langfuse (o trace completo, em JSON). O git ignora tudo aqui, menos este arquivo: os traces têm a pergunta do usuário e o resultado das consultas.

**Nome do arquivo:** o que o Langfuse deu (`trace-….json`). O script descobre a pergunta e a ordem das repetições pelo conteúdo.

**Para comparar com a produção:** `uv run pocs/experimento-degrau-4/entradas/ler_langfuse.py`.

**Para ver o formato sem o conteúdo:** `uv run pocs/experimento-degrau-4/entradas/resumir_trace.py`.

O procedimento está em [`validacao-espelho.md`](../../fase-1/validacao-espelho.md).
