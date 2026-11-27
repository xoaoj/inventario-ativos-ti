"""Relatório estatístico do inventário de exemplo (S3_20).

Uso (na raiz do projeto): python -m exemplos.demo_estatisticas
"""

import sys

import estatisticas
from exemplos.dados_exemplo import inventario_exemplo


def _imprimir_distribuicao(titulo: str, dados: dict[str, tuple[int, float]]) -> None:
    print(f"\n== {titulo} ==")
    for rotulo, (quantidade, percentual) in dados.items():
        print(f"  {rotulo:<16} {quantidade:>3}  {percentual:5.1f}%")


def main() -> None:
    """Imprime o resumo do nº de vulnerabilidades por ativo e as distribuições."""
    inventario = inventario_exemplo()

    print("== Vulnerabilidades por ativo ==")
    for ativo in inventario.ativos.values():
        print(f"  {ativo.nome:<16} {len(ativo.vulnerabilidades)}")
    for medida, valor in estatisticas.resumo_vulnerabilidades_por_ativo(inventario).items():
        print(f"  {medida:<16} {valor:.3f}")

    _imprimir_distribuicao(
        "Vulnerabilidades por severidade", estatisticas.distribuicao_por_severidade(inventario)
    )
    _imprimir_distribuicao(
        "Vulnerabilidades por status", estatisticas.distribuicao_por_status(inventario)
    )
    _imprimir_distribuicao("Ativos por setor", estatisticas.distribuicao_por_setor(inventario))
    _imprimir_distribuicao("Ativos por tipo", estatisticas.distribuicao_por_tipo(inventario))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
