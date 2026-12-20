# Changelog

Todas as mudanças relevantes deste projeto são registradas aqui.

O formato segue [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/) e o versionamento segue [SemVer](https://semver.org/lang/pt-BR/).

## [Unreleased]

### Adicionado

- Link do vídeo de apresentação no README.

## [1.0.0] - 2026-12-11

### Adicionado

- Instruções de execução no README: clone, formulário, notebook no Colab e a linha JSON de cada requisição.
- A documentação da API informa a versão 1.0.0.
- Formulário de triagem com onze medidas, três exemplos da tabela de 09/12/2026, classe sugerida e histórico. A classe aparece mesmo quando o modelo não informa probabilidade.
- Gate PyTest do modelo no golden dataset. O F1 macro mínimo é 0,884 e o F1 da classe confirmada mínimo é 0,863. A falha entra no `make check` e no workflow.
- API Flask com carga verificada do modelo, predição, histórico em SQLite, erros padronizados e log por requisição.
- Busca de hiperparâmetros dos quatro algoritmos, comparação, escolha do modelo e leitura única do conjunto de teste.
- Pipeline exportado, manifesto com SHA-256, ficha do modelo e golden dataset do holdout.
- Cópia de 09/12/2026 da tabela cumulativa de Kepler Objects of Interest.
- Notebook com carga por URL, análise exploratória, holdout estratificado e baseline dos quatro algoritmos.
- Estrutura de pastas do notebook, dos dados, do back-end e do front-end.
- Dependências com versão fixada e o comando `make check` (ruff, PyTest, bandit e pip-audit).
- Workflow de integração contínua com a mesma sequência do `make check`.
- Template de pull request com rastreabilidade e Definition of Done.
- Changelog no formato Keep a Changelog.

[Unreleased]: https://github.com/aquiles-santos/exoplaneta-kepler/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/aquiles-santos/exoplaneta-kepler/releases/tag/v1.0.0
