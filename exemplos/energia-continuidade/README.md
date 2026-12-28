# Exemplo: apuração de DEC/FEC (energia)

**Teste de auditoria:** a distribuidora apura os indicadores de continuidade (DEC = horas sem energia por unidade
consumidora; FEC = número de interrupções por unidade) como manda a norma?

Por que este teste importa: o DEC e o FEC informados alimentam metas, compensações aos consumidores e ranking de
qualidade. Se a agência só recebe o número final, ela não consegue auditá-lo. Por isso o padrão pede **cada
interrupção**, que é o dado primário.

> **Todos os dados deste exemplo são fictícios**, inclusive o CNPJ.

## Os 6 passos aplicados

| Passo | Arquivo |
|---|---|
| 1–2. Testes e matriz teste → dado | [matriz.csv](matriz.csv) |
| 3. Ficha do padrão | [ficha.md](ficha.md) |
| 4. Esquemas | [esquema-interrupcoes.json](esquema-interrupcoes.json), [esquema-indicadores.json](esquema-indicadores.json) |
| 5. Regras de qualidade | dentro dos esquemas (`constraints` e `x-regras`) |
| 6. Amostras e testes | [amostra-interrupcoes.csv](amostra-interrupcoes.csv), [amostra-indicadores.csv](amostra-indicadores.csv), [amostra-interrupcoes-com-erros.csv](amostra-interrupcoes-com-erros.csv), [teste_auditoria.py](teste_auditoria.py) |

## Rode você mesmo

Todos os comandos partem da pasta raiz do repositório.

**1. O arquivo com erros é rejeitado pelo validador.**

```bash
python3 ferramentas/validar.py exemplos/energia-continuidade/esquema-interrupcoes.json exemplos/energia-continuidade/amostra-interrupcoes-com-erros.csv
```

O validador encontra 9 erros e 1 alerta: chave duplicada, fim antes do início, número com vírgula, data no formato
brasileiro, causa fora da tabela, CNPJ com pontuação, zero unidades afetadas, expurgo sem motivo e conjunto vazio. O
alerta é uma interrupção de mais de 10 dias.

**2. Os arquivos corretos passam.**

```bash
python3 ferramentas/validar.py exemplos/energia-continuidade/esquema-interrupcoes.json exemplos/energia-continuidade/amostra-interrupcoes.csv
python3 ferramentas/validar.py exemplos/energia-continuidade/esquema-indicadores.json exemplos/energia-continuidade/amostra-indicadores.csv
```

**3. Com o dado confiável, os testes de auditoria encontram os achados.**

```bash
python3 exemplos/energia-continuidade/teste_auditoria.py
```

A amostra válida tem três irregularidades plantadas, uma para cada teste:

- **T01:** o conjunto 103 informou DEC 18% abaixo do recalculado.
- **T02:** o conjunto 101 expurgou cerca de 25% das horas de interrupção, acima do limiar de 20% que pede comprovação.
- **T03:** a interrupção OS-2026-00021 tem duração informada de 40 minutos, mas o fim menos o início dá 63 minutos.

Esses três problemas **passam no validador**, e isso é proposital. O arquivo está bem formado: o problema está na
conduta do regulado. É exatamente a separação descrita em
[03-regras-de-qualidade.md](../../docs/03-regras-de-qualidade.md#qualidade-do-dado-não-é-o-teste-de-auditoria).

## Comparando com o dado aberto da ANEEL

Hoje, o dado público de continuidade traz **valores mensais por conjunto**, não cada interrupção. É o equivalente ao
arquivo `indicadores_conjunto` deste exemplo. Com ele dá para comparar distribuidoras e estados, mas não dá para
recalcular os indicadores. Veja as [lições](../../docs/04-licoes-dados-abertos.md).
