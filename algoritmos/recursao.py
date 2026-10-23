"""Fatorial e Fibonacci em versões iterativa, recursiva e recursiva com memoização (S3_02)."""

from functools import lru_cache


def _validar_nao_negativo(n: int) -> None:
    if n < 0:
        raise ValueError(f"n deve ser maior ou igual a zero (recebido {n}).")


def fatorial_iterativo(n: int) -> int:
    """n! com um laço: O(n) operações, memória constante."""
    _validar_nao_negativo(n)
    resultado = 1
    for fator in range(2, n + 1):
        resultado *= fator
    return resultado


def fatorial_recursivo(n: int) -> int:
    """n! = n × (n-1)!; caso-base 0! = 1. O(n) chamadas empilhadas."""
    _validar_nao_negativo(n)
    if n == 0:
        return 1
    return n * fatorial_recursivo(n - 1)


def fibonacci_recursivo(n: int) -> int:
    """F(n) = F(n-1) + F(n-2); casos-base F(0)=0 e F(1)=1. Recalcula subproblemas: O(2^n)."""
    _validar_nao_negativo(n)
    if n < 2:
        return n
    return fibonacci_recursivo(n - 1) + fibonacci_recursivo(n - 2)


# lru_cache guarda cada F(k) já calculado: a mesma recursão vira O(n) sem mudar o código da regra
@lru_cache(maxsize=None)
def fibonacci_memoizado(n: int) -> int:
    """Mesma recorrência de fibonacci_recursivo, com memoização: O(n)."""
    _validar_nao_negativo(n)
    if n < 2:
        return n
    return fibonacci_memoizado(n - 1) + fibonacci_memoizado(n - 2)
