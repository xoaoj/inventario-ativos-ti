"""Demonstração dos cards S3_09 a S3_12 sobre o inventário de exemplo.

Uso (na raiz do projeto): python -m exemplos.demo_risco
"""

import math
import sys

import numpy as np

from exemplos.dados_exemplo import inventario_exemplo
from risco.cenario import DEPENDENCIAS, DEPENDENCIAS_CIRCULARES, FATORES_EXPOSICAO
from risco.matrizes import (
    base_imagem,
    base_nucleo,
    colunas_nulas,
    eh_linear,
    escala,
    matriz_exposicao,
    montar_cenario,
    posto,
    reflexao_eixo_x,
    risco_proprio,
    rotacao,
)
from risco.numerico import (
    arredondar,
    comparar_solve_inv,
    erro_absoluto,
    erro_relativo,
    matriz_hilbert,
    matriz_quase_singular,
    somar_repetidamente,
    truncar,
)
from risco.sistemas import (
    classificar_sistema,
    det_cofatores,
    det_sarrus,
    eh_estritamente_diagonal_dominante,
    eh_singular,
    eliminacao_gauss,
    inversa,
    matriz_do_sistema,
    resolver_risco_efetivo,
)

ORDEM_HILBERT = 10
PERTURBACAO_QUASE_SINGULAR = 1e-10


def titulo(texto: str) -> None:
    """Cabeçalho de seção."""
    print(f"\n{'=' * 70}\n{texto}\n{'=' * 70}")


def demo_s3_09() -> np.ndarray:
    """Incidência, risco próprio, exposição, núcleo e transformações; devolve b."""
    titulo("S3_09 — Matriz de incidência e risco próprio b = Mv")
    cenario = montar_cenario(inventario_exemplo())
    print("Equipamentos (linhas):", cenario.equipamentos)
    print("Vulnerabilidades (colunas):", cenario.vulnerabilidades)
    print("M =\n", cenario.incidencia)
    linhas, colunas = cenario.incidencia.shape
    print(f"M leva vetores de R^{colunas} (notas) em R^{linhas} (risco por equipamento)")
    print("v (notas CVSS) =", cenario.notas_cvss)
    risco = risco_proprio(cenario.incidencia, cenario.notas_cvss)
    print("b = Mv =", risco)

    exposicao = matriz_exposicao(FATORES_EXPOSICAO)
    por_partes = exposicao @ risco
    composta = (exposicao @ cenario.incidencia) @ cenario.notas_cvss
    print("F =", np.diag(exposicao), "(diagonal)")
    print(
        "F(Mv) =", por_partes, "| (FM)v =", composta, "| iguais:", np.allclose(por_partes, composta)
    )

    print("Colunas nulas de M:", colunas_nulas(cenario.incidencia) or "nenhuma")
    print(
        "posto(M) =",
        posto(cenario.incidencia),
        "| dim núcleo =",
        colunas - posto(cenario.incidencia),
    )
    print("base do núcleo de M:", np.round(base_nucleo(cenario.incidencia).ravel(), 4))

    projecao = np.array([[1.0, 0.0], [0.0, 0.0]])
    print(
        "Projeção no eixo x: núcleo",
        base_nucleo(projecao).ravel(),
        "imagem",
        base_imagem(projecao).ravel(),
    )
    vetor = np.array([1.0, 0.0])
    print("rotação 90° de (1,0):", np.round(rotacao(math.pi / 2) @ vetor, 4))
    print("reflexão em x de (1,2):", reflexao_eixo_x() @ np.array([1.0, 2.0]))
    print("escala (2,3) de (1,1):", escala(2, 3) @ np.array([1.0, 1.0]))
    print("T(x)=Mx é linear?", eh_linear(lambda x: cenario.incidencia @ x, colunas))
    print("T(x)=x+(1,0) (translação) é linear?", eh_linear(lambda x: x + vetor, 2))
    return risco


