"""Opções 8 (Relatórios) e 9 (Fila de tratamento) do menu: só entrada e saída no terminal."""

from entrada import confirmar, ler_int, ler_tipo_ativo
from modelos import Inventario, StatusVulnerabilidade
from relatorios import (
    buscar_por_id_binaria,
    filtrar_por_tipo,
    linhas_resumo,
    montar_fila_de_tratamento,
    ordenar_por_nome,
    ordenar_por_vulnerabilidades,
    total_vulnerabilidades,
)

FILTRAR_POR_TIPO = 1
ORDENAR_POR_NOME = 2
ORDENAR_POR_VULNERABILIDADES = 3
BUSCA_BINARIA_POR_ID = 4

OPCOES_RELATORIO = {
    FILTRAR_POR_TIPO: "Filtrar por tipo",
    ORDENAR_POR_NOME: "Ordenar por nome",
    ORDENAR_POR_VULNERABILIDADES: "Ordenar por nº de vulnerabilidades",
    BUSCA_BINARIA_POR_ID: "Buscar por id (busca binária)",
}


def _imprimir_linhas(linhas: list[str]) -> None:
    for linha in linhas:
        print(f"    {linha}")


def relatorios(inventario: Inventario) -> None:
    """Submenu de relatórios sobre todos os ativos."""
    print("\n▸ Relatórios")
    ativos = list(inventario.ativos.values())
    print(f"  {len(ativos)} ativo(s), {total_vulnerabilidades(ativos)} vulnerabilidade(s).")
    for codigo, texto in OPCOES_RELATORIO.items():
        print(f"    [{codigo}] {texto}")
    opcao = ler_int("Opção", minimo=min(OPCOES_RELATORIO), maximo=max(OPCOES_RELATORIO))

    if opcao == FILTRAR_POR_TIPO:
        _imprimir_linhas(linhas_resumo(filtrar_por_tipo(ativos, ler_tipo_ativo())))
    elif opcao in (ORDENAR_POR_NOME, ORDENAR_POR_VULNERABILIDADES):
        ordenar = ordenar_por_nome if opcao == ORDENAR_POR_NOME else ordenar_por_vulnerabilidades
        ordenados, comparacoes = ordenar(ativos)
        _imprimir_linhas(linhas_resumo(ordenados))
        print(f"  ℹ Insertion sort: {comparacoes} comparação(ões).")
    else:
        ativo, passos = buscar_por_id_binaria(ativos, ler_int("Id"))
        if ativo is None:
            print(f"  ✗ Ativo não encontrado ({passos} passo(s) de busca binária).")
        else:
            _imprimir_linhas(linhas_resumo([ativo]))
            print(f"  ℹ Encontrado em {passos} passo(s) de busca binária.")


def fila_de_tratamento(inventario: Inventario) -> None:
    """Atende as vulnerabilidades abertas em ordem FIFO (mais graves enfileiradas primeiro)."""
    print("\n▸ Fila de tratamento")
    fila = montar_fila_de_tratamento(inventario)
    while not fila.esta_vazia():
        ativo, vuln = fila.espiar()
        print(f"  {len(fila)} na fila. Próxima: #{vuln.id} {vuln.descricao}")
        print(f"    ativo '{ativo.nome}', severidade {vuln.severidade.rotulo()}")
        if not confirmar("  Iniciar o tratamento desta?"):
            return
        fila.dequeue()
        vuln.status = StatusVulnerabilidade.EM_TRATAMENTO
        print("  ✓ Status alterado para 'Em tratamento'.")
    print("  ℹ Nenhuma vulnerabilidade aberta na fila.")
