"""Comparação de desempenho dos algoritmos da Sprint 3 (S3_02, S3_04, S3_05).

Uso (na raiz do projeto): python -m exemplos.benchmark > docs/evidencias/s3-02-03-05-benchmark.txt
"""

import random
import sys
import timeit

from algoritmos.busca import busca_binaria, busca_linear
from algoritmos.ordenacao import bubble_sort, insertion_sort, selection_sort
from algoritmos.recursao import (
    fatorial_iterativo,
    fatorial_recursivo,
    fibonacci_memoizado,
    fibonacci_recursivo,
)
from estruturas.fila import FilaDeque, FilaLista
from modelos import Ativo, TipoAtivo, criar_ativo

SEMENTE = 2026  # semente fixa: os números do relatório se repetem a cada execução
REPETICOES = 20
TAMANHOS_FATORIAL = [10, 100, 500]  # 500 fica abaixo do limite de recursão padrão (1000)
TAMANHOS_FIBONACCI = [10, 20, 25]  # sem memoização, 30 já leva segundos
TAMANHOS_ORDENACAO = [10, 100, 1000, 2000]
TAMANHO_FILA = 20_000


def _ms(funcao, repeticoes: int = REPETICOES) -> float:
    return timeit.timeit(funcao, number=repeticoes) / repeticoes * 1000


def ativos_simulados(quantidade: int) -> list[Ativo]:
    """Ativos com ids 1..n em ordem embaralhada."""
    ids = list(range(1, quantidade + 1))
    random.Random(SEMENTE).shuffle(ids)
    return [
        criar_ativo(
            TipoAtivo.BANCO_DE_DADOS, id=i, nome=f"ativo-{i:05d}", responsavel="TI", setor="DC"
        )
        for i in ids
    ]


def comparar_fatorial() -> None:
    """Tempo do fatorial iterativo × recursivo."""
    print("== Fatorial: iterativo × recursivo (ms por chamada) ==")
    print(f"{'n':>6} {'iterativo':>12} {'recursivo':>12}")
    for n in TAMANHOS_FATORIAL:
        iterativo = _ms(lambda n=n: fatorial_iterativo(n))
        recursivo = _ms(lambda n=n: fatorial_recursivo(n))
        print(f"{n:>6} {iterativo:>12.4f} {recursivo:>12.4f}")


def _fibonacci_memo_sem_cache(n: int) -> int:
    fibonacci_memoizado.cache_clear()  # mede o cálculo, não a leitura do cache
    return fibonacci_memoizado(n)


def comparar_fibonacci() -> None:
    """Tempo do Fibonacci sem × com memoização."""
    print("\n== Fibonacci: sem × com memoização (ms por chamada) ==")
    print(f"{'n':>6} {'sem memo':>12} {'com memo':>12}")
    for n in TAMANHOS_FIBONACCI:
        sem_memo = _ms(lambda n=n: fibonacci_recursivo(n), repeticoes=3)
        com_memo = _ms(lambda n=n: _fibonacci_memo_sem_cache(n))
        print(f"{n:>6} {sem_memo:>12.4f} {com_memo:>12.4f}")


def comparar_ordenacoes() -> None:
    """Comparações e tempo dos 3 sorts ordenando ativos pelo nome."""
    print("\n== Ordenação de ativos por nome: comparações (tempo em ms) ==")
    algoritmos = {"bubble": bubble_sort, "selection": selection_sort, "insertion": insertion_sort}
    print(f"{'n':>6} " + " ".join(f"{nome:>22}" for nome in algoritmos))
    for n in TAMANHOS_ORDENACAO:
        ativos = ativos_simulados(n)
        celulas = []
        for ordenar in algoritmos.values():
            inicio = timeit.default_timer()
            _, comparacoes = ordenar(ativos, chave=lambda a: a.nome)
            tempo = (timeit.default_timer() - inicio) * 1000
            celulas.append(f"{comparacoes:>10} ({tempo:>8.1f})")
        print(f"{n:>6} " + " ".join(f"{c:>22}" for c in celulas))

    ja_ordenados, _ = insertion_sort(ativos_simulados(1000), chave=lambda a: a.nome)
    _, melhor_caso = insertion_sort(ja_ordenados, chave=lambda a: a.nome)
    print(f"Insertion sort com 1000 ativos já ordenados: {melhor_caso} comparações (O(n)).")


def comparar_buscas() -> None:
    """Passos da busca linear × binária procurando o maior id e um id inexistente."""
    print("\n== Busca por id: passos (pior caso) ==")
    print(f"{'n':>6} {'linear (último)':>16} {'binária (último)':>17} {'binária (ausente)':>18}")
    for n in TAMANHOS_ORDENACAO:
        ordenados, _ = insertion_sort(ativos_simulados(n), chave=lambda a: a.id)
        _, linear = busca_linear(ordenados, n, chave=lambda a: a.id)
        _, binaria = busca_binaria(ordenados, n, chave=lambda a: a.id)
        _, ausente = busca_binaria(ordenados, n + 1, chave=lambda a: a.id)
        print(f"{n:>6} {linear:>16} {binaria:>17} {ausente:>18}")


def comparar_filas() -> None:
    """Tempo para esvaziar uma fila grande: list.pop(0) × deque.popleft()."""
    print(f"\n== Fila com {TAMANHO_FILA} itens: tempo para enfileirar e esvaziar (ms) ==")
    for classe in (FilaLista, FilaDeque):

        def encher_e_esvaziar(classe=classe):
            fila = classe()
            for item in range(TAMANHO_FILA):
                fila.enqueue(item)
            while not fila.esta_vazia():
                fila.dequeue()

        print(f"{classe.__name__:>10}: {_ms(encher_e_esvaziar, repeticoes=3):.1f}")


def main() -> None:
    """Roda todas as comparações e imprime as tabelas."""
    comparar_fatorial()
    comparar_fibonacci()
    comparar_ordenacoes()
    comparar_buscas()
    comparar_filas()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
