# MVP — Engenharia de Software para Sistemas Inteligentes

MVP da pós-graduação em Engenharia de Software: um modelo de classificação treinado com scikit-learn em um notebook Colab e servido de forma embarcada por uma aplicação full stack (back-end Flask, front-end HTML, CSS e JavaScript).

O produto classifica um sinal de trânsito do Kepler como planeta confirmado ou falso positivo.

## Estado

| Entregável | Status |
| --- | --- |
| Notebook Colab | Relatório em [`notebook/kepler-exoplanet.ipynb`](notebook/kepler-exoplanet.ipynb), da carga à exportação do modelo |
| Aplicação full stack | Não iniciada |
| Teste automatizado do modelo (PyTest) | Não iniciado |
| Vídeo de apresentação | Não iniciado |

## Verificação

A verificação local exige Python 3.13.

```bash
python3.13 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
make check
```

`make check` roda o ruff, o PyTest, o bandit e o pip-audit. O workflow de CI executa a mesma sequência.

## Notebook

O relatório do modelo está em [`notebook/kepler-exoplanet.ipynb`](notebook/kepler-exoplanet.ipynb). Ele lê a cópia de 09/12/2026 da tabela cumulativa de Kepler Objects of Interest, DOI [10.26133/NEA4](https://doi.org/10.26133/NEA4), pelo arquivo [`data/koi-cumulative-2026-12-09.csv`](data/koi-cumulative-2026-12-09.csv). A célula de carga usa a URL pública dessa cópia. O notebook não consulta o arquivo ao vivo.

A busca de hiperparâmetros, a escolha do modelo e a leitura do teste estão no mesmo arquivo. A exportação grava:

- [`backend/artifacts/model.pkl`](backend/artifacts/model.pkl), o pipeline ajustado no treino
- [`backend/artifacts/model.manifest.json`](backend/artifacts/model.manifest.json), com o SHA-256 desse arquivo
- [`backend/artifacts/model_card.md`](backend/artifacts/model_card.md), a ficha do modelo
- [`data/golden/kepler-exoplanet-golden.csv`](data/golden/kepler-exoplanet-golden.csv), o holdout usado na leitura única

A aplicação ainda não carrega esses arquivos.

## Documentação

- Histórico de mudanças: [`CHANGELOG.md`](CHANGELOG.md)
