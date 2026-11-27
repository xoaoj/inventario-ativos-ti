"""Relatórios sobre o inventário em estilo funcional: map, filter, reduce e lambda (S3_02).

Funções puras: recebem dados e devolvem resultados, sem ler o teclado nem imprimir.
"""

from functools import reduce

from algoritmos.busca import busca_binaria
from algoritmos.ordenacao import insertion_sort
from estruturas.fila import FilaDeque
from modelos import Ativo, Inventario, Severidade, StatusVulnerabilidade, TipoAtivo

# ordem de atendimento da fila: mais grave primeiro
PRIORIDADE_SEVERIDADE = [Severidade.CRITICA, Severidade.ALTA, Severidade.MEDIA, Severidade.BAIXA]


def linhas_resumo(ativos: list[Ativo]) -> list[str]:
    """map(): transforma cada ativo em uma linha de texto."""
    return list(
        map(
            lambda a: f"[{a.id}] {a.nome} ({a.tipo.rotulo()}) — {len(a.vulnerabilidades)} vuln.",
            ativos,
        )
    )


def filtrar_por_tipo(ativos: list[Ativo], tipo: TipoAtivo) -> list[Ativo]:
    """filter(): só os ativos do tipo pedido."""
    return list(filter(lambda a: a.tipo is tipo, ativos))


def total_vulnerabilidades(ativos: list[Ativo]) -> int:
    """reduce(): acumula a quantidade de vulnerabilidades de todos os ativos."""
    return reduce(lambda total, a: total + len(a.vulnerabilidades), ativos, 0)


def ordenar_por_nome(ativos: list[Ativo]) -> tuple[list[Ativo], int]:
    """Ordem alfabética com o insertion sort do projeto; a lambda define a chave."""
    return insertion_sort(ativos, chave=lambda a: a.nome.lower())


def ordenar_por_vulnerabilidades(ativos: list[Ativo]) -> tuple[list[Ativo], int]:
    """Mais vulneráveis primeiro (chave negativa inverte a ordem crescente)."""
    return insertion_sort(ativos, chave=lambda a: -len(a.vulnerabilidades))


def buscar_por_id_binaria(ativos: list[Ativo], id_: int) -> tuple[Ativo | None, int]:
    """Ordena por id e aplica busca binária; devolve o ativo (ou None) e os passos gastos."""
    ordenados, _ = insertion_sort(ativos, chave=lambda a: a.id)
    posicao, passos = busca_binaria(ordenados, id_, chave=lambda a: a.id)
    return (ordenados[posicao] if posicao is not None else None), passos


def montar_fila_de_tratamento(inventario: Inventario) -> FilaDeque:
    """Enfileira (ativo, vulnerabilidade) abertas, das mais graves às mais leves."""
    abertas = [
        (ativo, vuln)
        for ativo in inventario.ativos.values()
        for vuln in ativo.vulnerabilidades
        if vuln.status is StatusVulnerabilidade.ABERTA
    ]
    ordenadas, _ = insertion_sort(
        abertas, chave=lambda par: PRIORIDADE_SEVERIDADE.index(par[1].severidade)
    )
    fila = FilaDeque()
    for par in ordenadas:
        fila.enqueue(par)
    return fila
