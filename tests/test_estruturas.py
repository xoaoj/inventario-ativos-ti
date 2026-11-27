"""Testes da fila (lista e deque) e da lista encadeada (S3_03)."""

# os nomes dos testes descrevem cada caso; docstring repetiria o nome
# pylint: disable=missing-function-docstring,missing-class-docstring

import pytest

from estruturas.fila import FilaDeque, FilaLista, FilaVaziaError
from estruturas.lista_encadeada import ListaEncadeada


@pytest.mark.parametrize("classe", [FilaLista, FilaDeque])
def test_fila_e_fifo(classe):
    fila = classe()
    for item in ["a", "b", "c"]:
        fila.enqueue(item)
    assert len(fila) == 3
    assert fila.espiar() == "a"
    assert [fila.dequeue() for _ in range(3)] == ["a", "b", "c"]
    assert fila.esta_vazia()


@pytest.mark.parametrize("classe", [FilaLista, FilaDeque])
def test_fila_vazia_lanca_erro_especifico(classe):
    fila = classe()
    with pytest.raises(FilaVaziaError):
        fila.dequeue()
    with pytest.raises(FilaVaziaError):
        fila.espiar()


def test_lista_encadeada_insercao_e_percurso():
    lista = ListaEncadeada()
    lista.inserir_no_fim("B")
    lista.inserir_no_fim("C")
    lista.inserir_no_inicio("A")
    assert list(lista) == ["A", "B", "C"]
    assert len(lista) == 3
    assert repr(lista) == "'A' -> 'B' -> 'C' -> None"


def test_lista_encadeada_busca():
    lista = ListaEncadeada()
    lista.inserir_no_fim(1)
    assert lista.buscar(1)
    assert not lista.buscar(2)


def test_remocao_da_cabeca_do_meio_e_da_cauda():
    lista = ListaEncadeada()
    for valor in "ABCD":
        lista.inserir_no_fim(valor)
    assert lista.remover("A")  # cabeça
    assert lista.remover("C")  # meio
    assert lista.remover("D")  # cauda
    assert list(lista) == ["B"]
    lista.inserir_no_fim("E")  # a cauda continua correta após remover o último
    assert list(lista) == ["B", "E"]


def test_remover_inexistente_ou_de_lista_vazia():
    lista = ListaEncadeada()
    assert not lista.remover("X")
    lista.inserir_no_inicio("A")
    assert not lista.remover("X")
    assert lista.remover("A")
    assert lista.cabeca is None and lista.cauda is None and len(lista) == 0
