---
titulo: Como escrever um artigo
resumo: Guia de referência para os artigos do portfólio. Cada recurso aparece renderizado e, logo abaixo, o Markdown que o gera.
categoria: Guia
ano: 2026
status: Referência
stack: Markdown
github:
demo:
capa:
---

## Onde fica cada coisa

- Cada artigo é um arquivo `.md` dentro da pasta `artigos/`.
- O nome do arquivo é o *slug*: `artigos/all-insurance.md` abre em `artigo.html?p=all-insurance`.
- No `index.html`, preencha `article: 'all-insurance'` no projeto para o botão **Ler artigo completo** aparecer no modal.
- Imagens podem ficar em `img/artigos/<slug>/`.

## Cabeçalho do arquivo

Todo artigo começa com um bloco entre `---`. Ele preenche o título, o resumo, as etiquetas, a stack, os botões e a capa. Deixe em branco o que não usar.

````markdown
---
titulo: All Insurance — cross-sell de seguro auto
resumo: Uma frase que resume o projeto.
categoria: Machine Learning
ano: 2026
status: Concluído
stack: Python, Pandas, Scikit-Learn
github: https://github.com/oarthurcarvalho/all-insurance
demo: https://link-da-demo
capa: img/capas/allinsurance.svg
---
````

## Texto

Parágrafos normais, **negrito**, *itálico*, `código no meio do texto` e [links](https://github.com/oarthurcarvalho).

````markdown
Parágrafos normais, **negrito**, *itálico*, `código no meio do texto` e [links](https://github.com/oarthurcarvalho).
````

Títulos: use `##` para seções e `###` para subseções. O `#` fica reservado para o título do artigo, que vem do cabeçalho.

## Código

Abra o bloco com três crases e o nome da linguagem. O realce funciona para `python`, `sql`, `bash`, `r`, `json`, `yaml` e outras linguagens comuns. Todo bloco ganha um botão **Copiar**.

```python
from sklearn.ensemble import RandomForestClassifier

modelo = RandomForestClassifier(n_estimators=300, random_state=42)
modelo.fit(X_treino, y_treino)
proba = modelo.predict_proba(X_teste)[:, 1]  # probabilidade da classe 1
```

```sql
SELECT seller_id,
       COUNT(DISTINCT order_id) AS pedidos,
       MAX(order_date)          AS ultima_venda
FROM vendas
GROUP BY seller_id
HAVING COUNT(DISTINCT order_id) >= 5;
```

````markdown
```python
modelo.fit(X_treino, y_treino)
```
````

## Imagens com tamanho

Coloque o tamanho depois de uma barra `|` no texto alternativo: em porcentagem da largura do texto ou em pixels. O texto entre aspas vira **legenda**.

![Imagem a 45%|45%](img/capas/olist.svg "45% da largura, com legenda")

````markdown
![Imagem a 45%|45%](img/capas/olist.svg "45% da largura, com legenda")
````

![Imagem com 320 pixels|320](img/capas/baywheels.svg)

````markdown
![Imagem com 320 pixels|320](img/capas/baywheels.svg)
````

Sem tamanho, a imagem ocupa a largura do texto:

![Largura total](img/capas/brawl.svg)

````markdown
![Largura total](img/capas/brawl.svg)
````

## Destaques

> **Nota:** use citação (`>`) para chamar atenção para uma decisão, um cuidado ou um aprendizado.

````markdown
> **Nota:** use citação (`>`) para chamar atenção para uma decisão.
````

## Listas

1. Coleta
2. Limpeza
3. Modelagem
   - validação cruzada
   - ajuste de hiperparâmetros

- [x] Modelo treinado
- [ ] Deploy

````markdown
1. Coleta
2. Limpeza

- [x] Modelo treinado
- [ ] Deploy
````

## Tabelas

| Modelo | Precision@k | Recall@k |
|---|---|---|
| Baseline | [valor] | [valor] |
| Modelo final | [valor] | [valor] |

````markdown
| Modelo | Precision@k | Recall@k |
|---|---|---|
| Baseline | [valor] | [valor] |
````

## HTML direto

Se precisar de algo que o Markdown não faz, como duas imagens lado a lado, escreva HTML no meio do texto:

````markdown
<div style="display:flex; gap:16px">
  <img src="img/artigos/meu-projeto/antes.png" alt="Antes" style="width:50%">
  <img src="img/artigos/meu-projeto/depois.png" alt="Depois" style="width:50%">
</div>
````
