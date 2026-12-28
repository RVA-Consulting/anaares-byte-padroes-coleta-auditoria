# Ficha do padrão de coleta: Amostras de cloro residual livre

> Exemplo didático. Confira a redação vigente da Portaria GM/MS nº 888/2021 e o plano de amostragem aprovado antes de
> adotar limites e frequências.

## 1. Identificação

| Item | Valor |
|---|---|
| Código | PC-SAN-001 |
| Nome | Amostras de cloro residual livre |
| Versão | 1.0 |
| Situação | exemplo |
| Dono do padrão | Fiscalização de qualidade da água |
| Curador de dados | Área de dados |

## 2. Finalidade

| Teste | Pergunta de auditoria |
|---|---|
| T01 | Alguma amostra da distribuição ficou fora da faixa de 0,2 a 5 mg/L de cloro residual livre? |
| T02 | O número de amostras analisadas atinge o mínimo do plano, por município e tipo de ponto? |

Justificativa campo a campo: [matriz.csv](matriz.csv).

## 3. Base legal

- Critério: padrão de potabilidade, Portaria GM/MS nº 888/2021 (confira a redação vigente).
- Obrigação de envio: (ato da agência que institui o padrão).

## 4. Abrangência e granularidade

- Quem envia: prestadores de abastecimento de água regulados pela agência.
- **Arquivo `amostras_cloro`: uma linha é uma amostra prevista no plano, analisada ou não.** Incluir as não
  realizadas é o que permite o teste T02: o prestador declara o que deixou de fazer, em vez de a agência ter que
  descobrir pela ausência.
- **Arquivo `plano_amostragem`: uma linha é um município num mês, por tipo de ponto.**
- Período de referência: mês.

## 5. Envio

| Item | Valor |
|---|---|
| Periodicidade | Mensal |
| Prazo | Até o dia 15 do mês seguinte |
| Canal | Sistema de recebimento da agência, com validação na entrada |
| Nome do arquivo | `PC-SAN-001_<arquivo>_<CNPJ>_<AAAAMM>_v1.csv` |
| Formato | CSV UTF-8, separador `;`, ponto decimal, datas ISO 8601 em horário de Brasília |
| Esquemas | [esquema-amostras.json](esquema-amostras.json), [esquema-plano.json](esquema-plano.json) |

## 6. Regras de qualidade

| Código | Regra | Gravidade |
|---|---|---|
| — | Colunas, tipos, domínios e obrigatórios conforme esquema | erro |
| — | Cloro não pode ser negativo | erro |
| R01 | Amostra analisada precisa do resultado | erro |
| R02 | Cloro acima de 10 mg/L (provável erro de unidade) | alerta |

O esquema **aceita** cloro de 0,1 mg/L ou de 6 mg/L, porque são valores possíveis. Fora da faixa da norma é
**achado** do teste T01, não erro de dado.

## 7. O que ficou de fora, e por quê

O arquivo não pede turbidez, pH, método de análise nem nome do técnico. Esses dados podem ser úteis, mas **nenhum
dos dois testes os usa**. Se a agência criar um teste de turbidez, adiciona o campo numa versão 1.1 como opcional, ou
na 2.0 como obrigatório. Essa é a disciplina da [matriz teste → dado](../../docs/01-do-teste-ao-dado.md#14-preencha-a-matriz-teste--dado).

## 8. Dados pessoais

Nenhum. Os pontos de coleta são identificados por código; o endereço fica no cadastro de pontos.

## 9. Histórico de versões

| Versão | Data | Mudança |
|---|---|---|
| 1.0 | 2026-12 | Exemplo inicial |
