"""Fixtures compartilhadas pelos testes do modelo de risco e do grafo de dependências."""

import pytest

from exemplos.dados_exemplo import inventario_exemplo


@pytest.fixture(name="inventario_com_dependencias")
def fixture_inventario_com_dependencias():
    """Cenário resolvido à mão em docs/modelo-risco.md: o servidor (1) herda 50% do roteador (2)
    e o notebook (3) herda 30% do servidor; o banco de dados (4) não depende de ninguém."""
    inventario = inventario_exemplo()
    inventario.definir_dependencia(1, 2, 0.5)
    inventario.definir_dependencia(3, 1, 0.3)
    return inventario
