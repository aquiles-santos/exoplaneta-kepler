# MVP — Engenharia de Software para Sistemas Inteligentes

MVP da pós-graduação em Engenharia de Software: um modelo de classificação treinado com scikit-learn em um notebook Colab e servido de forma embarcada por uma aplicação full stack (back-end Flask, front-end HTML, CSS e JavaScript).

O produto classifica um sinal de trânsito do Kepler como planeta confirmado ou falso positivo.

## Estado

| Entregável | Status |
| --- | --- |
| Notebook Colab | Não iniciado |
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

## Documentação

- Histórico de mudanças: [`CHANGELOG.md`](CHANGELOG.md)
