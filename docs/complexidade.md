# Algoritmos, estruturas e complexidade (S3_02, S3_03, S3_04, S3_05)

Números medidos com `python -m exemplos.benchmark` (Python 3.13, Windows), saída completa em
`docs/evidencias/s3-02-03-05-benchmark.txt`. Tempos variam por máquina; as contagens de
comparações e passos não variam.

## Onde está cada coisa

| Assunto | Código | Testes |
|---|---|---|
| Fatorial iterativo/recursivo, Fibonacci com e sem memoização | `algoritmos/recursao.py` | `tests/test_algoritmos.py` |
| Bubble, Selection, Insertion Sort (com contagem de comparações) | `algoritmos/ordenacao.py` | `tests/test_algoritmos.py` |
| Busca linear e binária (com contagem de passos) | `algoritmos/busca.py` | `tests/test_algoritmos.py` |
| Fila com `list` e com `deque`, lista encadeada | `estruturas/fila.py`, `estruturas/lista_encadeada.py` | `tests/test_estruturas.py` |
| `map`, `filter`, `reduce`, `lambda` sobre os ativos | `relatorios.py` | `tests/test_relatorios.py` |
| Menu 8 (Relatórios) e 9 (Fila de tratamento) | `acoes_relatorios.py` | `tests/test_relatorios.py` |

## Classes de complexidade

| Classe | Significado | Exemplo no projeto |
|---|---|---|
| O(1) | custo não depende de n | `Inventario.buscar_por_id` (dict), `FilaDeque.dequeue`, `ListaEncadeada.inserir_no_inicio` |
| O(log n) | corta o problema pela metade a cada passo | `busca_binaria` |
| O(n) | percorre tudo uma vez | `busca_linear`, `fatorial_*`, `fibonacci_memoizado`, `ListaEncadeada.buscar`, `FilaLista.dequeue` |
| O(n²) | compara pares de elementos | `bubble_sort`, `selection_sort`, `insertion_sort` (caso médio e pior) |
| O(2ⁿ) | dobra a cada unidade de n | `fibonacci_recursivo` |

## Operações das estruturas

| Operação | `dict` (Inventario) | `list` | `deque` | Lista encadeada |
|---|---|---|---|---|
| Acesso/busca por chave ou valor | O(1) | O(n) | O(n) | O(n) |
| Acesso por posição | — | O(1) | O(n) no meio | O(n) |
| Inserir no fim | O(1) | O(1) amortizado | O(1) | O(1) (temos ponteiro para a cauda) |
| Inserir/remover no início | — | O(n) | O(1) | O(1) |
| Remover um valor | O(1) por chave | O(n) | O(n) | O(n) |

**Lista encadeada × lista Python.** A `list` guarda os elementos lado a lado na memória: ler a
posição `i` é imediato, mas inserir ou remover no início desloca todos os outros. A lista encadeada
guarda cada valor num nó com a referência para o próximo: inserir no início só troca uma
referência, mas para chegar à posição `i` é preciso caminhar `i` nós. Por isso a fila sobre `list`
(`pop(0)`) levou **70,7 ms** para esvaziar 20 000 itens e a fila sobre `deque` (`popleft()`),
**14,8 ms**.

```mermaid
flowchart LR
    C([cabeca]) --> A["A | ●"] --> B["B | ●"] --> D["C | ●"] --> E["D | None"]
    T([cauda]) --> E
```

## Recursão (S3_02)

| n | Fatorial iterativo | Fatorial recursivo | Fibonacci sem memo | Fibonacci com memo |
|---|---|---|---|---|
| 10 | 0,0011 ms | 0,0018 ms | 0,027 ms | 0,005 ms |
| 20 | — | — | 6,7 ms | 0,017 ms |
| 25 | — | — | 74,6 ms | 0,014 ms |
| 100 | 0,0084 ms | 0,0195 ms | — | — |
| 500 | 0,084 ms | 0,212 ms | — | — |

- Os dois fatoriais são O(n), mas o recursivo é ~2,5× mais lento: cada chamada empilha um quadro na
  pilha de execução. Com n ≈ 1000 ele estoura o limite de recursão do Python, o iterativo não.
- O Fibonacci sem memoização recalcula os mesmos subproblemas (F(n-2) aparece nos dois ramos) e
  cresce ~11× de n=20 para n=25 (O(2ⁿ)). Com `lru_cache` cada F(k) é calculado uma vez: O(n).
- Paradigmas: o imperativo descreve *como* (laço que altera `resultado`); o funcional descreve *o
  quê* (`filter(lambda a: a.tipo is tipo, ativos)`, `reduce(...)`) sem alterar estado.

## Ordenação (S3_05)

Comparações ao ordenar ativos simulados pelo nome (entre parênteses, tempo em ms):

| n | Bubble | Selection | Insertion |
|---|---|---|---|
| 10 | 45 (0,0) | 45 (0,0) | 26 (0,0) |
| 100 | 4 845 (1,4) | 4 950 (1,1) | 2 606 (0,7) |
| 1 000 | 499 035 (290,7) | 499 500 (234,7) | 241 511 (147,3) |
| 2 000 | 1 998 439 (1 278,7) | 1 999 000 (881,1) | 981 809 (603,7) |

Dobrar n (1 000 → 2 000) quadruplicou as comparações nos três: é o comportamento O(n²).
Com 1 000 ativos **já ordenados**, o insertion sort fez só 999 comparações (O(n)).

| Algoritmo | Vantagens | Limitações |
|---|---|---|
| Bubble Sort | mais simples; com a parada antecipada detecta lista ordenada em O(n) | o mais lento na prática: muitas trocas |
| Selection Sort | faz no máximo n−1 trocas | sempre n(n−1)/2 comparações, mesmo se já ordenada; não é estável |
| Insertion Sort | estável; ótimo para listas pequenas ou quase ordenadas | ainda O(n²) no caso médio |

O projeto usa o insertion sort nos relatórios porque é estável (empates mantêm a ordem anterior,
o que importa na fila por severidade) e porque a quantidade de ativos é pequena. Para milhares de
registros o certo é `sorted()` (Timsort, O(n log n)).

## Busca (S3_04, S3_05)

Passos no pior caso para achar o maior id:

| n | Linear | Binária | Binária (id ausente) |
|---|---|---|---|
| 10 | 10 | 4 | 4 |
| 100 | 100 | 7 | 7 |
| 1 000 | 1 000 | 10 | 10 |
| 2 000 | 2 000 | 11 | 11 |

A busca binária compara com o elemento do meio e descarta a metade onde o alvo não pode estar.
Essa decisão só é válida se a lista estiver **ordenada pela mesma chave da busca**; numa lista fora
de ordem ela descartaria a metade errada e diria "não encontrado" para um id que existe. Por isso
`relatorios.buscar_por_id_binaria` ordena antes. No menu do dia a dia, o `dict` do `Inventario` é
ainda melhor: O(1), sem ordenar nada.

## Complexidade × escalabilidade × simplicidade

Com 10 ativos qualquer algoritmo serve; com 2 000, o bubble sort leva mais de 1 s e a busca linear
faz 180× mais passos que a binária. O algoritmo mais eficiente nem sempre é o mais simples: a busca
binária exige dados ordenados e cuidado com os limites `inicio`/`fim`, a memoização gasta memória
para economizar tempo e a lista encadeada precisa manter `cabeca`, `cauda` e o tamanho coerentes
em cada remoção. A escolha depende do tamanho dos dados e de quantas vezes a operação roda.
