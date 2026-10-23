"""Testes do CRUD pelo menu, simulando o que o usuário digita (pytest + monkeypatch)."""
# os nomes dos testes descrevem cada caso; docstring repetiria o nome
# pylint: disable=missing-function-docstring,missing-class-docstring


import pytest

import acoes_ativo
import acoes_vulnerabilidade
import entrada
from modelos import Inventario, Notebook, Servidor


@pytest.fixture(name="digitar")
def fixture_digitar(monkeypatch):
    """Substitui input() por uma sequência fixa de respostas."""

    def _digitar(*respostas: str) -> None:
        fila = iter(respostas)
        monkeypatch.setattr("builtins.input", lambda _mensagem="": next(fila))

    return _digitar


@pytest.fixture(name="inventario")
def fixture_inventario() -> Inventario:
    inventario = Inventario()
    inventario.adicionar(
        Servidor(id=1, nome="srv01", responsavel="Ana", setor="TI", endereco_ip="10.0.0.1")
    )
    return inventario


def test_cadastro_valido_de_notebook(digitar, inventario):
    # id, nome, responsável, setor, tipo, sistema operacional, descrição, sem vulnerabilidades
    digitar("2", "nb01", "Carla", "RH", "1", "Linux", "", "n")
    acoes_ativo.cadastrar_ativo(inventario)
    ativo = inventario.buscar_por_id(2)
    assert isinstance(ativo, Notebook)
    assert ativo.sistema_operacional == "Linux"


def test_cadastro_repete_perguntas_com_entradas_invalidas(digitar, inventario, capsys):
    # id em texto, nome vazio e tipo inexistente são pedidos de novo
    digitar("abc", "3", "", "rt01", "Bruno", "Rede", "9", "3", "2.0", "", "n")
    acoes_ativo.cadastrar_ativo(inventario)
    saida = capsys.readouterr().out
    assert "número inteiro válido" in saida
    assert "não pode ficar em branco" in saida
    assert "Não existe tipo" in saida
    assert inventario.buscar_por_id(3).versao_firmware == "2.0"


def test_cadastro_com_id_duplicado_lanca_erro(digitar, inventario):
    digitar("1", "outro", "X", "Y", "4", "", "n")
    with pytest.raises(ValueError, match="Já existe"):
        acoes_ativo.cadastrar_ativo(inventario)


def test_cadastro_com_vulnerabilidades_iniciais(digitar, inventario):
    digitar("2", "app01", "Ana", "TI", "5", "", "s", "XSS", "web", "3", "1", "n")
    acoes_ativo.cadastrar_ativo(inventario)
    vulns = inventario.buscar_por_id(2).vulnerabilidades
    assert [(v.id, v.descricao) for v in vulns] == [(1, "XSS")]


def test_atualizacao_mantem_campos_em_branco(digitar, inventario):
    # busca por id 1; responsável novo; setor, descrição e IP em branco; não troca o tipo
    digitar("1", "1", "Beatriz", "", "", "", "n")
    acoes_ativo.atualizar_ativo(inventario)
    ativo = inventario.buscar_por_id(1)
    assert (ativo.responsavel, ativo.setor, ativo.endereco_ip) == ("Beatriz", "TI", "10.0.0.1")


def test_atualizacao_troca_o_tipo_preservando_vulnerabilidades(digitar, inventario):
    digitar("1", "1", "XSS", "web", "3", "1")
    acoes_vulnerabilidade.cadastrar_vulnerabilidade(inventario)
    digitar("1", "1", "", "", "", "", "s", "1", "Windows")
    acoes_ativo.atualizar_ativo(inventario)
    ativo = inventario.buscar_por_id(1)
    assert isinstance(ativo, Notebook)
    assert [v.descricao for v in ativo.vulnerabilidades] == ["XSS"]


def test_exclusao_remove_ativo_e_vulnerabilidades(digitar, inventario, capsys):
    digitar("1")
    acoes_ativo.excluir_ativo(inventario)
    assert inventario.buscar_por_id(1) is None
    assert "removido" in capsys.readouterr().out


def test_exclusao_de_inexistente_avisa(digitar, inventario, capsys):
    digitar("42")
    acoes_ativo.excluir_ativo(inventario)
    assert "não encontrado" in capsys.readouterr().out


def test_consulta_por_nome_mostra_campos_da_subclasse(digitar, inventario, capsys):
    digitar("2", "SRV01")
    acoes_ativo.consultar_ativo(inventario)
    assert "IP..........: 10.0.0.1" in capsys.readouterr().out


def test_consulta_de_inexistente_avisa(digitar, inventario, capsys):
    digitar("1", "77")
    acoes_ativo.consultar_ativo(inventario)
    assert "não encontrado" in capsys.readouterr().out


def test_listagem_polimorfica_com_resumo_por_classe(inventario, capsys):
    inventario.adicionar(Notebook(id=2, nome="nb01", responsavel="C", setor="RH"))
    acoes_ativo.listar_ativos(inventario)
    saida = capsys.readouterr().out
    assert "Sist. oper.." in saida and "IP.........." in saida
    assert "Total 2 — Notebooks: 1, Servidores: 1, Roteadores: 0, Outros: 0" in saida


def test_listagem_vazia(capsys):
    acoes_ativo.listar_ativos(Inventario())
    assert "Nenhum ativo" in capsys.readouterr().out


def test_ver_vulnerabilidades_sem_registros(digitar, inventario, capsys):
    digitar("1", "1")
    acoes_vulnerabilidade.ver_vulnerabilidades(inventario)
    assert "sem vulnerabilidades" in capsys.readouterr().out


def test_ver_vulnerabilidades_lista_com_id(digitar, inventario, capsys):
    digitar("1", "1", "SQL injection", "web", "4", "2")
    acoes_vulnerabilidade.cadastrar_vulnerabilidade(inventario)
    digitar("1", "1")
    acoes_vulnerabilidade.ver_vulnerabilidades(inventario)
    saida = capsys.readouterr().out
    assert "#1 SQL injection" in saida
    assert "Severidade.: Critica" in saida


def test_mensagem_de_intervalo_so_com_minimo(digitar, capsys):
    # defeito encontrado na S3_06: a mensagem dizia "entre 1 e None"
    digitar("0", "5")
    assert entrada.ler_int("Valor", minimo=1) == 5
    assert "maior ou igual a 1" in capsys.readouterr().out
