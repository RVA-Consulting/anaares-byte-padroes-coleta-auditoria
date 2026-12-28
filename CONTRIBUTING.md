# Como contribuir

Este kit fica melhor com exemplos de mais setores e agências. Toda contribuição é bem-vinda.

## Ideias de contribuição

- **Novo exemplo** de outro setor: gás canalizado, transporte intermunicipal, resíduos sólidos, perdas de água,
  atendimento comercial, ouvidoria.
- **Lição nova** de dados abertos para o [docs/04-licoes-dados-abertos.md](docs/04-licoes-dados-abertos.md).
- **Melhoria no validador**, como novos tipos de regra. Mantenha o uso só da biblioteca padrão do Python.
- **Correções** de texto, de norma citada ou de link.

## Como montar um novo exemplo

1. Crie uma pasta em `exemplos/<setor>-<tema>/`.
2. Inclua `README.md`, `matriz.csv`, `ficha.md`, um ou mais `esquema-*.json`, uma amostra válida, uma amostra com
   erros e, de preferência, um `teste_auditoria.py`.
3. **Use apenas dados fictícios.** Nunca inclua dados reais de regulados, consumidores ou pessoas.
4. Adicione os arquivos ao `TestExemplos.CASOS` em [ferramentas/test_validar.py](ferramentas/test_validar.py).
5. Rode `python3 -m unittest discover ferramentas` e abra um pull request.

## Estilo

- Português claro, frases curtas, sem jargão quando houver palavra comum.
- Cite normas com número, ano e o aviso de conferir a versão vigente.
- Todo campo de esquema precisa aparecer na matriz teste → dado do exemplo.
