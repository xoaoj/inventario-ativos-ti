-- Esquema relacional do inventário (S3_19).
-- Herança em tabela única: os campos específicos de Notebook, Servidor e Roteador são colunas
-- anuláveis de "ativo" (só 3 campos, um por subclasse; uma tabela de atributos exigiria joins
-- e perderia o tipo de cada coluna).

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS ativo (
    id                  INTEGER PRIMARY KEY,
    tipo                TEXT    NOT NULL CHECK (tipo IN ('NOTEBOOK', 'SERVIDOR', 'ROTEADOR',
                                                     'SOFTWARE_LICENCIADO', 'APLICACAO_WEB',
                                                     'BANCO_DE_DADOS')),
    nome                TEXT    NOT NULL UNIQUE COLLATE NOCASE,
    responsavel         TEXT    NOT NULL,
    setor               TEXT    NOT NULL,
    descricao           TEXT    NOT NULL DEFAULT '',
    sistema_operacional TEXT,   -- só NOTEBOOK
    endereco_ip         TEXT,   -- só SERVIDOR
    versao_firmware     TEXT    -- só ROTEADOR
);

CREATE TABLE IF NOT EXISTS vulnerabilidade (
    id         INTEGER PRIMARY KEY,
    ativo_id   INTEGER NOT NULL REFERENCES ativo (id) ON DELETE CASCADE,
    descricao  TEXT    NOT NULL,
    categoria  TEXT    NOT NULL,
    severidade TEXT    NOT NULL CHECK (severidade IN ('baixa', 'media', 'alta', 'critica')),
    status     TEXT    NOT NULL CHECK (status IN ('aberta', 'em tratamento', 'corrigida',
                                                  'aceita como risco'))
);

CREATE INDEX IF NOT EXISTS idx_vulnerabilidade_ativo ON vulnerabilidade (ativo_id);
