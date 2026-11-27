# API REST do inventário (S3_18)

```bash
pip install -r requirements.txt
uvicorn api.app:app --reload            # http://127.0.0.1:8000
```

Documentação interativa gerada pelo FastAPI: `/docs` (Swagger) e `/redoc`. O banco SQLite fica em
`dados/inventario.db`; outro caminho pela variável de ambiente `INVENTARIO_DB`.

## Princípios REST aplicados

- **Recursos com substantivos na URL**: `/ativos` e `/ativos/{id}/vulnerabilidades` (a vulnerabilidade
  é sub-recurso porque só existe dentro de um ativo).
- **O método HTTP diz a ação**: GET lê, POST cria, PUT substitui, PATCH altera parte, DELETE remove.
- **Sem estado no servidor**: cada requisição traz tudo o que precisa; o estado fica no banco.
- **JSON** na entrada e na saída; **códigos de status** padronizados.

## Endpoints

| Método | Caminho | Corpo | Sucesso | Erros |
|---|---|---|---|---|
| GET | `/ativos` (opcional `?tipo=SERVIDOR`) | — | 200 lista | — |
| GET | `/ativos/{id}` | — | 200 ativo | 404 |
| POST | `/ativos` | ativo com `id` | 201 ativo criado | 409 id/nome repetido, 422 inválido |
| PUT | `/ativos/{id}` | ativo sem `id` | 200 ativo | 404, 409 nome repetido, 422 |
| DELETE | `/ativos/{id}` | — | 204 (apaga as vulnerabilidades junto) | 404 |
| GET | `/ativos/{id}/vulnerabilidades` | — | 200 lista | 404 |
| POST | `/ativos/{id}/vulnerabilidades` | vulnerabilidade | 201 criada (id numerado) | 404, 422 |
| PATCH | `/ativos/{id}/vulnerabilidades/{vid}` | `{"status": ...}` | 200 | 404, 422 |
| DELETE | `/ativos/{id}/vulnerabilidades/{vid}` | — | 204 | 404 |

### Campos

**Ativo**: `id` (inteiro > 0, só no POST), `tipo` (`NOTEBOOK`, `SERVIDOR`, `ROTEADOR`,
`SOFTWARE_LICENCIADO`, `APLICACAO_WEB`, `BANCO_DE_DADOS`), `nome`, `responsavel`, `setor`
(obrigatórios, 1–200 caracteres), `descricao` (opcional) e o campo específico do tipo:
`sistema_operacional` (NOTEBOOK), `endereco_ip` (SERVIDOR), `versao_firmware` (ROTEADOR). Na
resposta só aparece o campo específico do tipo do ativo, mais a lista `vulnerabilidades`.

**Vulnerabilidade**: `descricao`, `categoria`, `severidade` (`baixa`, `media`, `alta`, `critica`),
`status` (`aberta` — padrão —, `em tratamento`, `corrigida`, `aceita como risco`).

### Códigos de status usados

| Código | Quando |
|---|---|
| 200 OK | leitura ou alteração bem-sucedida, com corpo |
| 201 Created | recurso criado; o corpo traz o recurso |
| 204 No Content | exclusão bem-sucedida, sem corpo |
| 404 Not Found | ativo ou vulnerabilidade inexistente |
| 409 Conflict | id ou nome/hostname já cadastrado |
| 422 Unprocessable Content | JSON com campo faltando, vazio ou valor fora da lista |

## Exemplos reais

Requisições e respostas capturadas com a API rodando (`python -m exemplos.demo_api`):

```http
POST /ativos
{"tipo": "SERVIDOR", "id": 1, "nome": "srv-web01", "responsavel": "Ana", "setor": "Datacenter", "descricao": "", "endereco_ip": "10.0.0.10"}

201 Created
{"id": 1, "tipo": "SERVIDOR", "nome": "srv-web01", "responsavel": "Ana", "setor": "Datacenter", "descricao": "", "endereco_ip": "10.0.0.10", "vulnerabilidades": []}
```

```http
POST /ativos            (mesmo id outra vez)

409 Conflict
{"detail": "Já existe um ativo com ID 1."}
```

```http
POST /ativos/1/vulnerabilidades
{"descricao": "OpenSSL desatualizado", "categoria": "software", "severidade": "critica"}

201 Created
{"descricao": "OpenSSL desatualizado", "categoria": "software", "severidade": "critica", "status": "aberta", "id": 1}
```

```http
PATCH /ativos/1/vulnerabilidades/1
{"status": "corrigida"}

200 OK
{"descricao": "OpenSSL desatualizado", "categoria": "software", "severidade": "critica", "status": "corrigida", "id": 1}
```

```http
DELETE /ativos/1      ->  204 No Content
GET /ativos/1         ->  404 Not Found   {"detail": "Ativo 1 não encontrado."}
```

Saída completa (inclui 422 e PUT): `docs/evidencias/s3-18-api.txt`.

## Testes

| Tipo | Onde | Como rodar |
|---|---|---|
| Unitários da API (cada rota e cada erro) | `tests/test_api.py` | `python -m pytest tests/test_api.py` |
| Integração ponta a ponta (HTTP → domínio → SQLite real) | `tests/test_api_integracao.py` | `python -m pytest tests/test_api_integracao.py` |
| Coleção Postman com scripts `pm.test` | `docs/postman/inventario.postman_collection.json` | Postman → Import → Run collection (API rodando em `baseUrl`) |
