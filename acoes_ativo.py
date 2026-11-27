"""Casos de uso de ativo no menu: cadastrar, consultar, atualizar e excluir."""

from entrada import (
    confirmar,
    ler_int,
    ler_nao_vazio,
    ler_opcional,
    ler_tipo_ativo,
    ler_vulnerabilidade,
)
from modelos import (
    Ativo,
    Inventario,
    Notebook,
    Roteador,
    Servidor,
    TipoAtivo,
    Vulnerabilidade,
    classe_do_tipo,
    converter_tipo,
    criar_ativo,
)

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


def _ler_extras(tipo: TipoAtivo, atuais: dict[str, str] | None = None) -> dict[str, str]:
    """Lê os campos específicos da subclasse do tipo; em branco mantém o valor atual."""
    atuais = atuais or {}
    return {
        campo: ler_opcional(rotulo, atuais.get(campo, ""))
        for campo, rotulo in classe_do_tipo(tipo).CAMPOS_EXTRAS.items()
    }


def cadastrar_ativo(inventario: Inventario) -> None:
    """Lê os dados de um ativo novo e o adiciona ao inventário."""
    print("\n▸ Cadastrar ativo")
    id_ = ler_int("Id do ativo")
    nome = ler_nao_vazio("Nome/hostname")
    responsavel = ler_nao_vazio("Responsável")
    setor = ler_nao_vazio("Setor/localização")
    tipo = ler_tipo_ativo()
    ativo = criar_ativo(
        tipo,
        id=id_,
        nome=nome,
        responsavel=responsavel,
        setor=setor,
        **_ler_extras(tipo),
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
    """Mostra os campos de um ativo; cada subclasse decide o que exibir (polimorfismo)."""
    print(ativo.exibir_detalhes())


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
    for campo, valor in _ler_extras(ativo.tipo, ativo.extras()).items():
        setattr(ativo, campo, valor)
    if confirmar(f"  Trocar tipo (atual: {ativo.tipo.rotulo()})?"):
        # outro tipo é outra classe: cria um objeto novo com os mesmos dados e vulnerabilidades
        novo_tipo = ler_tipo_ativo()
        inventario.substituir(converter_tipo(ativo, novo_tipo, **_ler_extras(novo_tipo)))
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


def resumo_por_classe(ativos: list[Ativo]) -> dict[str, int]:
    """Conta os ativos por classe usando isinstance()."""
    contagem = {"Notebooks": 0, "Servidores": 0, "Roteadores": 0, "Outros": 0}
    for ativo in ativos:
        if isinstance(ativo, Notebook):
            contagem["Notebooks"] += 1
        elif isinstance(ativo, Servidor):
            contagem["Servidores"] += 1
        elif isinstance(ativo, Roteador):
            contagem["Roteadores"] += 1
        else:
            contagem["Outros"] += 1
    return contagem


def listar_ativos(inventario: Inventario) -> None:
    """Percorre ativos de classes diferentes chamando o mesmo método (polimorfismo)."""
    print("\n▸ Listar ativos")
    ativos = list(inventario.ativos.values())
    if not ativos:
        print("  ℹ Nenhum ativo cadastrado.")
        return
    for ativo in ativos:
        print(ativo.exibir_detalhes())
        print("    " + "·" * 30)
    resumo = ", ".join(f"{nome}: {qtd}" for nome, qtd in resumo_por_classe(ativos).items())
    print(f"  Total {len(ativos)} — {resumo}")
