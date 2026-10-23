"""Testes dos repositórios JSON e SQLite (mesma interface, resultados iguais)."""

# os nomes dos testes descrevem cada caso; docstring repetiria o nome
# pylint: disable=missing-function-docstring

import sqlite3

import pytest

from exemplos.dados_exemplo import inventario_exemplo
from modelos import StatusVulnerabilidade
from persistencia import ativo_para_dict
from repositorio import RepositorioJson, RepositorioSqlite


def como_dicts(inventario) -> list[dict]:
    return [ativo_para_dict(a) for a in inventario.ativos.values()]


@pytest.fixture(name="repositorio_sqlite")
def fixture_repositorio_sqlite(tmp_path) -> RepositorioSqlite:
    return RepositorioSqlite(tmp_path / "inventario.db")


@pytest.mark.parametrize("fabrica", [RepositorioJson, RepositorioSqlite])
def test_salvar_e_carregar_preserva_tudo(tmp_path, fabrica):
    repositorio = fabrica(tmp_path / "base")
    repositorio.salvar(inventario_exemplo())
    assert como_dicts(repositorio.carregar()) == como_dicts(inventario_exemplo())


def test_banco_novo_comeca_vazio(repositorio_sqlite):
    assert not repositorio_sqlite.carregar().ativos


def test_atualizacao_e_gravada_com_update(repositorio_sqlite):
    repositorio_sqlite.salvar(inventario_exemplo())
    inventario = repositorio_sqlite.carregar()
    inventario.buscar_por_id(1).responsavel = "Beatriz"
    inventario.buscar_por_id(1).vulnerabilidades[0].status = StatusVulnerabilidade.CORRIGIDA
    repositorio_sqlite.salvar(inventario)

    recarregado = repositorio_sqlite.carregar().buscar_por_id(1)
    assert recarregado.responsavel == "Beatriz"
    assert recarregado.vulnerabilidades[0].status is StatusVulnerabilidade.CORRIGIDA


def test_excluir_ativo_apaga_vulnerabilidades_em_cascata(repositorio_sqlite):
    repositorio_sqlite.salvar(inventario_exemplo())
    inventario = repositorio_sqlite.carregar()
    inventario.remover(1)
    repositorio_sqlite.salvar(inventario)

    with sqlite3.connect(repositorio_sqlite.caminho) as conexao:
        orfas = conexao.execute("SELECT COUNT(*) FROM vulnerabilidade WHERE ativo_id = 1")
        assert orfas.fetchone()[0] == 0
        assert conexao.execute("SELECT COUNT(*) FROM ativo").fetchone()[0] == 3


def test_check_do_banco_rejeita_severidade_invalida(repositorio_sqlite):
    repositorio_sqlite.salvar(inventario_exemplo())
    with repositorio_sqlite.conectar() as conexao, pytest.raises(sqlite3.IntegrityError):
        conexao.execute(
            "INSERT INTO vulnerabilidade (ativo_id, descricao, categoria, severidade, status)"
            " VALUES (?, ?, ?, ?, ?)",
            (1, "x", "y", "gravissima", "aberta"),
        )


def test_chave_estrangeira_rejeita_vulnerabilidade_sem_ativo(repositorio_sqlite):
    with repositorio_sqlite.conectar() as conexao, pytest.raises(sqlite3.IntegrityError):
        conexao.execute(
            "INSERT INTO vulnerabilidade (ativo_id, descricao, categoria, severidade, status)"
            " VALUES (?, ?, ?, ?, ?)",
            (99, "x", "y", "alta", "aberta"),
        )
