"""Modelo de domínio: enums, ativo, vulnerabilidade e o inventário em memória."""

from dataclasses import dataclass, field
from enum import Enum


class TipoAtivo(Enum):
    """Categorias de ativo, cada uma com o código inteiro usado no menu (R2)."""

    NOTEBOOK = 1
    SERVIDOR = 2
    ROTEADOR = 3
    SOFTWARE_LICENCIADO = 4
    APLICACAO_WEB = 5
    BANCO_DE_DADOS = 6

    @classmethod
    def por_codigo(cls, codigo: int) -> "TipoAtivo":
        """Converte o código digitado; lança ValueError se não existir."""
        return cls(codigo)

    def rotulo(self) -> str:
        """Nome legível para exibir no terminal."""
        return self.name.replace("_", " ").capitalize()


class Severidade(Enum):
    """Gravidade de uma vulnerabilidade."""

    BAIXA = "baixa"
    MEDIA = "media"
    ALTA = "alta"
    CRITICA = "critica"

    def rotulo(self) -> str:
        """Nome legível para exibir no terminal."""
        return self.name.capitalize()


class StatusVulnerabilidade(Enum):
    """Situação do tratamento de uma vulnerabilidade."""

    ABERTA = "aberta"
    EM_TRATAMENTO = "em tratamento"
    CORRIGIDA = "corrigida"
    ACEITA_COMO_RISCO = "aceita como risco"

    def rotulo(self) -> str:
        """Nome legível para exibir no terminal."""
        return self.value.capitalize()


@dataclass
class Vulnerabilidade:
    """Falha de segurança registrada em um ativo."""

    descricao: str
    categoria: str
    severidade: Severidade
    status: StatusVulnerabilidade


@dataclass
class Ativo:
    """Equipamento ou sistema de TI inventariado."""

    id: int
    nome: str
    responsavel: str
    setor: str
    tipo: TipoAtivo
    descricao: str = ""
    vulnerabilidades: list[Vulnerabilidade] = field(default_factory=list)


class Inventario:
    """Ativos em memória, indexados por id e por nome/hostname para busca em O(1)."""

    def __init__(self):
        self.ativos: dict[int, Ativo] = {}
        self.por_nome: dict[str, int] = {}  # nome/hostname -> id

    def adicionar(self, ativo: Ativo) -> None:
        """Inclui o ativo; lança ValueError se o id já existir."""
        if ativo.id in self.ativos:
            raise ValueError(f"Já existe um ativo com ID {ativo.id}.")
        self.ativos[ativo.id] = ativo
        self.por_nome[ativo.nome.lower()] = ativo.id

    def buscar_por_id(self, id_: int) -> Ativo | None:
        """Devolve o ativo com esse id, ou None."""
        return self.ativos.get(id_)

    def buscar_por_nome(self, nome: str) -> Ativo | None:
        """Devolve o ativo com esse nome/hostname (sem diferenciar maiúsculas), ou None."""
        id_ = self.por_nome.get(nome.lower())
        return self.ativos.get(id_) if id_ is not None else None

    def remover(self, id_: int) -> Ativo | None:
        """Remove e devolve o ativo (com suas vulnerabilidades), ou None se não existir."""
        ativo = self.ativos.pop(id_, None)
        if ativo:
            self.por_nome.pop(ativo.nome.lower(), None)
        return ativo
