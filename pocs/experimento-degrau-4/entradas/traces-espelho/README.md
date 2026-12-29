# Traces do agente espelho

Um arquivo por execução, exportado do Langfuse (o trace completo, em JSON). O git ignora tudo aqui, menos este arquivo: os traces têm a pergunta do usuário e o resultado das consultas.

**Nome do arquivo:** `<código da pergunta>_r<repetição>.json`, por exemplo `e81af7c000_r1.json`. O código é o campo `chave` do JSONL que o `extrair` grava.

**Para ver o formato sem o conteúdo:** `uv run pocs/experimento-degrau-4/entradas/resumir_trace.py`.

O procedimento está em [`validacao-espelho.md`](../../fase-1/validacao-espelho.md).
