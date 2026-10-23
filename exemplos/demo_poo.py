"""Demonstração do S3_01: polimorfismo, isinstance() e persistência JSON com recarga.

Uso (na raiz do projeto): python -m exemplos.demo_poo
"""

import sys
from pathlib import Path

from acoes_ativo import resumo_por_classe
from exemplos.dados_exemplo import inventario_exemplo
from persistencia import ativo_para_dict, carregar, salvar

ARQ_SAIDA = Path(__file__).with_name("inventario-exemplo.json")


def main() -> None:
    """Mostra a hierarquia em uso, grava em JSON, recarrega e confere que nada mudou."""
    original = inventario_exemplo()

    print("== Polimorfismo: o mesmo exibir_detalhes() em classes diferentes ==")
    for ativo in original.ativos.values():
        print(f"[{type(ativo).__name__}]")
        print(ativo.exibir_detalhes())

    print("\n== isinstance() ==")
    print(resumo_por_classe(list(original.ativos.values())))

    salvar(original, ARQ_SAIDA)
    recarregado = carregar(ARQ_SAIDA)
    print(f"\n== JSON gravado em {ARQ_SAIDA.name} e recarregado ==")
    for id_, ativo in recarregado.ativos.items():
        mesma_classe = type(ativo) is type(original.ativos[id_])
        mesmos_dados = ativo_para_dict(ativo) == ativo_para_dict(original.ativos[id_])
        ids_vulns = [v.id for v in ativo.vulnerabilidades]
        print(
            f"id {id_}: {type(ativo).__name__:<13} mesma classe={mesma_classe} "
            f"mesmos dados={mesmos_dados} vulnerabilidades={ids_vulns}"
        )
        assert mesma_classe and mesmos_dados


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
