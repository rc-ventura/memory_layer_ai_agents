# Prompt: desempatar a leitura

> Descartável: apagar depois do resultado. Uso: duas conversas novas, "Siga este arquivo como leitor2" e "Siga este arquivo
> como leitor3". Não diga ao agente o que se espera.

Você vai ler casos de erro de agentes de IA e dizer **quem levou o agente ao erro**. A pessoa que pediu informa se você é o
`leitor2` ou o `leitor3`.

## Regras

- **Leia cada caso inteiro e decida você mesmo**, sem script, regex ou busca de palavras no lugar da leitura.
- **Não procure a resposta esperada.** Não abra scripts, dossiês, roadmap, decisões, `indice.csv` nem nenhum `.csv` de resposta.
- **Leia todos os casos.** Ter nome, CPF ou texto de cliente não é motivo para pular. Só não repita esse conteúdo.
- **Nada de texto do caso ou do prompt sai:** nem na conversa, nem no arquivo de resposta.
- Não edite nenhum outro arquivo e não faça commit.

## O que fazer

1. Os casos estão em `analysis/2026-10-trace-law-flow-third/pipeline/resultados/leitura_tipo_retorno/desempate/`, nos arquivos
   `lote_*.txt`. Faça todos os lotes, um por vez.
2. Cada caso cita um arquivo de `leitura_tipo_retorno/prompts/`: é o prompt de sistema daquele agente. Leia nele a descrição da
   ferramenta que falhou, as regras gerais de uso das ferramentas e o passo a passo, se houver. Leia também a tarefa, no caso.
3. Responda, nesta ordem: o que o agente fez de errado? Onde, no prompt ou na tarefa, está a informação sobre isso? Ela leva ao
   erro ou evita o erro?
4. Grave, na mesma pasta, `lote_001_leitor2.csv`, `lote_002_leitor2.csv` e assim por diante (ou `leitor3`):

   ```
   caso,resposta,onde
   base2-0001,<categoria>,<nome da ferramenta, da regra ou da seção>
   ```
5. No fim, diga só quantos casos leu e quantas vezes usou cada categoria.

| Resposta | Quando usar |
|---|---|
| `instrucao` | Você aponta um trecho do prompt, da tarefa ou do pedido do usuário que leva a esse erro: manda fazer assim, se contradiz, ou exige um valor sem dizer quais são aceitos |
| `agente` | Você aponta onde a informação certa estava, antes do erro, e o agente fez diferente |
| `ferramenta` | O agente fez o que o prompt descreve, e a ferramenta falhou ou não entregou o que promete |
| `outro` | Você entendeu a causa, e ela não é nenhuma das acima |
| `nao_da_para_ver` | O caso não permite decidir, ou você não consegue apontar o trecho |

Se o prompt tem os dois lados, um trecho que evita o erro e outro que leva a ele, isso é uma contradição: use `instrucao`.
O que o agente descobriu só **depois** do erro não conta como informação que ele tinha.
