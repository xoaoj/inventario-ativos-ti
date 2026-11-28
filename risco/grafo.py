"""S4_10: as dependências entre equipamentos formam um grafo dirigido (dependente → origem).

DFS encontra ciclos (o risco volta ao ponto de partida); BFS lista, em ordem de distância, quem
herda o risco de um equipamento.
"""

from collections import deque

from modelos import Inventario

NA_PILHA = "na pilha"  # visitado e ainda no caminho atual da DFS
CONCLUIDO = "concluído"  # visitado e com todos os vizinhos já explorados


def grafo_de_dependencias(inventario: Inventario) -> dict[int, list[int]]:
    """Lista de adjacência: cada equipamento aponta para os equipamentos dos quais depende."""
    return {
        ativo.id: sorted(ativo.dependencias)
        for ativo in sorted(inventario.ativos.values(), key=lambda a: a.id)
    }


def encontrar_ciclo(inventario: Inventario) -> list[int]:
    """Primeiro ciclo achado pela DFS, como [a, b, ..., a]; lista vazia se não houver.

    Uma aresta que leva a um nó ainda "na pilha" fecha um ciclo: voltamos a um equipamento do
    caminho que estamos explorando.
    """
    grafo = grafo_de_dependencias(inventario)
    estado: dict[int, str] = {}
    caminho: list[int] = []

    def visitar(no: int) -> list[int]:
        estado[no] = NA_PILHA
        caminho.append(no)
        for vizinho in grafo.get(no, []):
            if estado.get(vizinho) == NA_PILHA:
                return caminho[caminho.index(vizinho) :] + [vizinho]
            if vizinho not in estado:
                ciclo = visitar(vizinho)
                if ciclo:
                    return ciclo
        estado[no] = CONCLUIDO
        caminho.pop()
        return []

    for no in grafo:
        if no not in estado:
            ciclo = visitar(no)
            if ciclo:
                return ciclo
    return []


def afetados_por(inventario: Inventario, id_origem: int) -> list[int]:
    """Equipamentos que herdam, direta ou indiretamente, o risco de id_origem (BFS).

    Percorre o grafo no sentido inverso (origem → dependentes), camada por camada: primeiro os
    que dependem diretamente, depois os que dependem desses, e assim por diante.
    """
    herdeiros: dict[int, list[int]] = {id_: [] for id_ in inventario.ativos}
    for ativo in inventario.ativos.values():
        for origem in ativo.dependencias:
            herdeiros.setdefault(origem, []).append(ativo.id)

    visitados = {id_origem}
    fila = deque([id_origem])
    ordem: list[int] = []
    while fila:
        atual = fila.popleft()
        for herdeiro in sorted(herdeiros.get(atual, [])):
            if herdeiro not in visitados:
                visitados.add(herdeiro)
                ordem.append(herdeiro)
                fila.append(herdeiro)
    return ordem
