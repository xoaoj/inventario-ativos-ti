"""Testes das ferramentas de lógica proposicional e circuitos."""

# os nomes dos testes descrevem cada caso; docstring repetiria o nome
# pylint: disable=missing-function-docstring

from logica.circuitos import (
    meio_somador,
    porta_nand,
    porta_nor,
    porta_xor,
    somador_completo,
    tabela_circuito,
)
from logica.tabela_verdade import (
    argumento_valido,
    classificar,
    conjuncao,
    disjuncao,
    equivalentes,
    formatar_tabela,
    implica,
    negacao,
    tabela_verdade,
)


def test_tabela_da_implicacao_so_falha_em_v_f():
    falsas = [v for v, valor in tabela_verdade(implica, ["p", "q"]) if not valor]
    assert falsas == [{"p": True, "q": False}]


def test_classificacao():
    assert classificar(lambda p: disjuncao(p, negacao(p)), ["p"]) == "tautologia"
    assert classificar(lambda p: conjuncao(p, negacao(p)), ["p"]) == "contradição"
    assert classificar(implica, ["p", "q"]) == "contingência"


def test_leis_de_de_morgan():
    assert equivalentes(
        lambda p, q: negacao(conjuncao(p, q)),
        lambda p, q: disjuncao(negacao(p), negacao(q)),
        ["p", "q"],
    )
    assert equivalentes(
        lambda p, q: negacao(disjuncao(p, q)),
        lambda p, q: conjuncao(negacao(p), negacao(q)),
        ["p", "q"],
    )


def reciproca(p: bool, q: bool) -> bool:
    """q → p: troca antecedente e consequente de propósito."""
    return implica(q, p)  # pylint: disable=arguments-out-of-order


def test_contrapositiva_e_equivalente_mas_a_reciproca_nao():
    assert equivalentes(implica, lambda p, q: implica(negacao(q), negacao(p)), ["p", "q"])
    assert not equivalentes(implica, reciproca, ["p", "q"])


def test_modus_ponens_valido_e_afirmacao_do_consequente_invalida():
    assert argumento_valido([implica, lambda p, q: p], lambda p, q: q, ["p", "q"])
    assert not argumento_valido([implica, lambda p, q: q], lambda p, q: p, ["p", "q"])


def test_formatar_tabela():
    assert formatar_tabela(conjuncao, ["p", "q"], "p∧q").splitlines() == [
        "p q | p∧q",
        "V V | V",
        "V F | F",
        "F V | F",
        "F F | F",
    ]


def test_portas_derivadas():
    assert [s for _, s in tabela_circuito(porta_nand, 2)] == [1, 1, 1, 0]
    assert [s for _, s in tabela_circuito(porta_nor, 2)] == [1, 0, 0, 0]
    assert [s for _, s in tabela_circuito(porta_xor, 2)] == [0, 1, 1, 0]


def test_meio_somador():
    assert dict(tabela_circuito(meio_somador, 2)) == {
        (0, 0): (0, 0),
        (0, 1): (1, 0),
        (1, 0): (1, 0),
        (1, 1): (0, 1),
    }


def test_somador_completo_confere_com_a_soma_aritmetica():
    for (a, b, c), (soma, vai_um) in tabela_circuito(somador_completo, 3):
        assert 2 * vai_um + soma == a + b + c
