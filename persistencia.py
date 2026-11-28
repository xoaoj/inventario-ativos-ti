"""Gravação do inventário em JSON (dados/inventario.json) e leitura, com migração do CSV antigo."""

import csv
import json
from pathlib import Path

from modelos import (
    Ativo,
    Inventario,
    Severidade,
    StatusVulnerabilidade,
    TipoAtivo,
    Vulnerabilidade,
    classe_do_tipo,
    criar_ativo,
)

PASTA_DADOS = Path("dados")
ARQ_JSON = PASTA_DADOS / "inventario.json"

# formato da Sprint 2, lido só para migrar a base antiga
ARQ_CSV_ATIVOS = PASTA_DADOS / "ativos.txt"
ARQ_CSV_VULNS = PASTA_DADOS / "vulnerabilidades.txt"
SEPARADOR_CSV = ";"


def vulnerabilidade_para_dict(vuln: Vulnerabilidade) -> dict:
    """Converte a vulnerabilidade em dicionário serializável."""
    return {
        "id": vuln.id,
        "descricao": vuln.descricao,
        "categoria": vuln.categoria,
        "severidade": vuln.severidade.value,
        "status": vuln.status.value,
    }


def vulnerabilidade_de_dict(dados: dict) -> Vulnerabilidade:
    """Reconstrói a vulnerabilidade; lança KeyError/ValueError se o dicionário for inválido."""
    return Vulnerabilidade(
        id=int(dados.get("id", 0)),
        descricao=dados["descricao"],
        categoria=dados["categoria"],
        severidade=Severidade(dados["severidade"]),
        status=StatusVulnerabilidade(dados["status"]),
    )


def ativo_para_dict(ativo: Ativo) -> dict:
    """Converte o ativo em dicionário com o campo 'tipo', que diz qual classe recriar."""
    return {
        "tipo": ativo.tipo.name,
        "id": ativo.id,
        "nome": ativo.nome,
        "responsavel": ativo.responsavel,
        "setor": ativo.setor,
        "descricao": ativo.descricao,
        **ativo.extras(),
        "vulnerabilidades": [vulnerabilidade_para_dict(v) for v in ativo.vulnerabilidades],
        "dependencias": [
            {"ativo_id": origem, "fracao": fracao} for origem, fracao in ativo.dependencias.items()
        ],
    }


def ativo_de_dict(dados: dict) -> Ativo:
    """Recria o objeto da subclasse indicada por 'tipo', preservando ids e vulnerabilidades."""
    tipo = TipoAtivo[dados["tipo"]]
    extras = {campo: dados.get(campo, "") for campo in classe_do_tipo(tipo).CAMPOS_EXTRAS}
    return criar_ativo(
        tipo,
        id=int(dados["id"]),
        nome=dados["nome"],
        responsavel=dados["responsavel"],
        setor=dados["setor"],
        descricao=dados.get("descricao", ""),
        vulnerabilidades=[vulnerabilidade_de_dict(v) for v in dados.get("vulnerabilidades", [])],
        dependencias={
            int(d["ativo_id"]): float(d["fracao"]) for d in dados.get("dependencias", [])
        },
        **extras,
    )


def salvar(inventario: Inventario, caminho: Path = ARQ_JSON) -> None:
    """Grava todos os ativos (com suas vulnerabilidades aninhadas) em JSON."""
    caminho.parent.mkdir(parents=True, exist_ok=True)
    conteudo = [ativo_para_dict(a) for a in inventario.ativos.values()]
    caminho.write_text(json.dumps(conteudo, ensure_ascii=False, indent=2), encoding="utf-8")


def _carregar_json(caminho: Path, inventario: Inventario) -> None:
    for dados in json.loads(caminho.read_text(encoding="utf-8")):
        try:
            inventario.adicionar(ativo_de_dict(dados))
        except (ValueError, KeyError, TypeError) as erro:
            print(f"  ✗ Ativo ignorado em {caminho.name}: {dados.get('id')} ({erro})")
    _validar_dependencias(inventario, caminho)


def _validar_dependencias(inventario: Inventario, caminho: Path) -> None:
    # as dependências só podem ser conferidas depois que todos os ativos foram carregados
    for ativo in inventario.ativos.values():
        lidas, ativo.dependencias = ativo.dependencias, {}
        for origem, fracao in lidas.items():
            try:
                inventario.definir_dependencia(ativo.id, origem, fracao)
            except ValueError as erro:
                print(f"  ✗ Dependência {ativo.id}←{origem} ignorada em {caminho.name} ({erro})")


def _ler_csv(caminho: Path) -> list[dict]:
    with open(caminho, newline="", encoding="utf-8") as arq:
        return list(csv.DictReader(arq, delimiter=SEPARADOR_CSV))


def _migrar_csv(inventario: Inventario) -> None:
    for linha in _ler_csv(ARQ_CSV_ATIVOS):
        try:
            inventario.adicionar(
                criar_ativo(
                    TipoAtivo.por_codigo(int(linha["tipo"])),
                    id=int(linha["id"]),
                    nome=linha["nome"],
                    responsavel=linha["responsavel"],
                    setor=linha["setor"],
                    descricao=linha.get("descricao") or "",
                )
            )
        except (ValueError, KeyError) as erro:
            print(f"  ✗ Linha ignorada em {ARQ_CSV_ATIVOS.name}: {linha} ({erro})")

    if not ARQ_CSV_VULNS.exists():
        return
    for linha in _ler_csv(ARQ_CSV_VULNS):
        try:
            ativo = inventario.buscar_por_id(int(linha["ativo_id"]))
            if ativo is None:
                raise ValueError("ativo inexistente")
            inventario.registrar_vulnerabilidade(ativo, vulnerabilidade_de_dict(linha))
        except (ValueError, KeyError) as erro:
            print(f"  ✗ Linha ignorada em {ARQ_CSV_VULNS.name}: {linha} ({erro})")


def carregar(caminho: Path = ARQ_JSON) -> Inventario:
    """Lê o JSON; se ele ainda não existir, migra a base CSV da Sprint 2 (se houver)."""
    inventario = Inventario()
    if caminho.exists():
        _carregar_json(caminho, inventario)
    elif ARQ_CSV_ATIVOS.exists():
        print("→ Migrando a base CSV antiga para JSON.")
        _migrar_csv(inventario)
    return inventario
