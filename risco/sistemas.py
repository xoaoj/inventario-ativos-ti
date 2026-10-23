"""Risco efetivo (I − A)x = b, escalonamento, determinantes e invertibilidade (S3_10, S3_11)."""

import numpy as np

from risco.matrizes import TOLERANCIA, posto

SOLUCAO_UNICA = "possível e determinado (solução única)"
INFINITAS_SOLUCOES = "possível e indeterminado (infinitas soluções)"
SEM_SOLUCAO = "impossível (sem solução)"


def validar_dependencias(dependencias: np.ndarray) -> None:
    """Cada peso de dependência precisa estar em [0, 1); lança ValueError se não estiver."""
    if np.any(dependencias < 0) or np.any(dependencias >= 1):
        raise ValueError("pesos de dependência devem estar no intervalo [0, 1).")


def matriz_do_sistema(dependencias: np.ndarray) -> np.ndarray:
    """I − A, a matriz de coeficientes do risco efetivo x = b + Ax."""
    validar_dependencias(dependencias)
    return np.eye(len(dependencias)) - dependencias


def resolver_risco_efetivo(dependencias: np.ndarray, risco_proprio: np.ndarray) -> np.ndarray:
    """Resolve (I − A)x = b com numpy.linalg.solve (lança LinAlgError se I − A for singular)."""
    return np.linalg.solve(matriz_do_sistema(dependencias), risco_proprio)


def eliminacao_gauss(coeficientes: np.ndarray, termos: np.ndarray) -> np.ndarray:
    """Escalonamento com pivoteamento parcial e retrossubstituição, como se faz no papel."""
    aumentada = np.column_stack([coeficientes, termos]).astype(float)
    ordem = len(aumentada)
    for coluna in range(ordem):
        # troca de linha pelo maior pivô em módulo: reduz o erro de arredondamento
        linha_pivo = coluna + int(np.argmax(np.abs(aumentada[coluna:, coluna])))
        if abs(aumentada[linha_pivo, coluna]) < TOLERANCIA:
            raise ValueError("pivô nulo: o sistema não tem solução única.")
        aumentada[[coluna, linha_pivo]] = aumentada[[linha_pivo, coluna]]
        for linha in range(coluna + 1, ordem):
            fator = aumentada[linha, coluna] / aumentada[coluna, coluna]
            aumentada[linha] -= fator * aumentada[coluna]

    solucao = np.zeros(ordem)
    for linha in reversed(range(ordem)):
        ja_conhecido = aumentada[linha, linha + 1 : ordem] @ solucao[linha + 1 :]
        solucao[linha] = (aumentada[linha, ordem] - ja_conhecido) / aumentada[linha, linha]
    return solucao


def classificar_sistema(coeficientes: np.ndarray, termos: np.ndarray) -> str:
    """Classifica pelo teorema de Rouché–Capelli: compara o posto de A com o de [A | b]."""
    posto_coeficientes = posto(coeficientes)
    posto_aumentada = posto(np.column_stack([coeficientes, termos]))
    if posto_coeficientes < posto_aumentada:
        return SEM_SOLUCAO
    if posto_coeficientes < coeficientes.shape[1]:
        return INFINITAS_SOLUCOES
    return SOLUCAO_UNICA


def det_sarrus(matriz: np.ndarray) -> float:
    """Determinante pela regra de Sarrus, que só vale para matrizes 3×3."""
    if matriz.shape != (3, 3):
        raise ValueError("a regra de Sarrus só se aplica a matrizes 3×3.")
    (a, b, c), (d, e, f), (g, h, i) = matriz  # pylint: disable=invalid-name
    descendentes = a * e * i + b * f * g + c * d * h
    ascendentes = c * e * g + a * f * h + b * d * i
    return float(descendentes - ascendentes)


def det_cofatores(matriz: np.ndarray) -> float:
    """Determinante por expansão em cofatores ao longo da primeira linha (qualquer ordem n×n)."""
    linhas, colunas = matriz.shape
    if linhas != colunas:
        raise ValueError("determinante só existe para matriz quadrada.")
    if linhas == 1:
        return float(matriz[0, 0])
    total = 0.0
    for coluna in range(colunas):
        menor = np.delete(np.delete(matriz, 0, axis=0), coluna, axis=1)
        sinal = (-1) ** coluna
        total += sinal * matriz[0, coluna] * det_cofatores(menor)
    return total


def eh_singular(matriz: np.ndarray, tolerancia: float = TOLERANCIA) -> bool:
    """Singular quando o determinante é zero; compara com tolerância, nunca com ==."""
    return bool(np.isclose(np.linalg.det(matriz), 0.0, atol=tolerancia))


def inversa(matriz: np.ndarray) -> np.ndarray:
    """Inversa da matriz; lança ValueError se ela for singular."""
    if eh_singular(matriz):
        raise ValueError("matriz singular não tem inversa.")
    return np.linalg.inv(matriz)


def eh_estritamente_diagonal_dominante(matriz: np.ndarray) -> bool:
    """|a_ii| > soma dos |a_ij| fora da diagonal em toda linha (critério suficiente de inversão)."""
    diagonal = np.abs(np.diag(matriz))
    fora_da_diagonal = np.sum(np.abs(matriz), axis=1) - diagonal
    return bool(np.all(diagonal > fora_da_diagonal))
