"""Testes de recursão, ordenação e busca (S3_02, S3_05)."""

# os nomes dos testes descrevem cada caso; docstring repetiria o nome
# pylint: disable=missing-function-docstring,missing-class-docstring

import pytest

from algoritmos.busca import busca_binaria, busca_linear
from algoritmos.ordenacao import bubble_sort, insertion_sort, selection_sort
from algoritmos.recursao import (
    fatorial_iterativo,
    fatorial_recursivo,
    fibonacci_memoizado,
    fibonacci_recursivo,
)

ORDENACOES = [bubble_sort, selection_sort, insertion_sort]


@pytest.mark.parametrize("fatorial", [fatorial_iterativo, fatorial_recursivo])
def test_fatorial_casos_base_e_geral(fatorial):
    assert fatorial(0) == 1
    assert fatorial(1) == 1
    assert fatorial(5) == 120


@pytest.mark.parametrize("fibonacci", [fibonacci_recursivo, fibonacci_memoizado])
def test_fibonacci_casos_base_e_geral(fibonacci):
    assert [fibonacci(n) for n in range(8)] == [0, 1, 1, 2, 3, 5, 8, 13]


def test_memoizacao_calcula_valores_grandes_rapido():
    assert fibonacci_memoizado(90) == 2880067194370816120


@pytest.mark.parametrize(
    "funcao", [fatorial_iterativo, fatorial_recursivo, fibonacci_recursivo, fibonacci_memoizado]
)
def test_n_negativo_e_rejeitado(funcao):
    with pytest.raises(ValueError):
        funcao(-1)


@pytest.mark.parametrize("ordenar", ORDENACOES)
@pytest.mark.parametrize(
    "entrada",
    [[], [7], [3, 1, 2], [5, 5, 1, 5], [1, 2, 3, 4], [9, 7, 5, 3, 1]],
)
def test_ordenacoes_igualam_sorted(ordenar, entrada):
    ordenada, _ = ordenar(entrada)
    assert ordenada == sorted(entrada)


@pytest.mark.parametrize("ordenar", ORDENACOES)
def test_ordenacao_nao_altera_a_lista_original_e_aceita_chave(ordenar):
    nomes = ["rt", "SRV", "nb"]
    ordenada, _ = ordenar(nomes, chave=str.lower)
    assert ordenada == ["nb", "rt", "SRV"]
    assert nomes == ["rt", "SRV", "nb"]


def test_insertion_sort_em_lista_ordenada_faz_n_menos_1_comparacoes():
    _, comparacoes = insertion_sort(list(range(10)))
    assert comparacoes == 9


def test_selection_sort_sempre_faz_n_n_menos_1_sobre_2_comparacoes():
    _, comparacoes = selection_sort(list(range(10)))
    assert comparacoes == 45


def test_busca_binaria_acha_e_nao_acha():
    numeros = list(range(0, 100, 2))
    assert busca_binaria(numeros, 42)[0] == 21
    posicao, passos = busca_binaria(numeros, 43)
    assert posicao is None
    assert passos <= 6  # log2(50) ≈ 5,6


def test_busca_binaria_em_lista_vazia():
    assert busca_binaria([], 1) == (None, 0)


def test_busca_linear_conta_passos():
    assert busca_linear([4, 8, 15], 15) == (2, 3)
    assert busca_linear([4, 8, 15], 16) == (None, 3)
