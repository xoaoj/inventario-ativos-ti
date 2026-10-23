"""Parâmetros do cenário de exemplo (ordem dos equipamentos: srv-web01, rt-borda, nb-financeiro)."""

import numpy as np

# o servidor fica exposto à internet; o roteador está na borda; o notebook fica na rede interna
FATORES_EXPOSICAO = [1.5, 1.2, 1.0]

# A[i][j] = quanto do risco efetivo do equipamento j passa para o i:
# o servidor depende do roteador (0,5) e o notebook depende do servidor (0,3)
DEPENDENCIAS = np.array(
    [
        [0.0, 0.5, 0.0],
        [0.0, 0.0, 0.0],
        [0.3, 0.0, 0.0],
    ]
)

# dependência circular em que cada linha soma 1: cada equipamento repassa 100% do risco
# recebido, então (I − A)·(1, 1, 1) = 0 e I − A é singular, mesmo com todos os pesos < 1
DEPENDENCIAS_CIRCULARES = np.array(
    [
        [0.0, 0.6, 0.4],
        [0.6, 0.0, 0.4],
        [0.5, 0.5, 0.0],
    ]
)
