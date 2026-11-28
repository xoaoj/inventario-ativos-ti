"""Requisito 4 do Trabalho 02: riscos próprio e efetivo de cada equipamento, dos dados salvos.

Monta M, v e A do inventário persistido, verifica se I − A é invertível e só então resolve
(I − A)x = b.
"""

from dataclasses import dataclass, field

import numpy as np

from modelos import Inventario
from risco.grafo import encontrar_ciclo
from risco.matrizes import NOTA_CVSS_POR_SEVERIDADE, risco_proprio
from risco.sistemas import eh_singular, matriz_do_sistema

# acima deste número de condição a solução perde praticamente todos os dígitos confiáveis
LIMITE_CONDICAO = 1e12


@dataclass
class ModeloRisco:
    """M (equipamentos × vulnerabilidades), v (notas CVSS) e A (dependências), na ordem de ids."""

    ids: list[int]
    nomes: list[str]
    vulnerabilidades: list[str]
    incidencia: np.ndarray
    notas_cvss: np.ndarray
    dependencias: np.ndarray


@dataclass
class RiscoEquipamento:
    """Risco de um equipamento; efetivo é None quando o sistema não pôde ser resolvido."""

    id: int
    nome: str
    proprio: float
    efetivo: float | None


@dataclass
class AnaliseRisco:
    """Resultado da análise, com o diagnóstico da matriz I − A."""

    equipamentos: list[RiscoEquipamento]
    invertivel: bool
    determinante: float
    condicao: float
    aviso: str = ""
    # ciclo de dependências achado pela DFS (S4_10), como [a, b, ..., a]; vazio se não houver
    ciclo: list[int] = field(default_factory=list)


def montar_modelo(inventario: Inventario) -> ModeloRisco:
    """Uma linha por equipamento (todos, mesmo sem vulnerabilidade, porque podem herdar risco).

    Vulnerabilidades com a mesma descrição em equipamentos diferentes são a mesma coluna de M.
    """
    ativos = sorted(inventario.ativos.values(), key=lambda a: a.id)
    ids = [a.id for a in ativos]
    severidade_por_vuln = {}
    for ativo in ativos:
        for vuln in ativo.vulnerabilidades:
            severidade_por_vuln.setdefault(vuln.descricao, vuln.severidade)
    vulnerabilidades = list(severidade_por_vuln)

    incidencia = np.zeros((len(ativos), len(vulnerabilidades)))
    dependencias = np.zeros((len(ativos), len(ativos)))
    for linha, ativo in enumerate(ativos):
        for vuln in ativo.vulnerabilidades:
            incidencia[linha, vulnerabilidades.index(vuln.descricao)] = 1
        for origem, fracao in ativo.dependencias.items():
            dependencias[linha, ids.index(origem)] = fracao

    notas = np.array([NOTA_CVSS_POR_SEVERIDADE[severidade_por_vuln[v]] for v in vulnerabilidades])
    return ModeloRisco(
        ids, [a.nome for a in ativos], vulnerabilidades, incidencia, notas, dependencias
    )


def analisar(inventario: Inventario) -> AnaliseRisco:
    """Calcula b = Mv e, se I − A for invertível e bem condicionada, x = (I − A)⁻¹b via solve."""
    modelo = montar_modelo(inventario)
    if not modelo.ids:
        return AnaliseRisco([], False, 0.0, 0.0, "Nenhum equipamento cadastrado.")

    proprio = risco_proprio(modelo.incidencia, modelo.notas_cvss)
    coeficientes = matriz_do_sistema(modelo.dependencias)
    determinante = float(np.linalg.det(coeficientes))
    condicao = float(np.linalg.cond(coeficientes))

    ciclo = encontrar_ciclo(inventario)
    aviso = ""
    if eh_singular(coeficientes):
        aviso = "I − A não é invertível (determinante ≈ 0): o risco efetivo não pode ser calculado."
        if ciclo:
            aviso += f" O risco circula no ciclo {' → '.join(map(str, ciclo))}."
    elif condicao > LIMITE_CONDICAO:
        aviso = f"I − A é mal condicionada (cond = {condicao:.1e}): a solução não é confiável."
    invertivel = not aviso
    # solve resolve sem formar a inversa: menos operações e menos erro de arredondamento
    efetivo = np.linalg.solve(coeficientes, proprio) if invertivel else [None] * len(proprio)

    equipamentos = [
        RiscoEquipamento(id_, nome, float(p), None if e is None else float(e))
        for id_, nome, p, e in zip(modelo.ids, modelo.nomes, proprio, efetivo)
    ]
    return AnaliseRisco(equipamentos, invertivel, determinante, condicao, aviso, ciclo)
