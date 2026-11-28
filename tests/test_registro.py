"""Logs da API (S4_18)."""
# os nomes dos testes descrevem cada caso; docstring repetiria o nome
# pylint: disable=missing-function-docstring

import logging

import pytest
from fastapi.testclient import TestClient

from api.app import app, obter_repositorio
from repositorio import RepositorioJson


@pytest.fixture(name="cliente")
def fixture_cliente(tmp_path):
    repositorio = RepositorioJson(tmp_path / "inventario.json")
    app.dependency_overrides[obter_repositorio] = lambda: repositorio
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_requisicao_bem_sucedida_vira_linha_info(cliente, caplog):
    with caplog.at_level(logging.INFO, logger="inventario"):
        cliente.get("/saude")
    registro = next(r for r in caplog.records if "GET /saude" in r.getMessage())
    assert registro.levelno == logging.INFO
    assert "-> 200" in registro.getMessage() and "ms)" in registro.getMessage()


def test_erro_do_cliente_vira_warning(cliente, caplog):
    with caplog.at_level(logging.INFO, logger="inventario"):
        cliente.get("/ativos/999")
    registro = next(r for r in caplog.records if "GET /ativos/999" in r.getMessage())
    assert registro.levelno == logging.WARNING
    assert "-> 404" in registro.getMessage()


def test_analise_sem_equipamentos_registra_o_aviso(cliente, caplog):
    with caplog.at_level(logging.INFO, logger="inventario"):
        cliente.get("/riscos")
    assert any("Nenhum equipamento" in r.getMessage() for r in caplog.records)
