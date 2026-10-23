# Interface web (S3_16 e S3_17)

```bash
pip install -r requirements.txt
uvicorn api.app:app --reload
```

Abra `http://127.0.0.1:8000/` (redireciona para `/app/`). A própria API serve os arquivos de
`web/` em `/app`, então página e API estão na mesma origem e o navegador não exige CORS.

| Arquivo | Papel |
|---|---|
| `web/index.html` | estrutura: formulário de cadastro, filtros, `<template>` do cartão de ativo |
| `web/estilos.css` | tema em variáveis CSS (`:root`, inclusive modo escuro), layout em CSS Grid, media query para celular |
| `web/app.js` | dados (arrays e objetos), filtros com `filter`, cartões com `map`, eventos dos formulários |

## Front-end (S3_16)

- **CSS Grid**: `.layout` usa `grid-template-areas` (barra lateral + lista) e `.grade-ativos` usa
  `repeat(auto-fill, minmax(240px, 1fr))`, que decide sozinho quantas colunas de cartões cabem.
- **Responsivo**: abaixo de 700 px (`@media (max-width: 700px)`) vira uma coluna, com a lista
  primeiro.
- **Variáveis CSS**: cores, raio e espaçamento em `:root`; o modo escuro só redefine as variáveis.
- **Dados dinâmicos**: a lista é um array de objetos; `filter` aplica os filtros, `map` cria um
  cartão por ativo, `flatMap` + `filter` contam as vulnerabilidades abertas.
- **Segurança**: o texto vindo dos dados entra com `textContent`, nunca `innerHTML` — um nome de
  ativo como `<img onerror=...>` aparece como texto e não executa (evita XSS).
