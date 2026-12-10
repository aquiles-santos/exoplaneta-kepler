# MVP — Engenharia de Software para Sistemas Inteligentes

MVP da pós-graduação em Engenharia de Software: um modelo de classificação treinado com scikit-learn em um notebook Colab e servido de forma embarcada por uma aplicação full stack (back-end Flask, front-end HTML, CSS e JavaScript).

O produto classifica um sinal de trânsito do Kepler como planeta confirmado ou falso positivo.

## Estado

| Entregável | Status |
| --- | --- |
| Notebook Colab | Parte 1 no arquivo [`notebook/kepler-exoplanet.ipynb`](notebook/kepler-exoplanet.ipynb): carga, limpeza, holdout e baseline. A otimização e a exportação ainda não estão nesse arquivo |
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

## Documentação

- Histórico de mudanças: [`CHANGELOG.md`](CHANGELOG.md)
