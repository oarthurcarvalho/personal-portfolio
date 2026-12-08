---
titulo: All Insurance — cross-sell de seguro auto
resumo: Como transformar a base de clientes do plano de saúde em uma lista de ligações ordenada pela chance de compra do seguro auto.
categoria: Machine Learning
ano: 2026
status: Concluído
stack: Python, Pandas, Scikit-Learn
github: https://github.com/oarthurcarvalho/all-insurance
demo:
capa: img/capas/allinsurance.svg
---

<!--
  RASCUNHO: os textos entre [colchetes] e os códigos são exemplos.
  Troque pelos dados, trechos e gráficos reais do repositório.
-->

## Introdução

A All Insurance já vende plano de saúde e quer oferecer um novo produto, o **seguro auto**, para a mesma base de clientes. A oferta é feita por telefone, e o time de vendas tem capacidade limitada de ligações: não dá para ligar para todo mundo.

Neste projeto construí um modelo que estima a chance de cada cliente se interessar pelo seguro auto e devolve uma **lista ordenada por propensão**. Com ela, o time começa pelas ligações com maior chance de conversão.

## O problema de negócio

- **Quem:** clientes atuais do plano de saúde.
- **O quê:** prever o interesse no seguro auto.
- **Restrição:** o time consegue fazer [N] ligações no período.
- **Entrega:** uma lista ranqueada e uma estimativa de quantos interessados o time alcança com essas ligações.

> **Por que não usar acurácia?** A maioria dos clientes não tem interesse. Um modelo que responde "não" para todo mundo teria acurácia alta e seria inútil para o time de vendas. Por isso o projeto é avaliado com métricas de ranqueamento.

## Os dados

[Descreva a origem dos dados, o período, o tamanho da base e as principais variáveis.]

```python
import pandas as pd

df = pd.read_csv("data/raw/train.csv")
print(df.shape)

# proporção de clientes interessados
df["response"].value_counts(normalize=True)
```

## Abordagem

### 1. Análise exploratória

[Hipóteses de negócio validadas e principais achados.]

### 2. Preparação dos dados

[Encoding, normalização e seleção de variáveis.]

### 3. Modelagem

Trato o problema como classificação binária, mas o que importa é a **ordem** das probabilidades, não o limiar de corte. Por isso avalio os modelos com precisão e recall no topo da lista (`precision@k` e `recall@k`).

```python
import numpy as np


def precision_at_k(y_true, y_score, k):
    """Fração de interessados entre os k clientes com maior propensão."""
    ordem = np.argsort(y_score)[::-1][:k]
    return np.asarray(y_true)[ordem].mean()


def recall_at_k(y_true, y_score, k):
    """Fração de todos os interessados capturada nos k primeiros da lista."""
    y_true = np.asarray(y_true)
    ordem = np.argsort(y_score)[::-1][:k]
    return y_true[ordem].sum() / y_true.sum()
```

### 4. Lista de ligações

Com o modelo final, cada cliente recebe uma propensão e a base é ordenada do maior para o menor:

```python
proba = modelo.predict_proba(X_novos)[:, 1]

lista = (
    clientes.assign(propensao=proba)
    .sort_values("propensao", ascending=False)
    .reset_index(drop=True)
)

lista.head(N_LIGACOES).to_csv("lista_ligacoes.csv", index=False)
```

![Capa do projeto|70%](img/capas/allinsurance.svg "Exemplo de imagem a 70% da largura, com legenda. Troque pelo gráfico de ganho acumulado do modelo.")

## Resultados

| Métrica | Valor |
|---|---|
| Precision@k | [preencher] |
| Recall@k | [preencher] |
| Interessados alcançados com [N] ligações | [preencher] |

## Próximos passos

- [Próximo passo 1]
- [Próximo passo 2]

## Links

- [Código no GitHub](https://github.com/oarthurcarvalho/all-insurance)
