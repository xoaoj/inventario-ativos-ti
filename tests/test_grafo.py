"""Grafo de dependências (S4_10): DFS para ciclos, BFS para quem herda o risco."""
# os nomes dos testes descrevem cada caso; docstring repetiria o nome
# pylint: disable=missing-function-docstring

import pytest
from fastapi.testclient import TestClient

import acoes_risco
from api.app import app, obter_repositorio
from repositorio import RepositorioJson
from risco.analise import analisar
from risco.grafo import afetados_por, encontrar_ciclo, grafo_de_dependencias

SRV, RT, NB, DB = 1, 2, 3, 4  # ids do inventário de exemplo


@pytest.fixture(name="inventario")
def fixture_inventario(inventario_com_dependencias):
    """Cadeia rt-borda → srv-web01 → nb-financeiro (cada um herda do anterior)."""
    return inventario_com_dependencias


def test_grafo_aponta_de_quem_depende_para_a_origem(inventario):
    assert grafo_de_dependencias(inventario) == {SRV: [RT], RT: [], NB: [SRV], DB: []}


def test_cadeia_sem_ciclo(inventario):
    assert not encontrar_ciclo(inventario)


def test_dfs_encontra_ciclo_permitido_pelas_regras(inventario):
    # roteador passa a depender do notebook: rt → nb → srv → rt, cada linha ainda soma < 1
    inventario.definir_dependencia(RT, NB, 0.2)
    ciclo = encontrar_ciclo(inventario)
    assert ciclo[0] == ciclo[-1]
    assert set(ciclo) == {SRV, RT, NB}
    analise = analisar(inventario)
    assert analise.invertivel and analise.ciclo == ciclo


def test_bfs_lista_quem_herda_em_ordem_de_distancia(inventario):
    assert afetados_por(inventario, RT) == [SRV, NB]
    assert not afetados_por(inventario, NB)


def test_aviso_de_singular_mostra_o_ciclo(inventario):
    # gravado sem a validação do cadastro: cada peso < 1, mas cada linha soma 1 → I − A singular
    inventario.buscar_por_id(SRV).dependencias = {RT: 0.5, NB: 0.5}
    inventario.buscar_por_id(RT).dependencias = {SRV: 0.5, NB: 0.5}
    inventario.buscar_por_id(NB).dependencias = {SRV: 0.5, RT: 0.5}
    analise = analisar(inventario)
    assert not analise.invertivel
    assert "O risco circula no ciclo" in analise.aviso


def test_menu_informa_dependencia_circular_e_alcance(inventario, monkeypatch, capsys):
    respostas = iter(["2", "3", "20"])  # roteador recebe 20% do risco do notebook
    monkeypatch.setattr("builtins.input", lambda _mensagem="": next(respostas))
    acoes_risco.cadastrar_dependencia(inventario)
    acoes_risco.consultar_riscos(inventario)
    saida = capsys.readouterr().out
    assert "O risco de 3 agora chega a: 2, 1" in saida
    assert "Dependência circular" in saida


def test_api_lista_afetados(inventario, tmp_path):
    repositorio = RepositorioJson(tmp_path / "inventario.json")
    repositorio.salvar(inventario)
    app.dependency_overrides[obter_repositorio] = lambda: repositorio
    try:
        cliente = TestClient(app)
        assert cliente.get(f"/ativos/{RT}/afetados").json() == {"origem": RT, "afetados": [SRV, NB]}
        assert cliente.get("/ativos/999/afetados").status_code == 404
        assert cliente.get("/riscos").json()["ciclo"] == []
    finally:
        app.dependency_overrides.clear()
