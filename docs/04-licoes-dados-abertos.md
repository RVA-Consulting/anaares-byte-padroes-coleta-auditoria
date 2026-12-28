# 4. Lições de dados abertos reais

Estas lições vêm de um painel construído em dezembro de 2026 sobre o
[portal de dados abertos da ANEEL](https://dadosabertos.aneel.gov.br), que usa a plataforma CKAN. O portal é aberto,
não exige chave e tem dezenas de bases úteis. Mesmo assim, consumir os dados exigiu contornar vários problemas.
Nenhum deles é exclusivo da ANEEL: aparecem em quase todo dado público. **Um padrão de coleta bem feito evita esses
problemas na origem**, e o que é recebido bem formado pode ser publicado bem formado.

| # | O que encontramos | Efeito para quem usa | O que o padrão deve exigir |
|---|---|---|---|
| 1 | **Números em texto com vírgula decimal** (`"1460,00"`, `",00"`). Todos os campos da API vêm como texto. | Cada consumidor precisa converter, e ferramentas em inglês leem `1,460` como mil quatrocentos e sessenta. | Tipos declarados no esquema; número com ponto decimal e sem milhar ([02](02-elementos-do-padrao.md#formato-do-arquivo)). |
| 2 | **Linhas duplicadas** no arquivo de indicadores de continuidade (a mesma combinação conjunto + mês + indicador aparece mais de uma vez). | Somas e médias ponderadas saem infladas. Num primeiro cálculo, o número de consumidores saiu cerca de 8 vezes maior. | Chave primária declarada e validada na entrada ([03](03-regras-de-qualidade.md)). |
| 3 | **Siglas com espaços à direita** (`"CELESC      "`). | Junções entre tabelas falham em silêncio. | Regra de espaços; códigos estáveis em vez de nomes. |
| 4 | **O dado mais importante fora da API**: os valores apurados de DEC/FEC estão só num arquivo Parquet de cerca de 50 MB e 8,8 milhões de linhas. A API de consulta traz apenas os limites. | Quem quer o dado precisa baixar e processar um arquivo grande. Um painel simples em servidor gratuito não dá conta. | Definir na ficha **como cada nível de agregação será publicado**: detalhe para download e agregados consultáveis. |
| 5 | **Consulta SQL desativada** (`datastore_search_sql`): só há filtro por igualdade e paginação de até 32 mil linhas. | Somas e médias precisam baixar tudo e calcular no cliente. | Publicar também os agregados que os testes usam, não só o detalhe. |
| 6 | **Arquivo de um ano indisponível para consulta** (componentes tarifários de 2025 sem datastore ativo). | Séries históricas ficam com buracos. | Controle de completude por período: cada período previsto tem um arquivo aceito. |
| 7 | **Mesma informação com nomes diferentes** entre bases (`IdeConjUndConsumidoras` em uma, `IdeConjUnidConsumidoras` em outra). | Erro de digitação ao cruzar bases. | Dicionário único de campos da agência, reaproveitado entre padrões. |
| 8 | **Ligação entre cadastros indireta**: para saber o estado de um conjunto de consumidores foi preciso usar a base de municípios e escolher o estado mais frequente. | Regras de associação ficam a critério de cada analista. | Incluir no cadastro as chaves de agregação que os testes usam (UF, município IBGE). |
| 9 | **Sem cabeçalhos CORS** na API. | Um site não consegue consultar direto do navegador: precisa de um servidor intermediário. | Para APIs de publicação: habilitar CORS em consultas de leitura. |
| 10 | **Dicionário de dados em documento** (quando existe, vem como anexo para leitura humana). | Ajuda as pessoas, mas não pode ser usado por máquina para validar ou converter tipos. | Publicar o esquema em JSON junto do arquivo; o PDF pode ser gerado a partir dele. |

## O que funcionou bem e vale copiar

- **Uma URL estável por recurso**, com exportação em CSV, JSON e XML
  (`/datastore/dump/<id>?format=csv|json|xml`) e filtros na própria URL.
- **API sem cadastro** para dados públicos, o que reduz atrito para pesquisadores, imprensa e outras agências.
- **Dados com data de geração** (`DatGeracaoConjuntoDados`) em cada linha, o que facilita saber se a cópia está
  atualizada.

## Como usar estas lições

Ao revisar um padrão de coleta, percorra a tabela acima e pergunte, para cada linha: "nosso padrão evitaria isso?".
Se não evitaria, ajuste o esquema ou a ficha antes de publicar.

Próximo passo: [5. Governança do padrão](05-governanca.md).
