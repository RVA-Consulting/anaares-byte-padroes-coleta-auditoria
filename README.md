# Padrões de coleta de dados para auditoria regulatória

Kit aberto para **agências reguladoras** (energia, saneamento, gás, transporte…) definirem **que dados pedir aos
regulados, em que formato e com quais regras de qualidade**, partindo dos **testes de auditoria** que a agência quer
fazer.

A ideia central é inverter a ordem habitual. Em vez de pedir "todos os dados" e só depois pensar no que fazer com
eles, a agência começa pelo teste:

```
Teste de auditoria  →  Pergunta  →  Evidência  →  Dado mínimo  →  Padrão de coleta  →  Validação automática
"A distribuidora       "O DEC        "Interrupções  "1 linha por     "Layout CSV, chaves,   "validar.py aponta
 apura o DEC como       informado     com início,    interrupção,     domínios, regras,      erros antes da
 manda a norma?"        bate?"        fim e UC"      campos X, Y, Z"  prazo e canal"         análise"
```

O resultado é um padrão **pequeno, justificado e testável**: cada campo existe porque algum teste precisa dele.

## Para quem é

- **Equipes de fiscalização e auditoria**, que sabem o que querem testar e precisam traduzir isso em pedido de dados.
- **Áreas de TI e dados das agências**, que vão receber, validar e guardar os arquivos.
- **Regulados**, que precisam de um layout claro para entregar certo na primeira vez.

Não é preciso saber programar para usar o método e os modelos. O validador é opcional e só precisa do Python 3.11 ou mais novo, sem instalar nada além dele.

## Como usar em 6 passos

| Passo | O que fazer | Material |
|---|---|---|
| 1 | Escreva o teste de auditoria: objetivo, critério (a norma) e a pergunta | [docs/01-do-teste-ao-dado.md](docs/01-do-teste-ao-dado.md) |
| 2 | Preencha a **matriz teste → dado**: para cada pergunta, a evidência e os campos mínimos | [modelos/matriz-teste-dado.csv](modelos/matriz-teste-dado.csv) |
| 3 | Escreva a **ficha do padrão de coleta**: granularidade, periodicidade, prazo, canal, LGPD | [modelos/ficha-padrao-coleta.md](modelos/ficha-padrao-coleta.md) · [docs/02-elementos-do-padrao.md](docs/02-elementos-do-padrao.md) |
| 4 | Escreva o **esquema do arquivo** (dicionário de dados legível por máquina) | [modelos/esquema.json](modelos/esquema.json) |
| 5 | Defina as **regras de qualidade** que barram o arquivo ou geram alerta | [docs/03-regras-de-qualidade.md](docs/03-regras-de-qualidade.md) |
| 6 | Teste o padrão com uma **amostra** antes de publicar e siga o ciclo de governança | [ferramentas/validar.py](ferramentas/validar.py) · [docs/05-governanca.md](docs/05-governanca.md) |

## Exemplos completos

Os dois exemplos percorrem os 6 passos. **Todos os dados de amostra são fictícios.**

- [Energia: apuração de DEC/FEC](exemplos/energia-continuidade/): o teste confere se os indicadores de continuidade
  informados pela distribuidora podem ser recalculados a partir das interrupções.
- [Saneamento: cloro residual livre](exemplos/saneamento-cloro-residual/): o teste confere se o prestador cumpre o
  plano de amostragem e os limites de cloro na rede de distribuição.

## Validar um arquivo

```bash
python3 ferramentas/validar.py exemplos/energia-continuidade/esquema.json exemplos/energia-continuidade/amostra-com-erros.csv
```

O validador lê o esquema e lista cada problema com linha, campo, regra e gravidade. Ele termina com código 1 quando
há erro bloqueante, então também serve para rodar automaticamente quando um arquivo chega. O formato do esquema segue
o padrão aberto [Frictionless Table Schema](https://specs.frictionlessdata.io/table-schema/), com algumas extensões
documentadas em [docs/02-elementos-do-padrao.md](docs/02-elementos-do-padrao.md#esquema-do-arquivo).

## Lições de dados abertos reais

O [docs/04-licoes-dados-abertos.md](docs/04-licoes-dados-abertos.md) reúne problemas encontrados ao consumir a API de
dados abertos da ANEEL, como números em texto com vírgula, linhas duplicadas e dados só disponíveis em arquivos
grandes. Para cada problema, diz o que o padrão de coleta deve exigir para evitá-lo.

## Estrutura

```
docs/          método passo a passo, elementos do padrão, regras de qualidade, lições e governança
modelos/       modelos em branco: matriz, ficha e esquema
exemplos/      dois casos completos com amostras válidas e com erros
ferramentas/   validar.py (só biblioteca padrão do Python) e testes
```

## Contribuir

Sugestões, novos exemplos de outros setores e correções são bem-vindos. Veja [CONTRIBUTING.md](CONTRIBUTING.md).

## Licença

[MIT](LICENSE). Use, adapte e redistribua livremente, inclusive em normas e editais da sua agência.
