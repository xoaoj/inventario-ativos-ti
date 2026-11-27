"""Bubble, Selection e Insertion Sort com contagem de comparações (S3_05).

Cada função recebe uma sequência e uma `chave` (como em sorted) e devolve
(nova_lista_ordenada, comparacoes); a sequência original não é alterada.
"""

from typing import Any, Callable, Sequence, TypeVar

Item = TypeVar("Item")
Chave = Callable[[Any], Any]


def _identidade(valor: Any) -> Any:
    return valor


def bubble_sort(itens: Sequence[Item], chave: Chave = _identidade) -> tuple[list[Item], int]:
    """Troca vizinhos fora de ordem; para cedo se uma passada não trocar nada. O(n²)."""
    lista = list(itens)
    comparacoes = 0
    for fim in range(len(lista) - 1, 0, -1):
        trocou = False
        for i in range(fim):
            comparacoes += 1
            if chave(lista[i]) > chave(lista[i + 1]):
                lista[i], lista[i + 1] = lista[i + 1], lista[i]
                trocou = True
        if not trocou:
            break
    return lista, comparacoes


def selection_sort(itens: Sequence[Item], chave: Chave = _identidade) -> tuple[list[Item], int]:
    """Leva o menor elemento restante para a posição atual. Sempre O(n²) comparações."""
    lista = list(itens)
    comparacoes = 0
    for atual in range(len(lista) - 1):
        menor = atual
        for candidato in range(atual + 1, len(lista)):
            comparacoes += 1
            if chave(lista[candidato]) < chave(lista[menor]):
                menor = candidato
        lista[atual], lista[menor] = lista[menor], lista[atual]
    return lista, comparacoes


def insertion_sort(itens: Sequence[Item], chave: Chave = _identidade) -> tuple[list[Item], int]:
    """Insere cada elemento na parte já ordenada à esquerda. O(n²), mas O(n) se já ordenada."""
    lista = list(itens)
    comparacoes = 0
    for i in range(1, len(lista)):
        elemento = lista[i]
        j = i - 1
        while j >= 0:
            comparacoes += 1
            if chave(lista[j]) <= chave(elemento):
                break
            lista[j + 1] = lista[j]
            j -= 1
        lista[j + 1] = elemento
    return lista, comparacoes
