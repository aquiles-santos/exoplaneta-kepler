# Ficha do modelo

O pipeline sugere planeta confirmado ou falso positivo para um sinal
de trânsito do Kepler a partir de onze medidas físicas. A disposição
oficial do objeto continua na tabela da NASA.

## Dados

Cópia de 09/12/2026 da tabela cumulativa de Kepler Objects of Interest,
DOI 10.26133/NEA4. Candidatos, linhas com o bloco de atributos vazio e
linhas acima dos tetos físicos ficam fora do treino. O holdout não entra
na busca.

O arquivo `data/golden/kepler-exoplanet-golden.csv` é o holdout
inteiro: 1439 linhas, as onze colunas e `koi_disposition`.
Não há identificador de objeto. A disposição é a da tabela, não um
rótulo novo de especialista.

## Pipeline

- Algoritmo: SVM
- Escala: Padronização
- Hiperparâmetros: C=16.0, class_weight=None, gamma=0.1
- Ajuste: treino inteiro, depois da busca com cinco partições estratificadas
- scikit-learn: 1.6.1

## Desempenho no treino

Média e desvio-padrão amostral das cinco partições da combinação escolhida:

- F1 macro: 0.887711 (desvio 0.003228)
- F1 da classe confirmada: 0.866901 (desvio 0.003515)

O mínimo de implantação é essa média menos o desvio, arredondada para
baixo na terceira casa decimal, e foi fixado antes da leitura do teste.

- F1 macro: 0.884
- F1 da classe confirmada: 0.863

## Leitura única do teste

- F1 macro: 0.887
- F1 da classe confirmada: 0.866

## Integridade

O SHA-256 de `backend/artifacts/model.pkl` é `09a9202aba5dc991fd0e585a4b3de67cc2d16a947751d8f3f008323d558387c4`.
Esta ficha não entra nesse hash.
