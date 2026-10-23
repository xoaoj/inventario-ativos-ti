# Backend e persistência relacional (S3_19)

## Modelo entidade-relacionamento

```mermaid
erDiagram
    ATIVO ||--o{ VULNERABILIDADE : "possui"
    ATIVO {
        INTEGER id PK
        TEXT tipo "CHECK: NOTEBOOK, SERVIDOR, ROTEADOR, ..."
        TEXT nome UK "único, sem diferenciar maiúsculas"
        TEXT responsavel
        TEXT setor
        TEXT descricao
        TEXT sistema_operacional "só NOTEBOOK"
        TEXT endereco_ip "só SERVIDOR"
        TEXT versao_firmware "só ROTEADOR"
    }
    VULNERABILIDADE {
        INTEGER id PK
        INTEGER ativo_id FK "ON DELETE CASCADE"
        TEXT descricao
        TEXT categoria
        TEXT severidade "CHECK: baixa, media, alta, critica"
        TEXT status "CHECK: aberta, em tratamento, corrigida, aceita como risco"
    }
```

Um ativo tem zero ou mais vulnerabilidades; uma vulnerabilidade pertence a exatamente um ativo.
Script: `banco/schema.sql` (criado automaticamente na primeira conexão).

**Herança em tabela única.** As subclasses `Notebook`, `Servidor` e `Roteador` têm um campo
próprio cada; viraram colunas anuláveis da tabela `ativo`. Com só três campos isso é mais simples
que uma tabela por subclasse (joins em toda leitura) ou uma tabela chave-valor (perde o tipo e a
validação de cada coluna). O campo `tipo` diz qual classe Python recriar.

**Integridade garantida pelo banco**, não só pelo Python: `PRIMARY KEY`, `UNIQUE` no nome,
`CHECK` nos valores de tipo/severidade/status, `FOREIGN KEY ... ON DELETE CASCADE` (com
`PRAGMA foreign_keys = ON`, que o SQLite exige por conexão).

## Camada de repositório

`repositorio.py` define a abstração `RepositorioInventario` (`carregar()` / `salvar()`) com duas
implementações:

| Classe | Onde grava | Usada por |
|---|---|---|
| `RepositorioJson` | `dados/inventario.json` (delegado a `persistencia.py`) | programa de terminal |
| `RepositorioSqlite` | `dados/inventario.db` (ou `INVENTARIO_DB`) | API REST |

`RepositorioSqlite.salvar` grava numa única transação: `DELETE` dos ids que saíram do inventário,
`INSERT ... ON CONFLICT (id) DO UPDATE` (insere os novos e atualiza os existentes). Todos os
valores vão por parâmetro (`?` / `:nome`), nunca concatenados no SQL — proteção contra SQL
injection.

## API

`api/app.py` (FastAPI) expõe o CRUD sobre o SQLite; detalhes dos endpoints em `docs/api.md`.

```bash
pip install -r requirements.txt
uvicorn api.app:app --reload        # http://127.0.0.1:8000/docs
```

## Consultas executadas

`python -m exemplos.demo_banco` cria um banco temporário com o inventário de exemplo e executa
`banco/consultas_exemplo.sql` (SELECT com JOIN, SELECT com GROUP BY, INSERT, UPDATE, DELETE em
cascata). Saída real: `docs/evidencias/s3-19-sql.txt`.

## Testes

`tests/test_repositorio.py` (ida e volta nos dois repositórios, UPDATE, cascata, CHECK e chave
estrangeira) e `tests/test_api.py` (CRUD da API com `TestClient`).
