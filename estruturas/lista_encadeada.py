"""Lista encadeada simples: cada nó guarda um valor e a referência para o próximo (S3_03).

    cabeca                                 cauda
      │                                      │
      ▼                                      ▼
    [ A | ●-]──►[ B | ●-]──►[ C | ●-]──►[ D | None ]
"""

from dataclasses import dataclass
from typing import Any, Iterator


@dataclass
class No:
    """Nó da lista: o valor e a referência ao próximo nó (None no último)."""

    valor: Any
    proximo: "No | None" = None


class ListaEncadeada:
    """Lista ligada com referências para o primeiro (cabeça) e o último (cauda) nó."""

    def __init__(self):
        self.cabeca: No | None = None
        self.cauda: No | None = None
        self._tamanho = 0

    def inserir_no_inicio(self, valor: Any) -> None:
        """O(1): o novo nó aponta para a antiga cabeça."""
        self.cabeca = No(valor, self.cabeca)
        if self.cauda is None:
            self.cauda = self.cabeca
        self._tamanho += 1

    def inserir_no_fim(self, valor: Any) -> None:
        """O(1) graças à referência para a cauda."""
        novo = No(valor)
        if self.cauda is None:
            self.cabeca = self.cauda = novo
        else:
            self.cauda.proximo = novo
            self.cauda = novo
        self._tamanho += 1

    def buscar(self, valor: Any) -> bool:
        """O(n): percorre a lista até achar o valor."""
        return any(atual == valor for atual in self)

    def remover(self, valor: Any) -> bool:
        """O(n): remove a primeira ocorrência do valor; devolve False se não existir."""
        anterior, atual = None, self.cabeca
        while atual is not None and atual.valor != valor:
            anterior, atual = atual, atual.proximo
        if atual is None:
            return False
        if anterior is None:
            self.cabeca = atual.proximo
        else:
            anterior.proximo = atual.proximo
        if atual is self.cauda:
            self.cauda = anterior
        self._tamanho -= 1
        return True

    def __iter__(self) -> Iterator[Any]:
        atual = self.cabeca
        while atual is not None:
            yield atual.valor
            atual = atual.proximo

    def __len__(self) -> int:
        return self._tamanho

    def __repr__(self) -> str:
        return " -> ".join(repr(valor) for valor in self) + " -> None"
