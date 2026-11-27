"""Erros numéricos e representação em ponto flutuante (S3_12)."""

import math

import numpy as np


def erro_absoluto(aproximado: float, exato: float) -> float:
    """|aproximado − exato|."""
    return abs(aproximado - exato)


def erro_relativo(aproximado: float, exato: float) -> float:
    """Erro absoluto dividido por |exato|; lança ValueError se o exato for zero."""
    if exato == 0:
        raise ValueError("erro relativo não é definido quando o valor exato é zero.")
    return erro_absoluto(aproximado, exato) / abs(exato)


def truncar(valor: float, casas: int) -> float:
    """Corta as casas decimais excedentes, sem arredondar."""
    fator = 10**casas
    return math.trunc(valor * fator) / fator


def arredondar(valor: float, casas: int) -> float:
    """Arredonda para o mais próximo (round do Python, que desempata para o par)."""
    return round(valor, casas)


def somar_repetidamente(parcela: float, vezes: int) -> float:
    """Soma a mesma parcela várias vezes; o erro de cada soma se acumula."""
    total = 0.0
    for _ in range(vezes):
        total += parcela
    return total


def matriz_quase_singular(perturbacao: float) -> np.ndarray:
    """[[1, 1], [1, 1 + perturbacao]]: fica singular quando a perturbação vai a zero."""
    return np.array([[1.0, 1.0], [1.0, 1.0 + perturbacao]])


def matriz_hilbert(ordem: int) -> np.ndarray:
    """H[i][j] = 1 / (i + j + 1): exemplo clássico de matriz mal condicionada."""
    indices = np.arange(ordem)
    return 1.0 / (indices[:, None] + indices[None, :] + 1)


def residuo(coeficientes: np.ndarray, solucao: np.ndarray, termos: np.ndarray) -> float:
    """‖Ax − b‖: quanto a solução calculada deixa de satisfazer o sistema."""
    return float(np.linalg.norm(coeficientes @ solucao - termos))


def comparar_solve_inv(coeficientes: np.ndarray, termos: np.ndarray) -> tuple[float, float]:
    """Resíduos de resolver o sistema com solve e com inv(A) @ b, nessa ordem."""
    por_solve = np.linalg.solve(coeficientes, termos)
    por_inversa = np.linalg.inv(coeficientes) @ termos
    return residuo(coeficientes, por_solve, termos), residuo(coeficientes, por_inversa, termos)
