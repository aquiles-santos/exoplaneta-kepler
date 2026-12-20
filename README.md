# MVP — Engenharia de Software para Sistemas Inteligentes

MVP da pós-graduação em Engenharia de Software: um modelo de classificação treinado com scikit-learn em um notebook Colab e servido de forma embarcada por uma aplicação full stack (back-end Flask, front-end HTML, CSS e JavaScript).

O produto classifica um sinal de trânsito do Kepler como planeta confirmado ou falso positivo.

## Executar

O projeto pede Python 3.13.

```bash
git clone https://github.com/aquiles-santos/exoplaneta-kepler.git
cd exoplaneta-kepler
python3.13 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m backend.app
```

Abra `http://127.0.0.1:5000` no navegador. O formulário de triagem sai desse endereço. A documentação interativa fica em `http://127.0.0.1:5000/openapi`.

`POST /predict` classifica as onze medidas. `GET /predictions` lista o histórico da mais recente para a mais antiga. `GET /health` informa se o modelo carregou e qual é a versão dele.

Cada requisição escreve uma linha JSON na saída padrão, com identificador, método, rota, status, latência em milissegundos e versão do modelo. A linha não inclui as onze medidas nem a classe.

Se o SHA-256 do arquivo não for o do manifesto, ou se a versão instalada do scikit-learn não for a 1.6.1, o processo encerra sem atender requisição e registra o motivo.

| Variável | Padrão |
| --- | --- |
| `HOST` | `127.0.0.1` |
| `PORT` | `5000` |
| `MODEL_PATH` | `backend/artifacts/model.pkl` |
| `MODEL_MANIFEST_PATH` | `backend/artifacts/model.manifest.json` |
| `DATABASE_URL` | `sqlite:///backend/predictions.db` |
| `CORS_ORIGINS` | `http://127.0.0.1:5000` |

O arquivo do histórico fica de fora do git. O formulário sai do mesmo processo, na origem configurada em `CORS_ORIGINS`.

## Verificação

Com o ambiente acima ativo, na raiz do repositório:

```bash
make check
```

`make check` roda o ruff, o PyTest, o bandit e o pip-audit. O workflow de CI executa a mesma sequência.

O PyTest inclui o gate em `backend/tests/model`. Ele carrega o pipeline exportado pelo mesmo verificador da API, mede o golden dataset e falha se o F1 macro ficar abaixo de 0,884 ou se o F1 da classe confirmada ficar abaixo de 0,863. `make model-gate` imprime o valor medido e o mínimo. A falha deixa o `make check` e o workflow vermelhos.

## Notebook

O relatório do modelo está em [`notebook/kepler-exoplanet.ipynb`](notebook/kepler-exoplanet.ipynb). No Colab, abra [esta cópia do GitHub](https://colab.research.google.com/github/aquiles-santos/exoplaneta-kepler/blob/main/notebook/kepler-exoplanet.ipynb) e use "Executar tudo".

O notebook lê a cópia de 09/12/2026 da tabela cumulativa de Kepler Objects of Interest, DOI [10.26133/NEA4](https://doi.org/10.26133/NEA4), pelo arquivo [`data/koi-cumulative-2026-12-09.csv`](data/koi-cumulative-2026-12-09.csv). A célula de carga usa a URL pública dessa cópia. O notebook não consulta o arquivo ao vivo.

A busca de hiperparâmetros, a escolha do modelo e a leitura do teste estão no mesmo arquivo. A exportação grava:

- [`backend/artifacts/model.pkl`](backend/artifacts/model.pkl), o pipeline ajustado no treino
- [`backend/artifacts/model.manifest.json`](backend/artifacts/model.manifest.json), com o SHA-256 desse arquivo
- [`backend/artifacts/model_card.md`](backend/artifacts/model_card.md), a ficha do modelo
- [`data/golden/kepler-exoplanet-golden.csv`](data/golden/kepler-exoplanet-golden.csv), o holdout usado na leitura única

O back-end carrega esse par na subida, depois de conferir o SHA-256.

## Vídeo

A demonstração de 2:52 mostra o formulário, a chamada ao back-end, o resultado e o gate: [YouTube](https://www.youtube.com/watch?v=lmXs8sDtXW8).

## Estado

| Entregável | Status |
| --- | --- |
| Notebook Colab | Relatório em [`notebook/kepler-exoplanet.ipynb`](notebook/kepler-exoplanet.ipynb), da carga à exportação do modelo |
| Aplicação full stack | Formulário e API locais. A tela abre em `http://127.0.0.1:5000` |
| Teste automatizado do modelo (PyTest) | Gate em [`backend/tests/model`](backend/tests/model), executado pelo `make check` |
| Vídeo de apresentação | [YouTube](https://www.youtube.com/watch?v=lmXs8sDtXW8), 2:52 |

## Documentação

- Histórico de mudanças: [`CHANGELOG.md`](CHANGELOG.md)
