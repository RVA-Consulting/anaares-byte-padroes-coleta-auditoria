# Exemplo: cloro residual livre (saneamento)

**Teste de auditoria:** o prestador mantém o cloro residual livre na faixa exigida em toda a distribuição e cumpre o
plano de amostragem?

Por que este teste importa: o cloro residual é a garantia de que a água continua desinfetada até a torneira. Pouco
cloro expõe a população a contaminação, e cloro demais causa rejeição da água.

> **Todos os dados deste exemplo são fictícios.** Os códigos IBGE são reais (Florianópolis, São José e Palhoça),
> mas as amostras e o CNPJ foram inventados.

## Os 6 passos aplicados

| Passo | Arquivo |
|---|---|
| 1–2. Testes e matriz teste → dado | [matriz.csv](matriz.csv) |
| 3. Ficha do padrão | [ficha.md](ficha.md) |
| 4. Esquemas | [esquema-amostras.json](esquema-amostras.json), [esquema-plano.json](esquema-plano.json) |
| 5. Regras de qualidade | dentro dos esquemas |
| 6. Amostras e testes | [amostra-amostras.csv](amostra-amostras.csv), [amostra-plano.csv](amostra-plano.csv), [amostra-amostras-com-erros.csv](amostra-amostras-com-erros.csv), [teste_auditoria.py](teste_auditoria.py) |

## Rode você mesmo

Todos os comandos partem da pasta raiz do repositório.

**1. O arquivo com erros é rejeitado.**

```bash
python3 ferramentas/validar.py exemplos/saneamento-cloro-residual/esquema-amostras.json exemplos/saneamento-cloro-residual/amostra-amostras-com-erros.csv
```

O validador encontra 7 erros e 1 alerta: vírgula decimal, cloro negativo, amostra analisada sem resultado, tipo de
ponto fora da lista, código IBGE com 6 dígitos, data sem hora e amostra duplicada. O alerta é um cloro de 150 mg/L,
que provavelmente foi informado na unidade errada.

**2. Os arquivos corretos passam.**

```bash
python3 ferramentas/validar.py exemplos/saneamento-cloro-residual/esquema-amostras.json exemplos/saneamento-cloro-residual/amostra-amostras.csv
python3 ferramentas/validar.py exemplos/saneamento-cloro-residual/esquema-plano.json exemplos/saneamento-cloro-residual/amostra-plano.csv
```

**3. Os testes de auditoria encontram os achados.**

```bash
python3 exemplos/saneamento-cloro-residual/teste_auditoria.py
```

- **T01:** em São José, 5 das 16 amostras da distribuição ficaram abaixo de 0,2 mg/L, sempre nos mesmos dois pontos
  de rede. Isso sugere um problema localizado, que é a pista para a fiscalização de campo.
- **T02:** em Palhoça, a rede teve 7 amostras analisadas para um mínimo de 10.
