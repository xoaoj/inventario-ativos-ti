"""Casos de uso de ativo no menu: cadastrar, consultar, atualizar e excluir."""

from entrada import (
    confirmar,
    ler_int,
    ler_nao_vazio,
    ler_opcional,
    ler_tipo_ativo,
    ler_vulnerabilidade,
)
from modelos import Ativo, Inventario, Vulnerabilidade

BUSCA_POR_ID = 1
BUSCA_POR_NOME = 2
MSG_NAO_ENCONTRADO = "  ✗ Ativo não encontrado."


def _ler_vulnerabilidades_iniciais() -> list[Vulnerabilidade]:
    """Cadastra vulnerabilidades junto com o ativo (R3) até o usuário dizer que não quer mais."""
    vulnerabilidades: list[Vulnerabilidade] = []
    if not confirmar("Cadastrar vulnerabilidades iniciais agora?"):
        return vulnerabilidades
    while True:
        vulnerabilidades.append(ler_vulnerabilidade())
        if not confirmar("  Cadastrar outra vulnerabilidade?"):
            return vulnerabilidades


def cadastrar_ativo(inventario: Inventario) -> None:
    """Lê os dados de um ativo novo e o adiciona ao inventário."""
    print("\n▸ Cadastrar ativo")
    ativo = Ativo(
        id=ler_int("Id do ativo"),
        nome=ler_nao_vazio("Nome/hostname"),
        responsavel=ler_nao_vazio("Responsável"),
        setor=ler_nao_vazio("Setor/localização"),
        tipo=ler_tipo_ativo(),
        descricao=ler_opcional("Descrição (opcional)", ""),
        vulnerabilidades=_ler_vulnerabilidades_iniciais(),
    )
    inventario.adicionar(ativo)  # lança ValueError se o id já existir
    qtd_vulns = len(ativo.vulnerabilidades)
    print(f"  ✓ Ativo '{ativo.nome}' cadastrado (id {ativo.id}, {qtd_vulns} vulnerabilidade(s)).")


def buscar_ativo_interativo(inventario: Inventario) -> Ativo | None:
    """Pergunta se a busca é por id ou por nome e devolve o ativo (ou None)."""
    print("  Buscar por:")
    print(f"    [{BUSCA_POR_ID}] Id")
    print(f"    [{BUSCA_POR_NOME}] Nome/hostname")
    opcao = ler_int("Opção", minimo=BUSCA_POR_ID, maximo=BUSCA_POR_NOME)
    if opcao == BUSCA_POR_ID:
        return inventario.buscar_por_id(ler_int("Id"))
    return inventario.buscar_por_nome(ler_nao_vazio("Nome/hostname"))


def imprimir_ativo(ativo: Ativo) -> None:
    """Mostra os campos de um ativo, um por linha."""
    print(f"    Id..........: {ativo.id}")
    print(f"    Nome........: {ativo.nome}")
    print(f"    Responsável.: {ativo.responsavel}")
    print(f"    Setor.......: {ativo.setor}")
    print(f"    Tipo........: {ativo.tipo.rotulo()}")
    if ativo.descricao:
        print(f"    Descrição...: {ativo.descricao}")


def consultar_ativo(inventario: Inventario) -> None:
    """Busca um ativo e mostra seus dados."""
    print("\n▸ Consultar ativo")
    ativo = buscar_ativo_interativo(inventario)
    if ativo is None:
        print(MSG_NAO_ENCONTRADO)
        return
    imprimir_ativo(ativo)


def atualizar_ativo(inventario: Inventario) -> None:
    """Atualiza responsável, setor, descrição e tipo de um ativo existente."""
    print("\n▸ Atualizar ativo")
    ativo = buscar_ativo_interativo(inventario)
    if ativo is None:
        print(MSG_NAO_ENCONTRADO)
        return

    # o nome fica de fora de propósito: é a chave do índice por_nome do Inventario,
    # e o requisito R5 só pede responsável, setor, tipo e descrição
    print("  ℹ Deixe em branco para manter o valor atual.")
    ativo.responsavel = ler_opcional("Responsável", ativo.responsavel)
    ativo.setor = ler_opcional("Setor", ativo.setor)
    ativo.descricao = ler_opcional("Descrição", ativo.descricao)
    if confirmar(f"  Trocar tipo (atual: {ativo.tipo.rotulo()})?"):
        ativo.tipo = ler_tipo_ativo()
    print("  ✓ Ativo atualizado.")


def excluir_ativo(inventario: Inventario) -> None:
    """Remove um ativo e, junto, suas vulnerabilidades."""
    print("\n▸ Excluir ativo")
    ativo = inventario.remover(ler_int("Id do ativo a excluir"))
    if ativo is None:
        print(MSG_NAO_ENCONTRADO)
        return
    qtd_vulns = len(ativo.vulnerabilidades)
    print(f"  ✓ Ativo '{ativo.nome}' removido (junto com {qtd_vulns} vulnerabilidade(s)).")
