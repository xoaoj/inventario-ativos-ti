"""Tabelas-verdade, classificação, equivalência e validade de argumentos (S3_13).

Uma proposição é uma função Python que recebe as variáveis por nome e devolve bool, por exemplo
``lambda p, q: implica(p, q)``.
"""

from collections.abc import Callable
from itertools import product

Proposicao = Callable[..., bool]
Valoracao = dict[str, bool]


def negacao(p: bool) -> bool:
    """¬p"""
    return not p


def conjuncao(p: bool, q: bool) -> bool:
    """p ∧ q"""
    return p and q


def disjuncao(p: bool, q: bool) -> bool:
    """p ∨ q"""
    return p or q


def implica(p: bool, q: bool) -> bool:
    """p → q: só é falsa quando p é verdadeira e q é falsa."""
    return (not p) or q


def bicondicional(p: bool, q: bool) -> bool:
    """p ↔ q: verdadeira quando p e q têm o mesmo valor."""
    return p == q


def valoracoes(variaveis: list[str]) -> list[Valoracao]:
    """Todas as combinações de valores, na ordem usual dos livros (V antes de F)."""
    return [
        dict(zip(variaveis, valores)) for valores in product([True, False], repeat=len(variaveis))
    ]


def tabela_verdade(proposicao: Proposicao, variaveis: list[str]) -> list[tuple[Valoracao, bool]]:
    """Cada valoração com o valor da proposição."""
    return [(valoracao, proposicao(**valoracao)) for valoracao in valoracoes(variaveis)]


def classificar(proposicao: Proposicao, variaveis: list[str]) -> str:
    """'tautologia', 'contradição' ou 'contingência'."""
    resultados = [valor for _, valor in tabela_verdade(proposicao, variaveis)]
    if all(resultados):
        return "tautologia"
    if not any(resultados):
        return "contradição"
    return "contingência"


def equivalentes(primeira: Proposicao, segunda: Proposicao, variaveis: list[str]) -> bool:
    """Equivalência lógica: mesmo valor em todas as valorações (p ↔ q é tautologia)."""
    return all(primeira(**v) == segunda(**v) for v in valoracoes(variaveis))


def argumento_valido(
    premissas: list[Proposicao], conclusao: Proposicao, variaveis: list[str]
) -> bool:
    """Válido se não existe valoração com todas as premissas verdadeiras e a conclusão falsa."""
    return not any(
        all(premissa(**v) for premissa in premissas) and not conclusao(**v)
        for v in valoracoes(variaveis)
    )


def formatar_tabela(proposicao: Proposicao, variaveis: list[str], rotulo: str) -> str:
    """Tabela-verdade em texto, com V e F, para comparar com a resolvida à mão."""
    letra = {True: "V", False: "F"}
    linhas = [" ".join(variaveis) + " | " + rotulo]
    for valoracao, valor in tabela_verdade(proposicao, variaveis):
        linhas.append(" ".join(letra[valoracao[n]] for n in variaveis) + " | " + letra[valor])
    return "\n".join(linhas)
