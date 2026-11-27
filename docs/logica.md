# Conferência de exercícios de lógica e circuitos (S3_13, S3_14)

As listas dos cards S3_13 e S3_14 são resolvidas à mão. Os módulos `logica/` servem para
**conferir** as respostas depois de prontas, no Python interativo (`python`, na raiz do projeto).

## Lógica proposicional — `logica/tabela_verdade.py`

Conectivos: `negacao` (¬), `conjuncao` (∧), `disjuncao` (∨), `implica` (→), `bicondicional` (↔).
Escreva a proposição como uma função das variáveis:

```python
from logica.tabela_verdade import *

prop = lambda p, q, r: implica(conjuncao(p, q), r)
print(formatar_tabela(prop, ["p", "q", "r"], "(p∧q)→r"))   # compare com a sua tabela
classificar(prop, ["p", "q", "r"])                          # 'tautologia' | 'contradição' | 'contingência'
```

| Para conferir | Função |
|---|---|
| Tabela-verdade | `formatar_tabela(prop, variaveis, rotulo)` |
| Tautologia / contradição / contingência | `classificar(prop, variaveis)` |
| Equivalência (ex.: De Morgan) | `equivalentes(prop1, prop2, variaveis)` |
| Validade de argumento | `argumento_valido([premissa1, premissa2], conclusao, variaveis)` |

Um argumento é válido quando **não existe** linha da tabela com todas as premissas verdadeiras e a
conclusão falsa — é exatamente o que `argumento_valido` procura.

## Portas e circuitos — `logica/circuitos.py`

Portas com bits 0/1: `porta_not`, `porta_and`, `porta_or`, `porta_nand`, `porta_nor`, `porta_xor`.
Circuitos prontos: `meio_somador(a, b)` e `somador_completo(a, b, vem_um)`, que devolvem
`(soma, vai_um)`.

```python
from logica.circuitos import *

tabela_circuito(porta_nand, 2)          # [((0,0),1), ((0,1),1), ((1,0),1), ((1,1),0)]

def meu_circuito(a, b, c):              # o circuito que você projetou
    return porta_or(porta_and(a, b), porta_not(c))

tabela_circuito(meu_circuito, 3)        # compare com a tabela feita à mão
```

Para conferir uma simplificação booleana, escreva a expressão original e a simplificada como
funções e compare as duas tabelas com `tabela_circuito`.
