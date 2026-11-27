"""Portas lógicas e circuitos combinacionais com bits 0/1 (S3_14)."""

from collections.abc import Callable
from itertools import product


def porta_not(a: int) -> int:
    """NOT"""
    return 1 - a


def porta_and(a: int, b: int) -> int:
    """AND"""
    return a & b


def porta_or(a: int, b: int) -> int:
    """OR"""
    return a | b


def porta_nand(a: int, b: int) -> int:
    """NAND = NOT(AND)"""
    return porta_not(porta_and(a, b))


def porta_nor(a: int, b: int) -> int:
    """NOR = NOT(OR)"""
    return porta_not(porta_or(a, b))


def porta_xor(a: int, b: int) -> int:
    """XOR: 1 quando as entradas são diferentes."""
    return a ^ b


def meio_somador(a: int, b: int) -> tuple[int, int]:
    """Soma dois bits: (soma = a XOR b, vai-um = a AND b)."""
    return porta_xor(a, b), porta_and(a, b)


def somador_completo(a: int, b: int, vem_um: int) -> tuple[int, int]:
    """Soma três bits com dois meio-somadores e uma porta OR: (soma, vai-um)."""
    soma_parcial, vai_um_1 = meio_somador(a, b)
    soma, vai_um_2 = meio_somador(soma_parcial, vem_um)
    return soma, porta_or(vai_um_1, vai_um_2)


def tabela_circuito(circuito: Callable[..., object], entradas: int) -> list[tuple[tuple, object]]:
    """Saída do circuito para cada combinação de bits de entrada (00, 01, 10, 11, ...)."""
    return [(bits, circuito(*bits)) for bits in product([0, 1], repeat=entradas)]
