"""Testes dos relatórios funcionais e das opções 8 e 9 do menu (S3_02, S3_03, S3_05)."""

# os nomes dos testes descrevem cada caso; docstring repetiria o nome
# pylint: disable=missing-function-docstring,missing-class-docstring

import pytest

import acoes_relatorios
import relatorios
from exemplos.dados_exemplo import inventario_exemplo
from modelos import Severidade, StatusVulnerabilidade, TipoAtivo


@pytest.fixture(name="inventario")
def fixture_inventario():
    return inventario_exemplo()


@pytest.fixture(name="digitar")
def fixture_digitar(monkeypatch):
    def _digitar(*respostas: str) -> None:
        fila = iter(respostas)
        monkeypatch.setattr("builtins.input", lambda _mensagem="": next(fila))

    return _digitar


def ativos_de(inventario):
    return list(inventario.ativos.values())


def test_linhas_resumo_usa_um_texto_por_ativo(inventario):
    linhas = relatorios.linhas_resumo(ativos_de(inventario))
    assert linhas[0] == "[1] srv-web01 (Servidor) — 2 vuln."
    assert len(linhas) == 4


def test_filtrar_por_tipo(inventario):
    filtrados = relatorios.filtrar_por_tipo(ativos_de(inventario), TipoAtivo.ROTEADOR)
    assert [a.nome for a in filtrados] == ["rt-borda"]


def test_total_de_vulnerabilidades_com_reduce(inventario):
    assert relatorios.total_vulnerabilidades(ativos_de(inventario)) == 5
    assert relatorios.total_vulnerabilidades([]) == 0


def test_ordenacoes_do_relatorio(inventario):
    por_nome, _ = relatorios.ordenar_por_nome(ativos_de(inventario))
    assert [a.nome for a in por_nome] == ["db-clientes", "nb-financeiro", "rt-borda", "srv-web01"]
    por_vulns, _ = relatorios.ordenar_por_vulnerabilidades(ativos_de(inventario))
    assert [len(a.vulnerabilidades) for a in por_vulns] == [2, 2, 1, 0]


def test_busca_binaria_por_id(inventario):
    ativo, passos = relatorios.buscar_por_id_binaria(ativos_de(inventario), 3)
    assert ativo.nome == "nb-financeiro" and passos >= 1
    assert relatorios.buscar_por_id_binaria(ativos_de(inventario), 99)[0] is None


def test_fila_de_tratamento_comeca_pela_mais_grave(inventario):
    inventario.buscar_por_id(3).vulnerabilidades[0].status = StatusVulnerabilidade.CORRIGIDA
    fila = relatorios.montar_fila_de_tratamento(inventario)
    severidades = [fila.dequeue()[1].severidade for _ in range(len(fila))]
    assert severidades == [Severidade.CRITICA, Severidade.ALTA, Severidade.ALTA, Severidade.ALTA]


def test_menu_relatorio_ordenado_mostra_comparacoes(digitar, inventario, capsys):
    digitar("2")
    acoes_relatorios.relatorios(inventario)
    saida = capsys.readouterr().out
    assert saida.index("db-clientes") < saida.index("srv-web01")
    assert "comparação(ões)" in saida


def test_menu_relatorio_filtra_por_tipo(digitar, inventario, capsys):
    digitar("1", "1")
    acoes_relatorios.relatorios(inventario)
    saida = capsys.readouterr().out
    assert "nb-financeiro" in saida and "srv-web01" not in saida


def test_menu_relatorio_busca_binaria(digitar, inventario, capsys):
    digitar("4", "2")
    acoes_relatorios.relatorios(inventario)
    assert "passo(s) de busca binária" in capsys.readouterr().out
    digitar("4", "99")
    acoes_relatorios.relatorios(inventario)
    assert "não encontrado" in capsys.readouterr().out


def test_menu_fila_atende_e_muda_status(digitar, inventario, capsys):
    digitar("s", "n")
    acoes_relatorios.fila_de_tratamento(inventario)
    critica = inventario.buscar_por_id(1).vulnerabilidades[0]
    assert critica.status is StatusVulnerabilidade.EM_TRATAMENTO
    assert "5 na fila" in capsys.readouterr().out


def test_menu_fila_vazia(inventario, capsys):
    for ativo in inventario.ativos.values():
        ativo.vulnerabilidades.clear()
    acoes_relatorios.fila_de_tratamento(inventario)
    assert "Nenhuma vulnerabilidade aberta" in capsys.readouterr().out