def demo_s3_10(risco: np.ndarray) -> None:
    """Risco efetivo (I − A)x = b por escalonamento e por numpy.linalg.solve."""
    titulo("S3_10 — Risco efetivo (I − A)x = b")
    sistema = matriz_do_sistema(DEPENDENCIAS)
    print("A =\n", DEPENDENCIAS)
    print("I − A =\n", sistema)
    print("Classificação:", classificar_sistema(sistema, risco))
    print("x por eliminação de Gauss:", eliminacao_gauss(sistema, risco))
    print("x por numpy.linalg.solve:  ", resolver_risco_efetivo(DEPENDENCIAS, risco))


def demo_s3_11(risco: np.ndarray) -> None:
    """Determinantes, inversa e invertibilidade de I − A."""
    titulo("S3_11 — Determinantes e invertibilidade")
    exemplo = np.array([[2.0, 1.0], [1.0, 1.0]])
    inversa_exemplo = inversa(exemplo)
    print("det([[2,1],[1,1]]) =", det_cofatores(exemplo))
    print(
        "inversa =\n",
        inversa_exemplo,
        "\nA·A⁻¹ = I?",
        np.allclose(exemplo @ inversa_exemplo, np.eye(2)),
    )

    for nome, dependencias in (("invertível", DEPENDENCIAS), ("circular", DEPENDENCIAS_CIRCULARES)):
        sistema = matriz_do_sistema(dependencias)
        print(f"\nCenário {nome}: somas das linhas de A = {dependencias.sum(axis=1)}")
        print(
            "  det Sarrus =",
            round(det_sarrus(sistema), 10),
            "| det cofatores =",
            round(det_cofatores(sistema), 10),
        )
        print(
            "  numpy.linalg.det =",
            np.linalg.det(sistema),
            "| singular (com tolerância)?",
            eh_singular(sistema),
        )
        print("  estritamente diagonal dominante?", eh_estritamente_diagonal_dominante(sistema))
        print("  classificação com o b do cenário:", classificar_sistema(sistema, risco))


def demo_s3_12() -> None:
    """Ponto flutuante, erros, tolerância, condicionamento e solve × inv."""
    titulo("S3_12 — Erros numéricos")
    soma = 0.1 + 0.2
    print(f"0.1 + 0.2 = {soma!r} | == 0.3? {soma == 0.3} | isclose? {math.isclose(soma, 0.3)}")
    print("erro absoluto:", erro_absoluto(soma, 0.3), "| erro relativo:", erro_relativo(soma, 0.3))
    print("π truncado (4 casas):", truncar(math.pi, 4), "| arredondado:", arredondar(math.pi, 4))
    for vezes in (10, 1_000, 1_000_000):
        acumulado = somar_repetidamente(0.1, vezes)
        erro = erro_absoluto(acumulado, vezes / 10)
        print(f"soma de 0.1 {vezes} vezes = {acumulado!r} (erro {erro:.2e})")

    quase = matriz_quase_singular(PERTURBACAO_QUASE_SINGULAR)
    pequena = 1e-5 * np.eye(4)
    print(f"\nquase singular: det={np.linalg.det(quase):.2e} cond={np.linalg.cond(quase):.2e}")
    print(f"10⁻⁵·I (4×4):  det={np.linalg.det(pequena):.2e} cond={np.linalg.cond(pequena):.2e}")

    hilbert = matriz_hilbert(ORDEM_HILBERT)
    termos = hilbert @ np.ones(ORDEM_HILBERT)
    por_solve, por_inv = comparar_solve_inv(hilbert, termos)
    print(f"Hilbert {ORDEM_HILBERT}×{ORDEM_HILBERT}: cond={np.linalg.cond(hilbert):.2e}")
    print(f"  resíduo ‖Ax−b‖ com solve = {por_solve:.2e} | com inv = {por_inv:.2e}")

    sistema = matriz_do_sistema(DEPENDENCIAS)
    print(f"Cenário de risco: cond(I − A) = {np.linalg.cond(sistema):.4f}")


def main() -> None:
    """Roda as quatro demonstrações em sequência."""
    np.set_printoptions(precision=4, suppress=True)
    risco = demo_s3_09()
    demo_s3_10(risco)
    demo_s3_11(risco)
    demo_s3_12()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
