# 2. Elementos de um padrão de coleta

Um padrão de coleta é o "contrato" entre a agência e o regulado sobre um conjunto de dados. Ele tem duas partes:

- a **ficha**, para pessoas: por que o dado é pedido, com que frequência, por qual canal e com que prazo
  (modelo: [`modelos/ficha-padrao-coleta.md`](../modelos/ficha-padrao-coleta.md));
- o **esquema**, para máquinas: colunas, tipos, domínios e regras, usado para validar cada arquivo recebido
  (modelo: [`modelos/esquema.json`](../modelos/esquema.json)).

## Ficha do padrão

| Elemento | O que definir | Dica |
|---|---|---|
| **Identificação** | Código, nome, versão, data de vigência | Use versão semântica: 1.0, 1.1 (campo opcional novo), 2.0 (mudança que quebra arquivos antigos). |
| **Finalidade** | Testes de auditoria atendidos (códigos da matriz) | É a justificativa do pedido. Sem teste, sem campo. |
| **Base legal** | Norma que obriga o envio e norma que define o critério | Cite artigo e versão. |
| **Abrangência** | Quem envia (todos os regulados, só os de porte X…) | |
| **Granularidade** | O que é **uma linha** do arquivo | "Uma linha por interrupção", "uma linha por amostra". É a decisão mais importante: o dado primário permite recalcular o agregado. O contrário não. |
| **Período de referência** | Mês, trimestre, ano | |
| **Periodicidade e prazo** | Frequência e data-limite de envio | Ex.: mensal, até o dia 20 do mês seguinte. |
| **Canal** | Upload em sistema, API, SFTP, e-mail | Prefira canais que validam na entrada. E-mail não valida nada. |
| **Formato** | CSV UTF-8, separador `;`, ponto decimal, datas ISO | Veja [Formato do arquivo](#formato-do-arquivo). |
| **Nome do arquivo** | Padrão de nomenclatura | Ex.: `CONT_<CNPJ>_<AAAAMM>_v<versão>.csv`. |
| **Reenvio e correção** | Como corrigir um envio já feito | Exija reenvio do arquivo inteiro do período, com motivo. |
| **Cadastros de referência** | Tabelas que dão sentido às chaves | Conjuntos, municípios (código IBGE), pontos de coleta. |
| **Dados pessoais** | Quais, por quê, como são protegidos | Veja [LGPD e minimização](#lgpd-e-minimização). |
| **Publicação** | O que vira dado aberto e com que agregação | Decida antes de coletar. |
| **Contato e dúvidas** | Canal técnico para os regulados | |

## Formato do arquivo

Estas escolhas evitam a maior parte dos problemas de leitura. Várias vêm de problemas reais, listados em
[04-licoes-dados-abertos.md](04-licoes-dados-abertos.md).

- **CSV em UTF-8**, com cabeçalho na primeira linha e uma tabela por arquivo.
- **Separador `;`**. Assim a vírgula pode aparecer em textos sem quebrar colunas. Textos com `;` vão entre aspas duplas.
- **Números com ponto decimal e sem separador de milhar**: `1234.56`, não `1.234,56`. É o formato que qualquer
  ferramenta lê sem ambiguidade. Se a agência preferir vírgula, deve dizer isso no esquema e nunca misturar os dois.
- **Datas ISO 8601**: `2026-03-31`. Data e hora: `2026-03-31T14:05:00`, com fuso definido na ficha (ex.: horário de
  Brasília) ou explícito no valor (`-03:00`).
- **Vazio é vazio**: célula sem nada. Não use `0`, `-`, `NA` ou `null` para "não se aplica". Se "não se aplica" for
  uma informação, crie um domínio para ela.
- **Códigos como texto**: CNPJ, código IBGE e CEP mantêm zeros à esquerda e não levam pontuação (`07123456000199`).
- **Domínios fechados com códigos estáveis**: `causa = 1, 2, 3` com tabela de descrição, ou siglas fixas. Nunca texto livre para algo que será filtrado.
- **Unidades no dicionário, não na célula**: `duracao_min = 95`, não `95 min`.
- **Sem espaços sobrando**: o arquivo da ANEEL tem siglas com espaços à direita, o que quebra junções entre tabelas.

## Esquema do arquivo

O esquema é um JSON no padrão aberto [Frictionless Table Schema](https://specs.frictionlessdata.io/table-schema/), com
duas extensões. O [`ferramentas/validar.py`](../ferramentas/validar.py) entende tudo o que está abaixo.

```json
{
  "name": "interrupcoes",
  "title": "Interrupções no fornecimento",
  "version": "1.0",
  "dialect": { "delimiter": ";", "encoding": "utf-8" },
  "missingValues": [""],
  "primaryKey": ["id_interrupcao"],
  "fields": [
    { "name": "id_interrupcao", "type": "string", "description": "Código único da interrupção na distribuidora",
      "constraints": { "required": true, "maxLength": 30 } },
    { "name": "duracao_min", "type": "number", "description": "Duração em minutos", "unit": "min",
      "constraints": { "required": true, "minimum": 0 } }
  ],
  "x-regras": [
    { "id": "R01", "tipo": "comparacao", "campo": "fim", "operador": ">=", "outro": "inicio",
      "gravidade": "erro", "descricao": "O fim da interrupção não pode ser antes do início" }
  ]
}
```

### Campos (`fields`)

| Chave | Uso |
|---|---|
| `name` | Nome técnico da coluna, igual ao cabeçalho do CSV. Use minúsculas e `_`, sem acentos. |
| `title`, `description` | Nome e explicação para pessoas. A descrição deve dizer **de onde vem** o valor. |
| `type` | `string`, `integer`, `number`, `date`, `datetime` ou `boolean` (`true`/`false`). |
| `unit` | Unidade de medida (extensão informativa). |
| `constraints.required` | Não pode ficar vazio. |
| `constraints.unique` | Não pode repetir no arquivo. |
| `constraints.enum` | Lista fechada de valores permitidos. |
| `constraints.pattern` | Expressão regular que o valor inteiro deve seguir (ex.: `^\d{14}$` para CNPJ). |
| `constraints.minLength`, `maxLength` | Tamanho do texto. |
| `constraints.minimum`, `maximum` | Faixa **válida** do valor. Fora dela, o dado está errado (ex.: duração negativa). |

### Chave primária (`primaryKey`)

Um campo ou lista de campos que identifica cada linha uma única vez. É o que impede linhas duplicadas, um problema que
encontramos no arquivo de indicadores de continuidade da ANEEL.

### Extensão `dialect`

Define o separador (`delimiter`, padrão `;`) e a codificação (`encoding`, padrão `utf-8`).

### Extensão `x-regras`

Regras que olham mais de um campo, ou que geram **alerta** em vez de erro. Toda regra tem `id`, `tipo`,
`gravidade` (`erro` ou `alerta`) e `descricao`.

| `tipo` | Campos da regra | Exemplo |
|---|---|---|
| `comparacao` | `campo`, `operador` (`<`, `<=`, `>`, `>=`, `==`, `!=`) e `outro` (outro campo) ou `valor` | fim ≥ início |
| `faixa` | `campo`, `minimo`, `maximo` | duração acima de 10 dias pede conferência (alerta) |
| `condicional` | `se: {campo, valores}`, `entao_obrigatorios: [campos]` | se `expurgo = S`, o `motivo_expurgo` é obrigatório |

## LGPD e minimização

- **Peça o mínimo**: o teste precisa saber *qual* unidade consumidora, não *quem* é o titular. Use o código da unidade.
- **Pseudonimize quando possível**: se o teste só precisa contar ou cruzar, aceite um código estável gerado pelo
  regulado (hash com chave guardada por ele) em vez do identificador real.
- **Separe cadastro e evento**: dados pessoais, se forem mesmo necessários, ficam em arquivo à parte, com acesso
  restrito, enquanto o arquivo de eventos circula entre os auditores.
- **Registre na ficha** a finalidade (o teste), a base legal (execução de competência regulatória) e o prazo de guarda.
- **Publicação**: dados abertos saem agregados, com cuidado para que grupos pequenos não permitam identificar pessoas.

## Checklist

- [ ] A ficha diz qual teste cada arquivo atende.
- [ ] A granularidade é a do dado primário.
- [ ] O esquema tem chave primária.
- [ ] Todo campo tem tipo, descrição e, se for medida, unidade.
- [ ] Todo campo usado como filtro tem domínio fechado.
- [ ] As regras entre campos estão no esquema, com gravidade definida.
- [ ] Os dados pessoais foram justificados ou eliminados.

Próximo passo: [3. Regras de qualidade](03-regras-de-qualidade.md).
