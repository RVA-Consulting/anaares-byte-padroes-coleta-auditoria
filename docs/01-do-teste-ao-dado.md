# 1. Do teste de auditoria ao dado mínimo

Um padrão de coleta bom nasce de uma pergunta de auditoria clara. Este passo transforma o que a equipe quer verificar
na lista mínima de dados que precisa receber.

## 1.1 Escreva o teste

Para cada teste, responda a cinco itens:

| Item | Pergunta-guia | Exemplo (energia) |
|---|---|---|
| **Objetivo** | O que queremos saber? | Verificar se o DEC e o FEC informados pela distribuidora estão corretos. |
| **Critério** | Qual norma ou contrato define o "certo"? | Regras de apuração dos indicadores de continuidade da norma setorial (no setor elétrico, PRODIST Módulo 8; confira a versão vigente). |
| **Pergunta de auditoria** | Que pergunta, respondida com sim/não ou com um número, mostra se o critério foi cumprido? | O DEC recalculado a partir das interrupções difere do DEC informado em mais de 1%? |
| **Procedimento** | Como a equipe vai responder? | Recalcular DEC/FEC por conjunto e mês a partir das interrupções e comparar com o valor informado. |
| **Achado possível** | O que a equipe faz se a resposta for "não"? | Abrir não conformidade e pedir a memória de cálculo. |

Se a equipe não consegue escrever a pergunta de auditoria, o teste ainda não está maduro para virar pedido de dados.

## 1.2 Identifique a evidência

Evidência é o que permite responder à pergunta **sem depender da palavra do regulado**. Classifique cada uma:

- **Dado primário**: o registro do fato (cada interrupção, cada amostra de água, cada reclamação).
- **Dado agregado**: o resultado já calculado pelo regulado (DEC do mês). Serve para comparar, não para auditar sozinho.
- **Documento**: norma interna, laudo, contrato. Fica fora do padrão de arquivo tabular, mas pode ser citado nele.
- **Cadastro**: tabelas de referência (conjuntos, unidades consumidoras, pontos de coleta) que dão contexto ao dado primário.

> **Regra prática:** para auditar um número, peça o **dado primário** que gera esse número e o **cadastro** que o
> contextualiza. O agregado do regulado entra só como valor a conferir.

## 1.3 Derive os campos mínimos

Para cada evidência, liste os campos que o **procedimento** realmente usa. Faça três perguntas sobre cada campo:

1. **Qual passo do procedimento usa este campo?** Se nenhum usa, ele sai.
2. **Este campo identifica, mede ou classifica?** Todo arquivo precisa de pelo menos um campo de cada tipo:
   - *identificação* (chaves: quem, onde, quando);
   - *medida* (o valor a conferir);
   - *classificação* (o que permite filtrar: tipo, causa, origem).
3. **Ele traz dado pessoal?** Se sim, existe alternativa menos invasiva, como um código em vez de CPF ou o bairro em
   vez do endereço? Veja [LGPD em 02-elementos-do-padrao.md](02-elementos-do-padrao.md#lgpd-e-minimização).

## 1.4 Preencha a matriz teste → dado

A matriz é o documento que **justifica** o padrão. Cada linha liga um campo a um teste. Use o modelo em
[`modelos/matriz-teste-dado.csv`](../modelos/matriz-teste-dado.csv). As colunas são:

| Coluna | Conteúdo |
|---|---|
| `id_teste` | Código curto do teste (T01, T02…). |
| `pergunta_auditoria` | A pergunta do item 1.1. |
| `criterio` | A norma ou cláusula. |
| `evidencia` | Dado primário, agregado, cadastro ou documento. |
| `arquivo` | Nome do arquivo do padrão onde o campo fica. |
| `campo` | Nome técnico do campo. |
| `uso_no_procedimento` | Para que o campo é usado ("chave de junção", "soma da duração"…). |
| `obrigatorio` | sim/não. |
| `dado_pessoal` | não, sim ou sim-pseudonimizado. |

Ao final, **um campo que não aparece em nenhuma linha da matriz não entra no padrão.** Isso mantém o pedido enxuto e
fácil de defender perante o regulado.

## 1.5 Checklist antes de seguir

- [ ] Cada teste tem objetivo, critério, pergunta, procedimento e achado possível.
- [ ] Os números a auditar vêm acompanhados do dado primário que os gera.
- [ ] Cada campo tem pelo menos um uso na matriz.
- [ ] Cada arquivo tem identificação, medida e classificação.
- [ ] Os dados pessoais foram minimizados ou pseudonimizados.

Próximo passo: [2. Elementos do padrão de coleta](02-elementos-do-padrao.md).
