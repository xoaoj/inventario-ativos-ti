"""Leitura e gravação do inventário em arquivos-texto CSV na pasta dados/."""

import csv
from pathlib import Path

from modelos import (
    Ativo,
    Inventario,
    Severidade,
    StatusVulnerabilidade,
    TipoAtivo,
    Vulnerabilidade,
)

PASTA_DADOS = Path("dados")
ARQ_ATIVOS = PASTA_DADOS / "ativos.txt"
ARQ_VULNS = PASTA_DADOS / "vulnerabilidades.txt"

CAMPOS_ATIVO = ["id", "nome", "responsavel", "setor", "tipo", "descricao"]
CAMPOS_VULN = ["ativo_id", "descricao", "categoria", "severidade", "status"]
SEPARADOR = ";"


def _gravar_csv(caminho: Path, campos: list[str], linhas: list[dict]) -> None:
    with open(caminho, "w", newline="", encoding="utf-8") as arq:
        escritor = csv.DictWriter(arq, fieldnames=campos, delimiter=SEPARADOR)
        escritor.writeheader()
        escritor.writerows(linhas)


def _ler_csv(caminho: Path) -> list[dict]:
    if not caminho.exists():
        return []
    with open(caminho, newline="", encoding="utf-8") as arq:
        return list(csv.DictReader(arq, delimiter=SEPARADOR))


def salvar(inventario: Inventario) -> None:
    """Grava ativos e vulnerabilidades em dados/, sobrescrevendo os arquivos."""
    PASTA_DADOS.mkdir(exist_ok=True)
    ativos = [
        {
            "id": ativo.id,
            "nome": ativo.nome,
            "responsavel": ativo.responsavel,
            "setor": ativo.setor,
            "tipo": ativo.tipo.value,
            "descricao": ativo.descricao,
        }
        for ativo in inventario.ativos.values()
    ]
    vulnerabilidades = [
        {
            "ativo_id": ativo.id,
            "descricao": vuln.descricao,
            "categoria": vuln.categoria,
            "severidade": vuln.severidade.value,
            "status": vuln.status.value,
        }
        for ativo in inventario.ativos.values()
        for vuln in ativo.vulnerabilidades
    ]
    _gravar_csv(ARQ_ATIVOS, CAMPOS_ATIVO, ativos)
    _gravar_csv(ARQ_VULNS, CAMPOS_VULN, vulnerabilidades)


def _ativo_da_linha(linha: dict) -> Ativo:
    return Ativo(
        id=int(linha["id"]),
        nome=linha["nome"],
        responsavel=linha["responsavel"],
        setor=linha["setor"],
        tipo=TipoAtivo.por_codigo(int(linha["tipo"])),
        descricao=linha.get("descricao") or "",
    )


def _vulnerabilidade_da_linha(linha: dict) -> Vulnerabilidade:
    return Vulnerabilidade(
        descricao=linha["descricao"],
        categoria=linha["categoria"],
        severidade=Severidade(linha["severidade"]),
        status=StatusVulnerabilidade(linha["status"]),
    )


def _carregar_ativos(inventario: Inventario) -> None:
    for linha in _ler_csv(ARQ_ATIVOS):
        try:
            inventario.adicionar(_ativo_da_linha(linha))
        except (ValueError, KeyError) as erro:
            print(f"  ✗ Linha ignorada em {ARQ_ATIVOS.name}: {linha} ({erro})")


def _carregar_vulnerabilidades(inventario: Inventario) -> None:
    for linha in _ler_csv(ARQ_VULNS):
        try:
            ativo = inventario.buscar_por_id(int(linha["ativo_id"]))
            if ativo is None:
                raise ValueError("ativo inexistente")
            ativo.vulnerabilidades.append(_vulnerabilidade_da_linha(linha))
        except (ValueError, KeyError) as erro:
            print(f"  ✗ Linha ignorada em {ARQ_VULNS.name}: {linha} ({erro})")


def carregar() -> Inventario:
    """Monta o inventário a partir de dados/, ignorando linhas inválidas com aviso."""
    inventario = Inventario()
    _carregar_ativos(inventario)
    _carregar_vulnerabilidades(inventario)
    return inventario
