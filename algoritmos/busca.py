"""Busca linear e busca binária com contagem de passos (S3_04 e S3_05).

As duas devolvem (posicao_ou_None, passos). A busca binária só funciona se a lista
estiver ordenada pela mesma chave usada na busca.
"""

from typing import Any, Callable, Sequence

Chave = Callable[[Any], Any]


def _identidade(valor: Any) -> Any:
    return valor


def busca_linear(
    itens: Sequence[Any], alvo: Any, chave: Chave = _identidade
) -> tuple[int | None, int]:
    """Compara um a um do início ao fim. O(n)."""
    for posicao, item in enumerate(itens):
        if chave(item) == alvo:
            return posicao, posicao + 1
    return None, len(itens)


def busca_binaria(
    itens: Sequence[Any], alvo: Any, chave: Chave = _identidade
) -> tuple[int | None, int]:
    """Descarta metade do intervalo a cada passo. O(log n); exige `itens` ordenados por `chave`."""
    inicio, fim = 0, len(itens) - 1
    passos = 0
    while inicio <= fim:
        passos += 1
        meio = (inicio + fim) // 2
        valor = chave(itens[meio])
        if valor == alvo:
            return meio, passos
        if valor < alvo:
            inicio = meio + 1
        else:
            fim = meio - 1
    return None, passos
