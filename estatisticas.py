"""Estatísticas descritivas do inventário (S3_20): vulnerabilidades por ativo e distribuições."""

import statistics
from collections import Counter

from modelos import Inventario


def vulnerabilidades_por_ativo(inventario: Inventario) -> list[int]:
    """Quantidade de vulnerabilidades de cada ativo, na ordem do inventário."""
    return [len(ativo.vulnerabilidades) for ativo in inventario.ativos.values()]


def resumo_vulnerabilidades_por_ativo(inventario: Inventario) -> dict[str, float]:
    """Média, mediana, moda, desvio-padrão e amplitude; lança ValueError se não houver ativos."""
    quantidades = vulnerabilidades_por_ativo(inventario)
    if not quantidades:
        raise ValueError("Inventário vazio: não há ativos para calcular estatísticas.")
    return {
        "media": statistics.mean(quantidades),
        "mediana": statistics.median(quantidades),
        "moda": statistics.mode(quantidades),
        # desvio populacional: o inventário inteiro é a população, não uma amostra dela
        "desvio_padrao": statistics.pstdev(quantidades),
        "amplitude": max(quantidades) - min(quantidades),
    }


def distribuicao(rotulos: list[str]) -> dict[str, tuple[int, float]]:
    """Contagem e percentual de cada rótulo, do mais frequente para o menos frequente."""
    total = len(rotulos)
    return {
        rotulo: (quantidade, 100 * quantidade / total)
        for rotulo, quantidade in Counter(rotulos).most_common()
    }


def distribuicao_por_severidade(inventario: Inventario) -> dict[str, tuple[int, float]]:
    """Distribuição de todas as vulnerabilidades por severidade."""
    return distribuicao(
        [v.severidade.rotulo() for a in inventario.ativos.values() for v in a.vulnerabilidades]
    )


def distribuicao_por_status(inventario: Inventario) -> dict[str, tuple[int, float]]:
    """Distribuição de todas as vulnerabilidades por status de tratamento."""
    return distribuicao(
        [v.status.rotulo() for a in inventario.ativos.values() for v in a.vulnerabilidades]
    )


def distribuicao_por_setor(inventario: Inventario) -> dict[str, tuple[int, float]]:
    """Distribuição dos ativos por setor."""
    return distribuicao([ativo.setor for ativo in inventario.ativos.values()])


def distribuicao_por_tipo(inventario: Inventario) -> dict[str, tuple[int, float]]:
    """Distribuição dos ativos por tipo."""
    return distribuicao([ativo.tipo.rotulo() for ativo in inventario.ativos.values()])
