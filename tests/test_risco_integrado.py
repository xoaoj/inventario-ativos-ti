"""Requisito 4 do Trabalho 02: dependências persistidas e risco próprio/efetivo na aplicação."""
# os nomes dos testes descrevem cada caso; docstring repetiria o nome
# pylint: disable=missing-function-docstring,missing-class-docstring

import json

import pytest
from fastapi.testclient import TestClient

import acoes_risco
import persistencia
from api.app import app, obter_repositorio
from exemplos.dados_exemplo import inventario_exemplo
from repositorio import RepositorioJson
from risco.analise import analisar

SRV, RT, NB, DB = 1, 2, 3, 4  # ids do inventário de exemplo


@pytest.fixture(name="inventario")
def fixture_inventario():
    """Cenário resolvido à mão em docs/modelo-risco.md: servidor herda 50% do roteador e o
    notebook herda 30% do servidor."""
    inventario = inventario_exemplo()
    inventario.definir_dependencia(SRV, RT, 0.5)
    inventario.definir_dependencia(NB, SRV, 0.3)
    return inventario


def riscos(analise):
    """(próprio, efetivo) de cada equipamento, em ordem de id, numa lista plana."""
    return [valor for e in analise.equipamentos for valor in (e.proprio, e.efetivo)]


def test_risco_proprio_e_efetivo_conferem_com_a_conta_a_mao(inventario):
    analise = analisar(inventario)
    assert analise.invertivel and analise.aviso == ""
    # srv-web01, rt-borda, nb-financeiro, db-clientes
    assert riscos(analise) == pytest.approx([17.5, 25.5, 16.0, 16.0, 5.5, 13.15, 0.0, 0.0])
    assert analise.determinante == pytest.approx(1.0)


def test_sistema_singular_e_avisado_sem_calcular_o_efetivo(inventario):
    # dependência circular gravada sem passar pela validação do cadastro: cada linha soma 1
    inventario.buscar_por_id(SRV).dependencias = {RT: 0.6, NB: 0.4}
    inventario.buscar_por_id(RT).dependencias = {SRV: 0.6, NB: 0.4}
    inventario.buscar_por_id(NB).dependencias = {SRV: 0.5, RT: 0.5}
    analise = analisar(inventario)
    assert not analise.invertivel
    assert "não é invertível" in analise.aviso
    assert all(e.efetivo is None for e in analise.equipamentos)


@pytest.mark.parametrize(
    "dependente, origem, fracao, mensagem",
    [
        (SRV, SRV, 0.2, "si mesmo"),
        (SRV, RT, 1.0, "intervalo"),
        (SRV, 99, 0.2, "cadastrados"),
        (SRV, NB, 0.5, "menor que 1"),  # 0,5 já recebido do roteador + 0,5 = 1
    ],
)
def test_cadastro_de_dependencia_invalida_e_rejeitado(
    inventario, dependente, origem, fracao, mensagem
):
    with pytest.raises(ValueError, match=mensagem):
        inventario.definir_dependencia(dependente, origem, fracao)


def test_fracao_zero_remove_e_excluir_ativo_limpa_as_dependencias(inventario):
    inventario.definir_dependencia(SRV, RT, 0)
    assert RT not in inventario.buscar_por_id(SRV).dependencias
    inventario.remover(SRV)
    assert not inventario.buscar_por_id(NB).dependencias


def test_dependencias_sao_persistidas_no_json_e_recarregadas(inventario, tmp_path):
    arquivo = tmp_path / "inventario.json"
    persistencia.salvar(inventario, arquivo)
    conteudo = json.loads(arquivo.read_text(encoding="utf-8"))
    assert isinstance(conteudo, list)  # requisito 2: array de objetos JSON
    assert conteudo[0]["dependencias"] == [{"ativo_id": RT, "fracao": 0.5}]
    recarregado = persistencia.carregar(arquivo)
    assert riscos(analisar(recarregado)) == pytest.approx(riscos(analisar(inventario)))


def test_dependencia_invalida_no_json_e_ignorada_com_aviso(inventario, tmp_path, capsys):
    arquivo = tmp_path / "inventario.json"
    persistencia.salvar(inventario, arquivo)
    conteudo = json.loads(arquivo.read_text(encoding="utf-8"))
    conteudo[0]["dependencias"].append({"ativo_id": 77, "fracao": 0.1})
    arquivo.write_text(json.dumps(conteudo), encoding="utf-8")

    recarregado = persistencia.carregar(arquivo)

    assert recarregado.buscar_por_id(SRV).dependencias == {RT: 0.5}
    assert "Dependência 1←77 ignorada" in capsys.readouterr().out


def test_menu_mostra_os_riscos(inventario, capsys):
    acoes_risco.consultar_riscos(inventario)
    saida = capsys.readouterr().out
    assert "det(I − A) = 1.0000" in saida
    assert "srv-web01" in saida and "25.50" in saida


def test_menu_cadastra_dependencia_em_porcentagem(inventario, monkeypatch):
    respostas = iter(["4", "1", "20"])  # banco de dados recebe 20% do risco do servidor
    monkeypatch.setattr("builtins.input", lambda _mensagem="": next(respostas))
    acoes_risco.cadastrar_dependencia(inventario)
    assert inventario.buscar_por_id(DB).dependencias == {SRV: 0.2}


@pytest.fixture(name="cliente")
def fixture_cliente(inventario, tmp_path):
    repositorio = RepositorioJson(tmp_path / "inventario.json")
    repositorio.salvar(inventario)
    app.dependency_overrides[obter_repositorio] = lambda: repositorio
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_api_saude(cliente):
    assert cliente.get("/saude").json() == {"status": "ok"}


def test_api_consulta_riscos(cliente):
    corpo = cliente.get("/riscos").json()
    assert corpo["invertivel"] is True
    servidor = next(e for e in corpo["equipamentos"] if e["id"] == SRV)
    assert servidor["proprio"] == pytest.approx(17.5)
    assert servidor["efetivo"] == pytest.approx(25.5)


def test_api_define_dependencia_e_valida_a_regra(cliente):
    resposta = cliente.put(f"/ativos/{DB}/dependencias/{SRV}", json={"fracao": 0.25})
    assert resposta.status_code == 200
    assert resposta.json()["dependencias"] == [{"ativo_id": SRV, "fracao": 0.25}]
    assert cliente.put(f"/ativos/{SRV}/dependencias/{SRV}", json={"fracao": 0.1}).status_code == 422
    assert cliente.put(f"/ativos/{SRV}/dependencias/{RT}", json={"fracao": 1.5}).status_code == 422
