"""Testes das estatísticas descritivas do inventário."""

# os nomes dos testes descrevem cada caso; docstring repetiria o nome
# pylint: disable=missing-function-docstring

import math

import pytest

import estatisticas
from exemplos.dados_exemplo import inventario_exemplo
from modelos import Inventario


def test_resumo_do_inventario_de_exemplo():
    # vulnerabilidades por ativo no exemplo: 2, 2, 1, 0
    resumo = estatisticas.resumo_vulnerabilidades_por_ativo(inventario_exemplo())
    assert resumo["media"] == 1.25
    assert resumo["mediana"] == 1.5
    assert resumo["moda"] == 2
    assert math.isclose(resumo["desvio_padrao"], math.sqrt(0.6875))
    assert resumo["amplitude"] == 2


def test_resumo_de_inventario_vazio_lanca_erro():
    with pytest.raises(ValueError, match="vazio"):
        estatisticas.resumo_vulnerabilidades_por_ativo(Inventario())


def test_distribuicao_por_severidade_soma_cem_por_cento():
    dados = estatisticas.distribuicao_por_severidade(inventario_exemplo())
    assert dados["Alta"] == (3, 60.0)
    assert dados["Critica"] == (1, 20.0)
    assert math.isclose(sum(percentual for _, percentual in dados.values()), 100)


def test_distribuicoes_de_ativos_e_status():
    inventario = inventario_exemplo()
    assert estatisticas.distribuicao_por_setor(inventario)["Datacenter"] == (2, 50.0)
    assert estatisticas.distribuicao_por_tipo(inventario)["Roteador"] == (1, 25.0)
    assert estatisticas.distribuicao_por_status(inventario) == {"Aberta": (5, 100.0)}


def test_distribuicao_vazia():
    assert not estatisticas.distribuicao([])
