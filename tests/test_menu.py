"""Testes do laço principal do menu (inventario.main)."""
# os nomes dos testes descrevem cada caso; docstring repetiria o nome
# pylint: disable=missing-function-docstring,missing-class-docstring


import inventario as menu
from modelos import Inventario


def test_menu_salva_apos_acao_e_trata_erro_sem_encerrar(monkeypatch, capsys):
    salvamentos = []
    respostas = iter(["12", "4", "5", "0"])  # fora do intervalo, excluir id 5 (inexistente), sair
    monkeypatch.setattr("builtins.input", lambda _mensagem="": next(respostas))
    monkeypatch.setattr(menu, "carregar", Inventario)
    monkeypatch.setattr(menu, "salvar", salvamentos.append)

    menu.main()

    saida = capsys.readouterr().out
    assert "entre 0 e 11" in saida
    assert "não encontrado" in saida
    assert "Até logo" in saida
    assert len(salvamentos) == 1


def test_erro_de_dominio_e_mostrado_e_o_menu_continua(monkeypatch, capsys):
    def acao_com_erro(_inventario):
        raise ValueError("Já existe um ativo com ID 1.")

    respostas = iter(["1", "0"])
    monkeypatch.setattr("builtins.input", lambda _mensagem="": next(respostas))
    monkeypatch.setattr(menu, "carregar", Inventario)
    monkeypatch.setitem(menu.ACOES, 1, acao_com_erro)

    menu.main()

    assert "✗ Erro: Já existe um ativo com ID 1." in capsys.readouterr().out
