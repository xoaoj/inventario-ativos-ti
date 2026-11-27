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

O primeiro commit desta branch (S3_16) usa um array `ATIVOS_SIMULADOS`; o seguinte (S3_17) troca
essa fonte pela API, sem mudar a parte de tela.

## JavaScript assíncrono e consumo de APIs (S3_17)

| Conceito | Onde em `web/app.js` |
|---|---|
| Promise criada à mão | `esperar(ms)` — `new Promise(resolve => setTimeout(resolve, ms))`, usada no intervalo entre tentativas |
| `async`/`await` | `requisitar`, `carregarAtivos`, `cadastrarAtivo`, `excluirAtivo`, `consultarCve` |
| Fetch API | `requisitar(url, { metodo, corpo })` — GET, POST (JSON) e DELETE |
| JSON | `resposta.json()` na leitura, `JSON.stringify` no envio |
| Tempo limite | `AbortController` cancela o `fetch` depois de 5 s |
| Tratamento de erros | `ErroHttp` (status ≠ 2xx, com a mensagem `detail` da API), falta de rede (`TypeError`) e tempo esgotado (`AbortError`) viram mensagem na tela; `comNovasTentativas` repete só falhas de rede |
| Front-end + back-end integrados | cadastro (POST `/ativos`), listagem (GET `/ativos`), exclusão (DELETE `/ativos/{id}`) |
| API pública | painel "Consultar CVE": GET em `https://cve.circl.lu/api/cve/<id>` (CIRCL, sem chave, com CORS liberado) e mostra a descrição |

### Callback × async/await (exercício 2)

Com callbacks encadeados (`.then`):

```js
fetch("/ativos")
  .then((resposta) => resposta.json())
  .then((ativos) => { estado.ativos = ativos; renderizar(); })
  .catch((erro) => mostrarMensagem(erro.message, true));
```

O mesmo com `async`/`await` (como está no código) — lê de cima para baixo, e o erro é tratado com
`try`/`catch` comum:

```js
async function carregarAtivos() {
  try {
    estado.ativos = await requisitar("/ativos");
    renderizar();
  } catch (erro) {
    mostrarMensagem(erro.message, true);
  }
}
```

## O que testar na página

1. Com a lista vazia aparece "Nenhum ativo cadastrado ainda".
2. Cadastrar um **Servidor**: o campo "Endereço IP" aparece; ao trocar o tipo para Notebook vira
   "Sistema operacional"; para Banco de dados some.
3. Cadastrar o mesmo id de novo: mensagem vermelha "Já cadastrado: Já existe um ativo com ID …"
   (resposta 409 da API).
4. Deixar o nome em branco: mensagem com o erro de validação 422 vindo da API.
5. Filtrar por tipo e digitar parte do nome: a grade se atualiza sem recarregar.
6. Excluir um ativo: confirmação, e o cartão some.
7. Parar o `uvicorn` e clicar "Recarregar da API": após 3 tentativas aparece "Sem conexão com o
   servidor".
8. Estreitar a janela para menos de 700 px: o layout vira uma coluna.
9. Consultar `CVE-2014-0160` (Heartbleed): aparece a descrição oficial; sem internet, aparece
   "Falha na consulta".

Evidência das requisições feitas com o servidor rodando: `docs/evidencias/s3-16-17-web.txt`.
