Você vai ler um arquivo de texto com 15 casos reais de um agente de IA e me devolver SOMENTE contagens e categorias. O arquivo é recuperacao_amostra.txt, na minha pasta pessoal, fora do repositório.

SIGILO (vale mais que qualquer outra instrução)
- O conteúdo do arquivo (código escrito pelo agente, raciocínio, mensagens de erro, nomes de variável, trechos de texto) NÃO pode aparecer na sua resposta, nem resumido com as palavras do arquivo, nem entre aspas.
- Pode aparecer: contagens, nomes de ferramenta, o identificador da execução e as categorias que eu listar abaixo. Para uma categoria "outro", descreva com no máximo 6 palavras suas, sem citar o arquivo.
- Se um caso tiver dado pessoal ou de cliente, não o descreva: conte como "descartado".
- Não copie o arquivo, não o envie para fora, não faça busca na web com trechos dele, não grave nada dentro do repositório e não apague o arquivo.

O QUE FAZER
Cada caso mostra: o código que falhou, o erro, o raciocínio do passo seguinte e o código do passo seguinte (e o erro dele, se houve). Para cada caso responda, em uma tabela com uma linha por execução (use o identificador da execução):

A. O que o agente achou que aconteceu (no raciocínio): veio vazio / formato que não é JSON / a ferramenta falhou / não explicou / outro.
B. O que fez no passo seguinte: repete a mesma chamada / repete com outros argumentos / chama outra ferramenta / só imprime / desiste e entrega a resposta / outro.
C. Se o passo seguinte NÃO deu erro: em relação ao código que falhou, o agente mudou algo além de repetir? Responda: não mudou nada / acrescentou impressão / acrescentou conferência do retorno / mudou argumentos / mudou a conversão / outro / não se aplica. Depois diga, por caso: a segunda tentativa funcionou porque o agente mudou algo, ou porque a ferramenta respondeu diferente? (mudou / idêntico, a ferramenta respondeu diferente / não dá para saber).
D. Se o agente desistiu: a resposta final admite que faltou dado / entrega como se tivesse os dados / outro / não se aplica.
E. Antes da falha, o agente imprimiu o retorno da ferramenta? sim / não.
F. Se o passo seguinte deu erro: é do mesmo tipo (conversão do retorno) ou de outro tipo?

DEPOIS DA TABELA
1. Uma tabela de contagens para A, B, C, D, E e F, escrita como "x de 15". Não use percentuais: são 15 casos e isto não prova nada, só ajuda a formar categorias.
2. Para cada categoria que valer a pena contar nos 529 casos, proponha uma regra determinística que um script consiga aplicar sem leitura (por exemplo, uma condição sobre o texto do código ou do erro), descrita em palavras suas, sem citar o arquivo.
3. Liste os casos ambíguos (só o identificador da execução e o motivo da dúvida em até 8 palavras).
4. Diga em até 5 linhas o que as 15 amostras sugerem sobre a pergunta central da C: a falha parece passageira da ferramenta ou depende do que o agente escreve?

Não edite nenhum arquivo do repositório e não rode scripts. Só leia e responda.
