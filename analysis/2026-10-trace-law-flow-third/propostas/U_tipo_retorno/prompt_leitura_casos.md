# Prompt: ler os casos um a um

> Descartável: apagar depois do resultado. Uso: abra uma conversa nova por monte e escreva
> "Siga este arquivo para o monte_1" (ou outro monte). Não diga ao agente o que se espera.

Você vai ler casos de erro de agentes de IA e dizer **o que aconteceu em cada um**. A pessoa que pediu informa o monte.

## Regras

- **Leia cada caso inteiro e decida você mesmo.** Não classifique com script, regex ou busca de palavras.
- **Não procure a resposta esperada.** Não abra os scripts de `pipeline/validacao/`, os dossiês, o roadmap, as decisões nem
  as respostas de outros lotes ou de outro leitor. Os casos de um monte podem não ser todos iguais.
- **Na dúvida, responda `nao_da_para_ver`.** Não chute: essa resposta é útil.
- **Leia todos os casos.** Ter nome, CPF ou texto de cliente não é motivo para pular. Só não repita esse conteúdo.
- **Nada de texto do caso sai:** nem na conversa, nem no arquivo de resposta. Só o número do caso e a categoria.
- Não edite nenhum outro arquivo e não faça commit.

## O que fazer

1. Os casos estão em `analysis/2026-10-trace-law-flow-third/pipeline/resultados/leitura_tipo_retorno/<monte>/`, em
   `lote_001.txt`, `lote_002.txt` e assim por diante, com até 20 casos cada.
2. Pegue o primeiro lote sem o `.csv` de mesmo número. Leia o lote inteiro, em partes se for preciso.
3. Grave `lote_NNN.csv` na mesma pasta, com uma linha por caso:

   ```
   caso,resposta
   <monte>-0001,<categoria>
   ```
4. Siga para o próximo lote. Faça **3 lotes** por conversa, ou quantos a pessoa pedir.
5. No fim, diga só quantos casos leu, quais lotes gravou e quantas vezes usou cada categoria.

**Se pedirem "segundo leitor":** leia só o `lote_001.txt`, sem abrir o `lote_001.csv`, e grave `lote_001_leitor2.csv`.

## Montes `monte_1` a `monte_6`: o que aconteceu?

Escolha **uma** categoria, pela causa e não pelo erro final. Exemplo: se a ferramenta recusou um argumento e o código quebrou
depois, ao abrir a recusa, a causa é o argumento.

| Resposta | Quando usar |
|---|---|
| `nao_converteu` | A ferramenta entregou um resultado bom em forma de texto (JSON, por exemplo), e o agente o usou como dicionário ou lista sem converter |
| `colou_texto` | O agente escreveu dentro do código um texto copiado do que já tinha visto impresso, e a leitura desse texto falhou |
| `codigo_recusado` | A ferramenta recusou o código ou nome de assunto que o agente passou |
| `argumento_errado` | A ferramenta recusou outro argumento: tipo errado, vazio, faltando ou fora do formato |
| `ferramenta_falhou` | A chamada estava certa, pelo que se vê, e a ferramenta falhou ou devolveu algo diferente do que devia |
| `sem_dado` | A ferramenta funcionou, mas não tinha o dado ou o documento pedido |
| `outro` | Você entendeu a causa, e ela não é nenhuma das acima |
| `nao_da_para_ver` | O caso não mostra a causa, por exemplo porque o que a ferramenta devolveu não aparece em lugar nenhum |

O passo seguinte ajuda: às vezes a causa só aparece ali. O que o agente **acha** que aconteceu não é prova.

## Montes `base2_1` a `base2_6`: quem levou o agente ao erro?

Cada caso cita um arquivo da pasta `leitura_tipo_retorno/prompts/`: é o prompt de sistema daquele agente. **Leia a descrição da
ferramenta que falhou nesse arquivo** e o texto da tarefa no próprio caso.

| Resposta | Quando usar |
|---|---|
| `instrucao` | Há um trecho do prompt, da tarefa ou do pedido do usuário que leva a esse erro: manda fazer assim, se contradiz, ou exige um valor sem dizer quais são aceitos |
| `agente` | A informação certa estava no prompt, na tarefa ou no que o agente já tinha visto, e ele fez diferente |
| `ferramenta` | O agente fez o que o prompt descreve, e a ferramenta falhou, não tinha o dado ou não entregou o que promete |
| `outro` | Você entendeu a causa, e ela não é nenhuma das acima |
| `nao_da_para_ver` | O caso não permite decidir |

Só responda `instrucao` se você conseguir apontar o trecho. Nestes montes, o `.csv` leva uma terceira coluna, `onde`, com o nome
da ferramenta ou da seção do prompt em que está o trecho (sem copiar o texto).
