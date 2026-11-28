"""Ponto de entrada: menu do inventário de ativos de TI."""

import sys

from acoes_ativo import (
    atualizar_ativo,
    cadastrar_ativo,
    consultar_ativo,
    excluir_ativo,
    listar_ativos,
)
from acoes_relatorios import fila_de_tratamento, relatorios
from acoes_risco import cadastrar_dependencia, consultar_riscos
from acoes_vulnerabilidade import cadastrar_vulnerabilidade, ver_vulnerabilidades
from entrada import ler_int
from persistencia import carregar, salvar

LARGURA_MENU = 42

OPCOES = {
    1: "Cadastrar ativo",
    2: "Consultar ativo",
    3: "Atualizar ativo",
    4: "Excluir ativo",
    5: "Cadastrar vulnerabilidade",
    6: "Ver vulnerabilidades",
    7: "Listar todos os ativos",
    8: "Relatórios",
    9: "Fila de tratamento",
    10: "Riscos próprio e efetivo",
    11: "Dependência entre equipamentos",
    0: "Sair",
}


def mostrar_menu() -> None:
    """Imprime as opções do menu principal."""
    print("\n" + "═" * LARGURA_MENU)
    print("  INVENTÁRIO DE ATIVOS DE TI".center(LARGURA_MENU))
    print("═" * LARGURA_MENU)
    for codigo, texto in OPCOES.items():
        print(f"  [{codigo}] {texto}")
    print("─" * LARGURA_MENU)


ACOES = {
    1: cadastrar_ativo,
    2: consultar_ativo,
    3: atualizar_ativo,
    4: excluir_ativo,
    5: cadastrar_vulnerabilidade,
    6: ver_vulnerabilidades,
    7: listar_ativos,
    8: relatorios,
    9: fila_de_tratamento,
    10: consultar_riscos,
    11: cadastrar_dependencia,
}


def main() -> None:
    """Carrega a base, executa o laço do menu e salva após cada ação bem-sucedida."""
    inventario = carregar()
    print(f"→ {len(inventario.ativos)} ativo(s) carregado(s) da base.")
    while True:
        mostrar_menu()
        opcao = ler_int("Escolha uma opção", minimo=0, maximo=max(OPCOES))
        if opcao == 0:
            print("\n→ Até logo!")
            break
        acao = ACOES.get(opcao)
        if acao is None:
            print("  ✗ Opção inválida, tente novamente.")
            continue
        try:
            acao(inventario)
            salvar(inventario)
        except (ValueError, KeyError) as erro:
            print(f"  ✗ Erro: {erro}")


if __name__ == "__main__":
    # força UTF-8 na saída: o terminal padrão do Windows (cp1252/850) não
    # imprime os símbolos do menu (═ ─ → ✗ ✓) e derruba o programa sem isso
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
