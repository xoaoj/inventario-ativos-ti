"""Casos de uso de vulnerabilidade no menu: cadastrar e listar por ativo."""

from acoes_ativo import MSG_NAO_ENCONTRADO, buscar_ativo_interativo
from entrada import ler_vulnerabilidade
from modelos import Inventario


def cadastrar_vulnerabilidade(inventario: Inventario) -> None:
    """Adiciona uma vulnerabilidade a um ativo já cadastrado."""
    print("\n▸ Cadastrar vulnerabilidade")
    ativo = buscar_ativo_interativo(inventario)
    if ativo is None:
        print(MSG_NAO_ENCONTRADO)
        return
    vuln = ler_vulnerabilidade()
    inventario.registrar_vulnerabilidade(ativo, vuln)
    print(f"  ✓ Vulnerabilidade {vuln.id} cadastrada no ativo '{ativo.nome}'.")


def ver_vulnerabilidades(inventario: Inventario) -> None:
    """Lista as vulnerabilidades de um ativo."""
    print("\n▸ Ver vulnerabilidades")
    ativo = buscar_ativo_interativo(inventario)
    if ativo is None:
        print(MSG_NAO_ENCONTRADO)
        return
    if not ativo.vulnerabilidades:
        print(f"  ℹ O ativo '{ativo.nome}' está sem vulnerabilidades registradas.")
        return

    print(f"  Vulnerabilidades do ativo '{ativo.nome}':")
    for vuln in ativo.vulnerabilidades:
        print(f"    #{vuln.id} {vuln.descricao}")
        print(f"       Categoria..: {vuln.categoria}")
        print(f"       Severidade.: {vuln.severidade.rotulo()}")
        print(f"       Status.....: {vuln.status.rotulo()}")
