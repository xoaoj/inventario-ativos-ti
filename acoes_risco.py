"""Opções 10 (Riscos) e 11 (Dependência entre equipamentos) do menu: só entrada e saída."""

from entrada import ler_int
from modelos import Inventario
from risco.analise import analisar
from risco.grafo import afetados_por

ESCALA_FRACAO = 100  # a fração é digitada em porcentagem inteira (50 = 0,5)


def consultar_riscos(inventario: Inventario) -> None:
    """Mostra o risco próprio e o efetivo de cada equipamento, ou o aviso de I − A singular."""
    print("\n▸ Riscos dos equipamentos")
    analise = analisar(inventario)
    if not analise.equipamentos:
        print(f"  ℹ {analise.aviso}")
        return

    print(f"  det(I − A) = {analise.determinante:.4f}   cond(I − A) = {analise.condicao:.2f}")
    if analise.aviso:
        print(f"  ✗ {analise.aviso}")
    elif analise.ciclo:
        ciclo = " → ".join(map(str, analise.ciclo))
        print(f"  ℹ Dependência circular {ciclo}: permitida, porque cada linha de A soma < 1.")
    print(f"    {'Id':>4}  {'Equipamento':<20} {'Próprio':>9} {'Efetivo':>9}")
    for item in analise.equipamentos:
        efetivo = "—" if item.efetivo is None else f"{item.efetivo:9.2f}"
        print(f"    {item.id:>4}  {item.nome:<20} {item.proprio:9.2f} {efetivo:>9}")


def cadastrar_dependencia(inventario: Inventario) -> None:
    """Registra quanto do risco de um equipamento é transmitido a outro (0% remove)."""
    print("\n▸ Dependência entre equipamentos")
    id_dependente = ler_int("Id do equipamento que depende")
    id_origem = ler_int("Id do equipamento do qual ele depende")
    porcentagem = ler_int("Fração do risco transmitida, em % (0 remove)", minimo=0, maximo=99)
    # lança ValueError (tratado no menu) se a regra das dependências for violada
    inventario.definir_dependencia(id_dependente, id_origem, porcentagem / ESCALA_FRACAO)
    print(f"  ✓ {id_dependente} recebe {porcentagem}% do risco de {id_origem}.")
    afetados = afetados_por(inventario, id_origem)
    if afetados:
        print(f"  ℹ O risco de {id_origem} agora chega a: {', '.join(map(str, afetados))}.")
