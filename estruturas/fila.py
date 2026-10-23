"""Fila (TAD FIFO) em duas implementações: com list e com collections.deque (S3_03).

As duas têm a mesma interface; só muda o custo do dequeue.
"""

from collections import deque
from typing import Any


class FilaVaziaError(IndexError):
    """Tentativa de retirar elemento de uma fila vazia."""


class FilaLista:
    """Fila sobre list: enqueue O(1); dequeue O(n), porque pop(0) desloca todos os elementos."""

    def __init__(self):
        self._itens: list[Any] = []

    def enqueue(self, item: Any) -> None:
        """Coloca o item no fim da fila."""
        self._itens.append(item)

    def dequeue(self) -> Any:
        """Retira e devolve o primeiro item; lança FilaVaziaError se não houver."""
        if self.esta_vazia():
            raise FilaVaziaError("A fila está vazia.")
        return self._itens.pop(0)

    def espiar(self) -> Any:
        """Devolve o primeiro item sem retirá-lo; lança FilaVaziaError se não houver."""
        if self.esta_vazia():
            raise FilaVaziaError("A fila está vazia.")
        return self._itens[0]

    def esta_vazia(self) -> bool:
        """Indica se a fila não tem itens."""
        return not self._itens

    def __len__(self) -> int:
        return len(self._itens)


class FilaDeque:
    """Fila sobre collections.deque: enqueue e dequeue O(1) nas duas pontas."""

    def __init__(self):
        self._itens: deque[Any] = deque()

    def enqueue(self, item: Any) -> None:
        """Coloca o item no fim da fila."""
        self._itens.append(item)

    def dequeue(self) -> Any:
        """Retira e devolve o primeiro item; lança FilaVaziaError se não houver."""
        if self.esta_vazia():
            raise FilaVaziaError("A fila está vazia.")
        return self._itens.popleft()

    def espiar(self) -> Any:
        """Devolve o primeiro item sem retirá-lo; lança FilaVaziaError se não houver."""
        if self.esta_vazia():
            raise FilaVaziaError("A fila está vazia.")
        return self._itens[0]

    def esta_vazia(self) -> bool:
        """Indica se a fila não tem itens."""
        return not self._itens

    def __len__(self) -> int:
        return len(self._itens)
