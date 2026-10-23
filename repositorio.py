"""Repositórios do inventário: a mesma interface para gravar em JSON ou em banco SQLite."""

import sqlite3
from abc import ABC, abstractmethod
from pathlib import Path

import persistencia
from modelos import Inventario

ARQ_SCHEMA = Path(__file__).with_name("banco") / "schema.sql"

COLUNAS_ATIVO = (
    "id",
    "tipo",
    "nome",
    "responsavel",
    "setor",
    "descricao",
    "sistema_operacional",
    "endereco_ip",
    "versao_firmware",
)

# SQL fixo; valores sempre por parâmetro (?), nunca concatenados no texto
SQL_UPSERT_ATIVO = """
    INSERT INTO ativo (id, tipo, nome, responsavel, setor, descricao,
                       sistema_operacional, endereco_ip, versao_firmware)
    VALUES (:id, :tipo, :nome, :responsavel, :setor, :descricao,
            :sistema_operacional, :endereco_ip, :versao_firmware)
    ON CONFLICT (id) DO UPDATE SET
        tipo = excluded.tipo, nome = excluded.nome, responsavel = excluded.responsavel,
        setor = excluded.setor, descricao = excluded.descricao,
        sistema_operacional = excluded.sistema_operacional,
        endereco_ip = excluded.endereco_ip, versao_firmware = excluded.versao_firmware
"""
SQL_UPSERT_VULN = """
    INSERT INTO vulnerabilidade (id, ativo_id, descricao, categoria, severidade, status)
    VALUES (:id, :ativo_id, :descricao, :categoria, :severidade, :status)
    ON CONFLICT (id) DO UPDATE SET
        ativo_id = excluded.ativo_id, descricao = excluded.descricao,
        categoria = excluded.categoria, severidade = excluded.severidade, status = excluded.status
"""


class RepositorioInventario(ABC):
    """Onde o inventário é guardado entre execuções."""

    @abstractmethod
    def carregar(self) -> Inventario:
        """Lê todos os ativos com suas vulnerabilidades."""

    @abstractmethod
    def salvar(self, inventario: Inventario) -> None:
        """Grava o estado completo do inventário."""


class RepositorioJson(RepositorioInventario):
    """Arquivo JSON do programa de terminal (delegado a persistencia.py)."""

    def __init__(self, caminho: Path = persistencia.ARQ_JSON):
        self.caminho = caminho

    def carregar(self) -> Inventario:
        return persistencia.carregar(self.caminho)

    def salvar(self, inventario: Inventario) -> None:
        persistencia.salvar(inventario, self.caminho)


class RepositorioSqlite(RepositorioInventario):
    """Banco SQLite com as tabelas de banco/schema.sql, criadas na primeira conexão."""

    def __init__(self, caminho: Path):
        self.caminho = caminho

    def conectar(self) -> sqlite3.Connection:
        """Abre o banco com chaves estrangeiras ligadas e linhas acessíveis por nome."""
        self.caminho.parent.mkdir(parents=True, exist_ok=True)
        conexao = sqlite3.connect(self.caminho)
        conexao.row_factory = sqlite3.Row
        conexao.executescript(ARQ_SCHEMA.read_text(encoding="utf-8"))
        return conexao

    def carregar(self) -> Inventario:
        with self.conectar() as conexao:
            vulns_por_ativo: dict[int, list[dict]] = {}
            for linha in conexao.execute("SELECT * FROM vulnerabilidade ORDER BY id"):
                vulns_por_ativo.setdefault(linha["ativo_id"], []).append(dict(linha))
            linhas_ativos = conexao.execute("SELECT * FROM ativo ORDER BY id").fetchall()
        conexao.close()

        inventario = Inventario()
        for linha in linhas_ativos:
            dados = {campo: valor for campo, valor in dict(linha).items() if valor is not None}
            dados["vulnerabilidades"] = vulns_por_ativo.get(linha["id"], [])
            inventario.adicionar(persistencia.ativo_de_dict(dados))
        return inventario

    def salvar(self, inventario: Inventario) -> None:
        ativos = [persistencia.ativo_para_dict(a) for a in inventario.ativos.values()]
        linhas_ativos = [
            {coluna: dados.get(coluna) for coluna in COLUNAS_ATIVO} for dados in ativos
        ]
        linhas_vulns = [
            {**vuln, "ativo_id": dados["id"]}
            for dados in ativos
            for vuln in dados["vulnerabilidades"]
        ]
        with self.conectar() as conexao:  # uma transação: grava tudo ou nada
            _remover_ausentes(
                conexao,
                "SELECT id FROM vulnerabilidade",
                "DELETE FROM vulnerabilidade WHERE id = ?",
                {v["id"] for v in linhas_vulns},
            )
            _remover_ausentes(
                conexao,
                "SELECT id FROM ativo",
                "DELETE FROM ativo WHERE id = ?",  # ON DELETE CASCADE leva as vulnerabilidades
                {a["id"] for a in linhas_ativos},
            )
            conexao.executemany(SQL_UPSERT_ATIVO, linhas_ativos)
            conexao.executemany(SQL_UPSERT_VULN, linhas_vulns)
        conexao.close()


def _remover_ausentes(
    conexao: sqlite3.Connection, sql_ids: str, sql_delete: str, ids_atuais: set[int]
) -> None:
    """Apaga do banco as linhas cujo id não está mais no inventário."""
    ids_no_banco = {linha["id"] for linha in conexao.execute(sql_ids)}
    conexao.executemany(sql_delete, [(id_,) for id_ in ids_no_banco - ids_atuais])
