"""Testes do modelo de risco (S3_09 a S3_12)."""

# os nomes dos testes descrevem cada caso; docstring repetiria o nome
# pylint: disable=missing-function-docstring

import math

import numpy as np
import pytest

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
    erro_relativo,
    matriz_hilbert,
    matriz_quase_singular,
    somar_repetidamente,
    truncar,
)
from risco.sistemas import (
    INFINITAS_SOLUCOES,
    SEM_SOLUCAO,
    SOLUCAO_UNICA,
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

INCIDENCIA_ESPERADA = np.array(
    [
        [1, 1, 0, 0],  # srv-web01: OpenSSL, SSH root
        [0, 1, 1, 0],  # rt-borda: SSH root, senha padrão
        [0, 0, 0, 1],  # nb-financeiro: disco sem criptografia
    ]
)
RISCO_PROPRIO_ESPERADO = np.array([17.5, 16.0, 5.5])
RISCO_EFETIVO_ESPERADO = np.array([25.5, 16.0, 13.15])


@pytest.fixture(name="cenario")
def fixture_cenario():
    return montar_cenario(inventario_exemplo())


def test_incidencia_e_risco_proprio_do_cenario(cenario):
    assert cenario.equipamentos == ["srv-web01", "rt-borda", "nb-financeiro"]
    np.testing.assert_array_equal(cenario.incidencia, INCIDENCIA_ESPERADA)
    np.testing.assert_allclose(cenario.notas_cvss, [9.5, 8.0, 8.0, 5.5])
    np.testing.assert_allclose(
        risco_proprio(cenario.incidencia, cenario.notas_cvss), RISCO_PROPRIO_ESPERADO
    )


def test_composicao_com_exposicao_e_associativa(cenario):
    exposicao = matriz_exposicao(FATORES_EXPOSICAO)
    por_partes = exposicao @ (cenario.incidencia @ cenario.notas_cvss)
    composta = (exposicao @ cenario.incidencia) @ cenario.notas_cvss
    assert np.allclose(por_partes, composta)


def test_nucleo_so_tem_vetores_com_nota_negativa(cenario):
    nucleo = base_nucleo(cenario.incidencia)
    assert nucleo.shape == (4, 1)
    assert np.allclose(cenario.incidencia @ nucleo, 0)
    assert np.any(nucleo < 0) and np.any(nucleo > 0)  # nenhuma nota CVSS real (≥ 0) zera o risco


def test_colunas_nulas_e_imagem():
    incidencia = np.array([[1.0, 0.0], [1.0, 0.0]])
    assert colunas_nulas(incidencia) == [1]
    projecao = np.array([[1.0, 0.0], [0.0, 0.0]])
    assert posto(projecao) == 1
    assert np.allclose(np.abs(base_nucleo(projecao).ravel()), [0, 1])
    assert np.allclose(np.abs(base_imagem(projecao).ravel()), [1, 0])


def test_transformacoes_geometricas_e_linearidade(cenario):
    assert np.allclose(rotacao(math.pi / 2) @ [1, 0], [0, 1])
    assert np.allclose(reflexao_eixo_x() @ [1, 2], [1, -2])
    assert np.allclose(escala(2, 3) @ [1, 1], [2, 3])
    assert eh_linear(lambda x: cenario.incidencia @ x, 4)
    assert not eh_linear(lambda x: x + np.array([1.0, 0.0]), 2)


def test_risco_efetivo_por_gauss_confere_com_solve():
    sistema = matriz_do_sistema(DEPENDENCIAS)
    por_gauss = eliminacao_gauss(sistema, RISCO_PROPRIO_ESPERADO)
    np.testing.assert_allclose(por_gauss, RISCO_EFETIVO_ESPERADO)
    np.testing.assert_allclose(
        resolver_risco_efetivo(DEPENDENCIAS, RISCO_PROPRIO_ESPERADO), RISCO_EFETIVO_ESPERADO
    )


def test_pesos_fora_de_zero_a_um_sao_rejeitados():
    with pytest.raises(ValueError):
        matriz_do_sistema(np.array([[0.0, 1.0], [0.0, 0.0]]))


def test_classificacao_dos_sistemas():
    assert classificar_sistema(np.eye(2), np.array([1.0, 2.0])) == SOLUCAO_UNICA
    paralelas = np.array([[1.0, 1.0], [2.0, 2.0]])
    assert classificar_sistema(paralelas, np.array([1.0, 2.0])) == INFINITAS_SOLUCOES
    assert classificar_sistema(paralelas, np.array([1.0, 3.0])) == SEM_SOLUCAO


def test_gauss_recusa_sistema_singular():
    with pytest.raises(ValueError, match="pivô nulo"):
        eliminacao_gauss(matriz_do_sistema(DEPENDENCIAS_CIRCULARES), RISCO_PROPRIO_ESPERADO)


def test_determinantes_e_inversa():
    exemplo = np.array([[2.0, 1.0], [1.0, 1.0]])
    assert det_cofatores(exemplo) == pytest.approx(1.0)
    np.testing.assert_allclose(inversa(exemplo), [[1, -1], [-1, 2]])
    sistema = matriz_do_sistema(DEPENDENCIAS)
    assert det_sarrus(sistema) == pytest.approx(det_cofatores(sistema)) == pytest.approx(1.0)
    with pytest.raises(ValueError):
        det_sarrus(exemplo)


def test_dependencia_circular_torna_i_menos_a_singular():
    sistema = matriz_do_sistema(DEPENDENCIAS_CIRCULARES)
    assert eh_singular(sistema)
    assert det_sarrus(sistema) == pytest.approx(0.0, abs=1e-12)
    with pytest.raises(ValueError):
        inversa(sistema)


def test_linhas_de_a_somando_menos_de_um_dao_dominancia_diagonal():
    assert eh_estritamente_diagonal_dominante(matriz_do_sistema(DEPENDENCIAS))
    assert not eh_estritamente_diagonal_dominante(matriz_do_sistema(DEPENDENCIAS_CIRCULARES))


def test_ponto_flutuante_compara_com_tolerancia():
    soma = 0.1 + 0.2
    assert soma != 0.3
    assert math.isclose(soma, 0.3)
    assert erro_relativo(soma, 0.3) < 1e-15


def test_truncamento_e_arredondamento():
    assert truncar(2.71828, 3) == 2.718
    assert arredondar(2.71828, 3) == 2.718
    assert truncar(2.7189, 3) == 2.718
    assert arredondar(2.7189, 3) == 2.719


def test_erro_se_propaga_em_somas_sucessivas():
    assert somar_repetidamente(0.1, 10) != 1.0
    assert abs(somar_repetidamente(0.1, 1_000_000) - 100_000) > 1e-7


def test_numero_de_condicao_informa_mais_que_o_determinante():
    quase_singular = matriz_quase_singular(1e-10)
    bem_condicionada_det_pequeno = 1e-5 * np.eye(4)
    assert np.linalg.cond(quase_singular) > 1e9
    assert np.linalg.cond(bem_condicionada_det_pequeno) == pytest.approx(1.0)
    assert abs(np.linalg.det(bem_condicionada_det_pequeno)) < abs(np.linalg.det(quase_singular))


def test_solve_tem_residuo_menor_que_inversa():
    hilbert = matriz_hilbert(10)
    por_solve, por_inv = comparar_solve_inv(hilbert, hilbert @ np.ones(10))
    assert por_solve < por_inv
