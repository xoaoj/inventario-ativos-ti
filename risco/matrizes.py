"""Matriz de incidência, risco próprio b = Mv, núcleo/imagem e transformações lineares (S3_09)."""

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

from modelos import Inventario, Severidade

# nota CVSS v3 representativa de cada faixa oficial de severidade (aprox. o meio da faixa)
NOTA_CVSS_POR_SEVERIDADE = {
    Severidade.BAIXA: 2.0,  # faixa 0.1–3.9
    Severidade.MEDIA: 5.5,  # faixa 4.0–6.9
    Severidade.ALTA: 8.0,  # faixa 7.0–8.9
    Severidade.CRITICA: 9.5,  # faixa 9.0–10.0
}
TOLERANCIA = 1e-10
SEMENTE_TESTE_LINEARIDADE = 2026


@dataclass
class CenarioRisco:
    """Matriz de incidência M (equipamentos × vulnerabilidades) e vetor v de notas CVSS."""

    incidencia: np.ndarray
    notas_cvss: np.ndarray
    equipamentos: list[str]
    vulnerabilidades: list[str]


def montar_cenario(inventario: Inventario) -> CenarioRisco:
    """Monta M e v a partir do inventário; ativos sem vulnerabilidade não viram linha de M.

    Vulnerabilidades com a mesma descrição em ativos diferentes são a mesma coluna.
    """
    equipamentos = [ativo for ativo in inventario.ativos.values() if ativo.vulnerabilidades]
    severidade_por_vuln: dict[str, Severidade] = {}
    for ativo in equipamentos:
        for vuln in ativo.vulnerabilidades:
            severidade_por_vuln.setdefault(vuln.descricao, vuln.severidade)
    nomes_vulns = list(severidade_por_vuln)

    incidencia = np.zeros((len(equipamentos), len(nomes_vulns)))
    for linha, ativo in enumerate(equipamentos):
        for vuln in ativo.vulnerabilidades:
            incidencia[linha, nomes_vulns.index(vuln.descricao)] = 1

    notas = np.array([NOTA_CVSS_POR_SEVERIDADE[severidade_por_vuln[n]] for n in nomes_vulns])
    return CenarioRisco(incidencia, notas, [a.nome for a in equipamentos], nomes_vulns)


def risco_proprio(incidencia: np.ndarray, notas_cvss: np.ndarray) -> np.ndarray:
    """b = Mv: soma das notas CVSS das vulnerabilidades de cada equipamento."""
    return incidencia @ notas_cvss


def matriz_exposicao(fatores: list[float]) -> np.ndarray:
    """Matriz diagonal F: multiplica o risco de cada equipamento pelo seu fator de exposição."""
    return np.diag(fatores)


def colunas_nulas(matriz: np.ndarray) -> list[int]:
    """Índices das colunas só com zeros (vulnerabilidade que não atinge nenhum equipamento)."""
    return [coluna for coluna in range(matriz.shape[1]) if not np.any(matriz[:, coluna])]


def posto(matriz: np.ndarray) -> int:
    """Número de linhas (ou colunas) linearmente independentes = dimensão da imagem."""
    return int(np.linalg.matrix_rank(matriz, tol=TOLERANCIA))


def base_nucleo(matriz: np.ndarray) -> np.ndarray:
    """Colunas que geram o núcleo {x : Mx = 0}, obtidas pela decomposição SVD."""
    _, _, linhas_v = np.linalg.svd(matriz)
    return linhas_v[posto(matriz) :].T


def base_imagem(matriz: np.ndarray) -> np.ndarray:
    """Colunas que geram a imagem {Mx} (espaço das colunas), obtidas pela SVD."""
    colunas_u, _, _ = np.linalg.svd(matriz)
    return colunas_u[:, : posto(matriz)]


def rotacao(angulo_rad: float) -> np.ndarray:
    """Rotação no plano, no sentido anti-horário."""
    cosseno, seno = np.cos(angulo_rad), np.sin(angulo_rad)
    return np.array([[cosseno, -seno], [seno, cosseno]])


def reflexao_eixo_x() -> np.ndarray:
    """Reflexão em torno do eixo x: (x, y) -> (x, -y)."""
    return np.array([[1.0, 0.0], [0.0, -1.0]])


def escala(fator_x: float, fator_y: float) -> np.ndarray:
    """Escala independente em cada eixo (matriz diagonal)."""
    return np.diag([fator_x, fator_y])


def eh_linear(
    transformacao: Callable[[np.ndarray], np.ndarray], dimensao: int, tentativas: int = 20
) -> bool:
    """Testa T(a·u + b·w) = a·T(u) + b·T(w) com vetores e escalares sorteados."""
    gerador = np.random.default_rng(SEMENTE_TESTE_LINEARIDADE)
    for _ in range(tentativas):
        vetor_u, vetor_w = gerador.normal(size=(2, dimensao))
        escalar_a, escalar_b = gerador.normal(size=2)
        combinada = transformacao(escalar_a * vetor_u + escalar_b * vetor_w)
        separada = escalar_a * transformacao(vetor_u) + escalar_b * transformacao(vetor_w)
        if not np.allclose(combinada, separada):
            return False
    return True
