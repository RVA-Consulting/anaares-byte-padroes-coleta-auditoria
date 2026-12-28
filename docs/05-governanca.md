# 5. Governança do padrão

Um padrão de coleta é uma norma técnica. Ele precisa de ciclo de vida, dono e histórico.

## Ciclo de vida

```
Rascunho → Piloto → Consulta → Publicado → Revisão
   ↑                                        │
   └────────────────────────────────────────┘
```

| Etapa | O que acontece | Saída |
|---|---|---|
| **Rascunho** | A equipe de auditoria preenche matriz, ficha e esquema, junto com a área de dados. | Versão 0.x |
| **Piloto** | Dois ou três regulados enviam uma amostra real. O validador roda e a equipe tenta executar o teste com os dados. | Lista de ajustes. Ajuste também o teste se ele não puder ser executado. |
| **Consulta** | Ficha e esquema são abertos aos regulados (consulta ou tomada de subsídios). | Contribuições respondidas |
| **Publicado** | Ato da agência fixa a versão 1.0, a vigência e o prazo de adaptação. Esquema e validador ficam disponíveis para download. | Versão 1.0 |
| **Revisão** | A cada ciclo de auditoria, revise: campos sem uso, alertas recorrentes, novos testes. | Versão 1.x ou 2.0 |

## Versionamento

- **1.0 → 1.1**: mudança compatível. Exemplos: novo campo **opcional**, novo valor num domínio, regra nova só de alerta.
  Arquivos antigos continuam válidos.
- **1.x → 2.0**: mudança que quebra. Exemplos: campo novo obrigatório, mudança de tipo ou de granularidade, regra
  nova de erro. Exige prazo de adaptação e, de preferência, um período aceitando as duas versões.
- Coloque a versão no nome do arquivo ou num campo, para o validador escolher o esquema certo.
- Guarde todas as versões publicadas no repositório. O histórico do Git serve como registro de alterações.

## Papéis

| Papel | Responsabilidade |
|---|---|
| **Dono do padrão** (área de auditoria/fiscalização) | Decide o que entra, com base nos testes. Aprova versões. |
| **Curador de dados** (área de dados/TI) | Mantém esquema, validador e dicionário único de campos. |
| **Jurídico** | Base legal, LGPD e ato de publicação. |
| **Regulados** | Contribuem na consulta e no piloto. Validam antes de enviar. |

## Indicadores do próprio padrão

- **Taxa de rejeição na primeira tentativa** por regulado e por regra. Uma regra que todos violam provavelmente está
  mal explicada.
- **Envios no prazo**: percentual de arquivos aceitos até a data-limite.
- **Campos sem uso**: campos que nenhum teste usou no último ciclo. São candidatos a sair na próxima versão maior.
- **Tempo entre recebimento e análise**: mostra se o dado chega pronto para o uso.

## Reaproveitamento entre agências

Padrões de coleta são bons candidatos a cooperação entre agências: os testes de auditoria de uma agência estadual de
saneamento se parecem com os de outra. Para facilitar:

- use **nomes de campo neutros** e códigos nacionais (IBGE, CNPJ);
- publique os esquemas com licença aberta, como este kit;
- contribua com novos exemplos neste repositório ([CONTRIBUTING.md](../CONTRIBUTING.md)).
