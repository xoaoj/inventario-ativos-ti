"""Inventário de exemplo: 3 equipamentos e 4 vulnerabilidades, reutilizado pelas demonstrações."""

from modelos import (
    AtivoGenerico,
    Inventario,
    Notebook,
    Roteador,
    Servidor,
    Severidade,
    StatusVulnerabilidade,
    TipoAtivo,
    Vulnerabilidade,
)


def _vuln(descricao: str, categoria: str, severidade: Severidade) -> Vulnerabilidade:
    return Vulnerabilidade(descricao, categoria, severidade, StatusVulnerabilidade.ABERTA)


def inventario_exemplo() -> Inventario:
    """Servidor web, roteador de borda e notebook, mais um banco de dados sem vulnerabilidades."""
    inventario = Inventario()
    inventario.adicionar(
        Servidor(
            id=1,
            nome="srv-web01",
            responsavel="Ana",
            setor="Datacenter",
            endereco_ip="10.0.0.10",
            vulnerabilidades=[
                _vuln("OpenSSL desatualizado", "software desatualizado", Severidade.CRITICA),
                _vuln("SSH com login de root", "falha de configuração", Severidade.ALTA),
            ],
        )
    )
    inventario.adicionar(
        Roteador(
            id=2,
            nome="rt-borda",
            responsavel="Bruno",
            setor="Rede",
            versao_firmware="1.2.0",
            vulnerabilidades=[
                _vuln("Senha padrão de fábrica", "senha fraca", Severidade.ALTA),
                _vuln("SSH com login de root", "falha de configuração", Severidade.ALTA),
            ],
        )
    )
    inventario.adicionar(
        Notebook(
            id=3,
            nome="nb-financeiro",
            responsavel="Carla",
            setor="Financeiro",
            sistema_operacional="Windows 11",
            vulnerabilidades=[
                _vuln("Disco sem criptografia", "proteção de dados", Severidade.MEDIA),
            ],
        )
    )
    inventario.adicionar(
        AtivoGenerico(
            id=4,
            nome="db-clientes",
            responsavel="Ana",
            setor="Datacenter",
            categoria=TipoAtivo.BANCO_DE_DADOS,
        )
    )
    return inventario
