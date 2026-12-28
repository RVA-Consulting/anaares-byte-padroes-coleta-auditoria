# Ficha do padrão de coleta: Interrupções e indicadores de continuidade

> Exemplo didático. Os códigos, prazos e limites são ilustrativos: ajuste-os à norma vigente da sua agência.

## 1. Identificação

| Item | Valor |
|---|---|
| Código | PC-ENE-001 |
| Nome | Interrupções e indicadores de continuidade |
| Versão | 1.0 |
| Situação | exemplo |
| Dono do padrão | Fiscalização de qualidade do serviço |
| Curador de dados | Área de dados |

## 2. Finalidade

| Teste | Pergunta de auditoria |
|---|---|
| T01 | O DEC/FEC informado difere em mais de 1% do recalculado a partir das interrupções? |
| T02 | A parcela de horas de interrupção expurgadas por conjunto passa de 20%? |
| T03 | A duração informada de cada interrupção bate com fim − início? |

Justificativa campo a campo: [matriz.csv](matriz.csv).

## 3. Base legal

- Critério: regras de apuração dos indicadores de continuidade. No setor elétrico, PRODIST Módulo 8 (confira a versão
  vigente).
- Obrigação de envio: (ato da agência que institui o padrão).

## 4. Abrangência e granularidade

- Quem envia: todas as distribuidoras sob regulação da agência.
- **Arquivo `interrupcoes`: uma linha é uma interrupção de 3 minutos ou mais.**
- **Arquivo `indicadores_conjunto`: uma linha é um conjunto num mês.**
- Período de referência: mês.

## 5. Envio

| Item | Valor |
|---|---|
| Periodicidade | Mensal |
| Prazo | Até o dia 20 do mês seguinte |
| Canal | Sistema de recebimento da agência, que roda o validador na entrada |
| Nome do arquivo | `PC-ENE-001_<arquivo>_<CNPJ>_<AAAAMM>_v1.csv` |
| Formato | CSV UTF-8, separador `;`, ponto decimal, datas ISO 8601 em horário de Brasília |
| Esquemas | [esquema-interrupcoes.json](esquema-interrupcoes.json), [esquema-indicadores.json](esquema-indicadores.json) |
| Reenvio | Arquivo completo do mês, com motivo |

## 6. Arquivos e cadastros

| Arquivo | Uma linha é | Chave primária | Cadastros de referência |
|---|---|---|---|
| interrupcoes | uma interrupção | `id_interrupcao` | conjuntos |
| indicadores_conjunto | um conjunto num mês | `cnpj_distribuidora` + `cod_conjunto` + `ano_mes` | conjuntos |

## 7. Tabela de causas

| Código | Descrição |
|---|---|
| FALHA_EQUIP | Falha de equipamento da distribuidora |
| VEGETACAO | Contato de vegetação com a rede |
| DESCARGA | Descarga atmosférica |
| TERCEIROS | Ação de terceiros (abalroamento, furto, vandalismo) |
| MANUTENCAO | Manutenção programada |
| OUTRAS | Outras causas |

## 8. Regras de qualidade

| Código | Regra | Gravidade |
|---|---|---|
| — | Colunas, tipos, domínios e obrigatórios conforme esquema | erro |
| — | `id_interrupcao` não repete | erro |
| R01 | Fim depois do início | erro |
| R02 | Expurgo exige motivo | erro |
| R03 | Interrupção de mais de 10 dias | alerta |
| R04 | Mais de 200 mil unidades afetadas | alerta |
| R05 | DEC mensal acima de 72 h | alerta |

Note que nenhuma regra rejeita um DEC "alto demais para a meta". Isso seria um **achado**, apurado nos testes, e
não um erro de dado.

## 9. Dados pessoais

Nenhum. O padrão usa conjuntos e contagens de unidades consumidoras, sem identificar titulares.

## 10. Publicação

DEC e FEC recalculados por conjunto e mês, mais a contagem de interrupções por causa.

## 11. Histórico de versões

| Versão | Data | Mudança |
|---|---|---|
| 1.0 | 2026-12 | Exemplo inicial |
