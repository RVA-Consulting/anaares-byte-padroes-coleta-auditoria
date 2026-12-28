# 3. Regras de qualidade

Regras de qualidade decidem se um arquivo **pode ser usado** na auditoria. Elas rodam quando o arquivo chega, antes de
qualquer análise, e devolvem ao regulado uma lista objetiva do que corrigir.

## Qualidade do dado não é o teste de auditoria

Esta é a distinção mais importante do kit:

| | Regra de qualidade | Teste de auditoria |
|---|---|---|
| **Pergunta** | O dado está bem formado e é plausível? | O regulado cumpriu a norma? |
| **Exemplo** | Cloro residual = −1 mg/L é **impossível**: erro de dado. | Cloro residual = 0,1 mg/L é **possível**, mas está abaixo do mínimo: achado de auditoria. |
| **Quando roda** | Na entrada do arquivo, automaticamente | Depois, na análise |
| **Resultado** | Arquivo aceito, aceito com alertas ou devolvido | Conformidade ou não conformidade |
| **Onde fica** | No esquema (`constraints` e `x-regras`) | No procedimento do teste (matriz) |

Misturar as duas coisas tem dois custos. Se o esquema rejeita valores fora da norma, o regulado "ajusta" o dado para
passar e a agência perde a evidência da irregularidade. Se o esquema aceita valores impossíveis, a auditoria trabalha
com lixo. **Rejeite o impossível e aceite o irregular.**

## Dimensões de qualidade

| Dimensão | Pergunta | Como verificar | No esquema |
|---|---|---|---|
| **Completude** | Os campos obrigatórios vieram? Todas as unidades enviaram? | Campos vazios; contagem de arquivos por regulado e período | `required` |
| **Validade** | O valor tem o tipo, o formato e o domínio certos? | Tipo, padrão, lista de valores | `type`, `pattern`, `enum`, `minimum`, `maximum` |
| **Unicidade** | Cada fato aparece uma vez só? | Chave primária | `primaryKey`, `unique` |
| **Consistência interna** | Os campos da mesma linha fazem sentido juntos? | Fim ≥ início; duração = fim − início | `x-regras` do tipo `comparacao` e `condicional` |
| **Plausibilidade** | O valor é possível, ainda que raro? | Faixas largas que geram alerta | `x-regras` do tipo `faixa` com `gravidade: alerta` |
| **Consistência entre arquivos** | As chaves existem no cadastro? O agregado bate com o detalhe? | Junção com o cadastro; recálculo | Fora do esquema: etapa de análise |
| **Tempestividade** | Chegou no prazo? Refere-se ao período certo? | Data de recebimento; datas dentro do período | Controle do canal de envio |
| **Exatidão** | O dado corresponde à realidade? | Inspeção de campo, amostra, cruzamento com terceiros | Fora do esquema: é o próprio trabalho de auditoria |

## Erro ou alerta?

- **Erro** (bloqueia o arquivo): o problema impede o uso do dado. Exemplos: coluna faltando, tipo inválido, chave
  duplicada, campo obrigatório vazio, fim antes do início.
- **Alerta** (aceita, mas pede confirmação): o valor é possível mas incomum. Exemplos: interrupção de mais de 10 dias,
  cloro acima de 10 mg/L, coluna extra não prevista.

Comece com poucas regras de erro e mais alertas. Depois de alguns ciclos, promova a erro os alertas que sempre se
mostram problemas reais.

## Catálogo de regras comuns

| Regra | Tipo | Exemplo de esquema |
|---|---|---|
| Identificador sem pontuação | validade | `"pattern": "^\\d{14}$"` (CNPJ) |
| Município pelo código IBGE | validade | `"pattern": "^\\d{7}$"` |
| Período de referência no mês declarado | consistência | `comparacao` de `data` com limites do período |
| Fim depois do início | consistência | `{"tipo": "comparacao", "campo": "fim", "operador": ">=", "outro": "inicio"}` |
| Campo de justificativa quando há exceção | consistência | `{"tipo": "condicional", "se": {"campo": "expurgo", "valores": ["S"]}, "entao_obrigatorios": ["motivo_expurgo"]}` |
| Valor físico possível | validade | `"minimum": 0` |
| Valor raro | plausibilidade | `{"tipo": "faixa", "campo": "duracao_min", "maximo": 14400, "gravidade": "alerta"}` |
| Uma linha por fato | unicidade | `"primaryKey": ["id_evento"]` |

## Devolutiva ao regulado

O relatório do validador já está no formato de devolutiva: linha, campo, regra, valor e mensagem. Recomendações:

1. Devolva **todos** os problemas de uma vez, não um por envio.
2. Use os códigos das regras (`R01`, `R02`…) nas comunicações, para que o regulado ache a regra na ficha.
3. Publique o esquema e o validador para o regulado testar **antes** de enviar. O validador deste kit pode ser
   distribuído livremente.
4. Guarde todos os envios, inclusive os rejeitados: a taxa de rejeição por regulado é, ela própria, um indicador.

Próximo passo: [4. Lições de dados abertos](04-licoes-dados-abertos.md).
