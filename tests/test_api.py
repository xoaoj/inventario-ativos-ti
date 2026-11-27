"""Testes do CRUD da API REST com o TestClient do FastAPI e um banco SQLite temporário."""

# os nomes dos testes descrevem cada caso; docstring repetiria o nome
# pylint: disable=missing-function-docstring

import pytest
from fastapi.testclient import TestClient

from api.app import app, obter_repositorio
from repositorio import RepositorioSqlite

SERVIDOR = {
    "id": 1,
    "tipo": "SERVIDOR",
    "nome": "srv-web01",
    "responsavel": "Ana",
    "setor": "Datacenter",
    "endereco_ip": "10.0.0.10",
}
VULNERABILIDADE = {
    "descricao": "OpenSSL desatualizado",
    "categoria": "software",
    "severidade": "critica",
}


@pytest.fixture(name="cliente")
def fixture_cliente(tmp_path):
    repositorio = RepositorioSqlite(tmp_path / "api.db")
    app.dependency_overrides[obter_repositorio] = lambda: repositorio
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture(name="com_servidor")
def fixture_com_servidor(cliente):
    assert cliente.post("/ativos", json=SERVIDOR).status_code == 201
    return cliente


def test_criar_devolve_201_e_so_o_campo_do_tipo(cliente):
    resposta = cliente.post("/ativos", json=SERVIDOR)
    assert resposta.status_code == 201
    corpo = resposta.json()
    assert corpo["endereco_ip"] == "10.0.0.10"
    assert "sistema_operacional" not in corpo
    assert corpo["vulnerabilidades"] == []


@pytest.mark.parametrize("campo, valor", [("id", 1), ("nome", "SRV-WEB01")])
def test_id_ou_nome_repetido_devolve_409(com_servidor, campo, valor):
    outro = {**SERVIDOR, "id": 2, "nome": "outro", campo: valor}
    assert com_servidor.post("/ativos", json=outro).status_code == 409


@pytest.mark.parametrize(
    "alteracao",
    [{"tipo": "IMPRESSORA"}, {"nome": ""}, {"id": 0}, {"id": "um"}],
)
def test_dados_invalidos_devolvem_422(cliente, alteracao):
    assert cliente.post("/ativos", json={**SERVIDOR, **alteracao}).status_code == 422


def test_listar_e_filtrar_por_tipo(com_servidor):
    notebook = {"id": 2, "tipo": "notebook", "nome": "nb01", "responsavel": "C", "setor": "RH"}
    com_servidor.post("/ativos", json=notebook)
    assert len(com_servidor.get("/ativos").json()) == 2
    filtrados = com_servidor.get("/ativos", params={"tipo": "SERVIDOR"}).json()
    assert [a["nome"] for a in filtrados] == ["srv-web01"]


def test_obter_inexistente_devolve_404(cliente):
    assert cliente.get("/ativos/99").status_code == 404


def test_put_substitui_dados_e_mantem_vulnerabilidades(com_servidor):
    com_servidor.post("/ativos/1/vulnerabilidades", json=VULNERABILIDADE)
    novo = {
        "tipo": "ROTEADOR",
        "nome": "rt-borda",
        "responsavel": "Bruno",
        "setor": "Rede",
        "versao_firmware": "2.1",
    }
    resposta = com_servidor.put("/ativos/1", json=novo)
    assert resposta.status_code == 200
    corpo = com_servidor.get("/ativos/1").json()
    assert (corpo["tipo"], corpo["nome"], corpo["versao_firmware"]) == (
        "ROTEADOR",
        "rt-borda",
        "2.1",
    )
    assert len(corpo["vulnerabilidades"]) == 1


def test_put_inexistente_devolve_404(cliente):
    dados = {k: v for k, v in SERVIDOR.items() if k != "id"}
    assert cliente.put("/ativos/5", json=dados).status_code == 404


def test_delete_devolve_204_e_depois_404(com_servidor):
    assert com_servidor.delete("/ativos/1").status_code == 204
    assert com_servidor.get("/ativos/1").status_code == 404
    assert com_servidor.delete("/ativos/1").status_code == 404


def test_crud_de_vulnerabilidades(com_servidor):
    criada = com_servidor.post("/ativos/1/vulnerabilidades", json=VULNERABILIDADE)
    assert criada.status_code == 201
    assert criada.json() == {**VULNERABILIDADE, "id": 1, "status": "aberta"}

    alterada = com_servidor.patch("/ativos/1/vulnerabilidades/1", json={"status": "corrigida"})
    assert alterada.json()["status"] == "corrigida"
    assert com_servidor.get("/ativos/1/vulnerabilidades").json()[0]["status"] == "corrigida"

    assert com_servidor.delete("/ativos/1/vulnerabilidades/1").status_code == 204
    assert com_servidor.get("/ativos/1/vulnerabilidades").json() == []


def test_vulnerabilidade_inexistente_ou_invalida(com_servidor):
    assert (
        com_servidor.patch("/ativos/1/vulnerabilidades/9", json={"status": "corrigida"}).status_code
        == 404
    )
    assert com_servidor.post("/ativos/9/vulnerabilidades", json=VULNERABILIDADE).status_code == 404
    invalida = {**VULNERABILIDADE, "severidade": "gravissima"}
    assert com_servidor.post("/ativos/1/vulnerabilidades", json=invalida).status_code == 422
