"""Modelo de domínio: enums, hierarquia de ativos, vulnerabilidade e o inventário em memória."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import ClassVar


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
    """Falha de segurança registrada em um ativo. O id é atribuído pelo Inventario (0 = novo)."""

    descricao: str
    categoria: str
    severidade: Severidade
    status: StatusVulnerabilidade
    id: int = 0


@dataclass
class Ativo(ABC):
    """Base abstrata de todo ativo de TI. Um ativo TEM vulnerabilidades (composição)."""

    # campos específicos de cada subclasse -> rótulo exibido ao usuário
    CAMPOS_EXTRAS: ClassVar[dict[str, str]] = {}

    id: int
    nome: str
    responsavel: str
    setor: str
    descricao: str = ""
    vulnerabilidades: list[Vulnerabilidade] = field(default_factory=list)
    # id do equipamento do qual este depende -> fração do risco dele transmitida a este (A_ij)
    dependencias: dict[int, float] = field(default_factory=dict)

    @property
    @abstractmethod
    def tipo(self) -> TipoAtivo:
        """Categoria do ativo; cada subclasse define a sua."""

    def extras(self) -> dict[str, str]:
        """Valores dos campos específicos da subclasse."""
        return {campo: getattr(self, campo) for campo in self.CAMPOS_EXTRAS}

    def exibir_detalhes(self) -> str:
        """Texto com os dados comuns a todo ativo; as subclasses acrescentam os seus."""
        linhas = [
            f"    Id..........: {self.id}",
            f"    Nome........: {self.nome}",
            f"    Responsável.: {self.responsavel}",
            f"    Setor.......: {self.setor}",
            f"    Tipo........: {self.tipo.rotulo()}",
        ]
        if self.descricao:
            linhas.append(f"    Descrição...: {self.descricao}")
        return "\n".join(linhas)


@dataclass
class Notebook(Ativo):
    """Estação de trabalho portátil."""

    CAMPOS_EXTRAS: ClassVar[dict[str, str]] = {"sistema_operacional": "Sistema operacional"}

    sistema_operacional: str = ""

    @property
    def tipo(self) -> TipoAtivo:
        return TipoAtivo.NOTEBOOK

    def exibir_detalhes(self) -> str:
        return super().exibir_detalhes() + f"\n    Sist. oper..: {self.sistema_operacional or '—'}"


@dataclass
class Servidor(Ativo):
    """Servidor físico ou virtual, identificado também pelo endereço IP."""

    CAMPOS_EXTRAS: ClassVar[dict[str, str]] = {"endereco_ip": "Endereço IP"}

    endereco_ip: str = ""

    @property
    def tipo(self) -> TipoAtivo:
        return TipoAtivo.SERVIDOR

    def exibir_detalhes(self) -> str:
        return super().exibir_detalhes() + f"\n    IP..........: {self.endereco_ip or '—'}"


@dataclass
class Roteador(Ativo):
    """Equipamento de rede; o firmware desatualizado é fonte comum de vulnerabilidades."""

    CAMPOS_EXTRAS: ClassVar[dict[str, str]] = {"versao_firmware": "Versão do firmware"}

    versao_firmware: str = ""

    @property
    def tipo(self) -> TipoAtivo:
        return TipoAtivo.ROTEADOR

    def exibir_detalhes(self) -> str:
        return super().exibir_detalhes() + f"\n    Firmware....: {self.versao_firmware or '—'}"


@dataclass
class AtivoGenerico(Ativo):
    """Software licenciado, aplicação web e banco de dados: sem campos específicos."""

    categoria: TipoAtivo = TipoAtivo.SOFTWARE_LICENCIADO

    @property
    def tipo(self) -> TipoAtivo:
        return self.categoria


# cada fração de dependência e a soma de cada linha de A precisam ficar abaixo deste valor
FRACAO_LIMITE = 1.0

CLASSES_POR_TIPO: dict[TipoAtivo, type[Ativo]] = {
    TipoAtivo.NOTEBOOK: Notebook,
    TipoAtivo.SERVIDOR: Servidor,
    TipoAtivo.ROTEADOR: Roteador,
}


def classe_do_tipo(tipo: TipoAtivo) -> type[Ativo]:
    """Subclasse que representa o tipo; os tipos sem classe própria usam AtivoGenerico."""
    return CLASSES_POR_TIPO.get(tipo, AtivoGenerico)


def criar_ativo(tipo: TipoAtivo, **dados) -> Ativo:
    """Fábrica: instancia a subclasse certa para o tipo com os dados comuns e extras."""
    classe = classe_do_tipo(tipo)
    if classe is AtivoGenerico:
        return AtivoGenerico(categoria=tipo, **dados)
    return classe(**dados)


def converter_tipo(ativo: Ativo, novo_tipo: TipoAtivo, **extras) -> Ativo:
    """Novo objeto do tipo pedido com os mesmos dados comuns e as mesmas vulnerabilidades."""
    return criar_ativo(
        novo_tipo,
        id=ativo.id,
        nome=ativo.nome,
        responsavel=ativo.responsavel,
        setor=ativo.setor,
        descricao=ativo.descricao,
        vulnerabilidades=ativo.vulnerabilidades,
        dependencias=ativo.dependencias,
        **extras,
    )


class Inventario:
    """Ativos em memória, indexados por id e por nome/hostname para busca em O(1)."""

    def __init__(self):
        self.ativos: dict[int, Ativo] = {}
        self.por_nome: dict[str, int] = {}  # nome/hostname -> id

    def adicionar(self, ativo: Ativo) -> None:
        """Inclui o ativo; lança ValueError se o id ou o nome já existirem."""
        if ativo.id in self.ativos:
            raise ValueError(f"Já existe um ativo com ID {ativo.id}.")
        if ativo.nome.lower() in self.por_nome:
            raise ValueError(f"Já existe um ativo com o nome '{ativo.nome}'.")
        self.ativos[ativo.id] = ativo
        self.por_nome[ativo.nome.lower()] = ativo.id
        # numera depois de incluir, para cada vulnerabilidade nova ver as anteriores já numeradas
        for vuln in ativo.vulnerabilidades:
            self._numerar(vuln)

    def substituir(self, ativo: Ativo) -> None:
        """Troca o objeto de um ativo existente (mesmo id e nome), por exemplo ao mudar o tipo."""
        if ativo.id not in self.ativos:
            raise ValueError(f"Não existe ativo com ID {ativo.id}.")
        self.ativos[ativo.id] = ativo

    def registrar_vulnerabilidade(self, ativo: Ativo, vuln: Vulnerabilidade) -> None:
        """Numera a vulnerabilidade e a vincula ao ativo."""
        self._numerar(vuln)
        ativo.vulnerabilidades.append(vuln)

    def buscar_por_id(self, id_: int) -> Ativo | None:
        """Devolve o ativo com esse id, ou None."""
        return self.ativos.get(id_)

    def buscar_por_nome(self, nome: str) -> Ativo | None:
        """Devolve o ativo com esse nome/hostname (sem diferenciar maiúsculas), ou None."""
        id_ = self.por_nome.get(nome.lower())
        return self.ativos.get(id_) if id_ is not None else None

    def remover(self, id_: int) -> Ativo | None:
        """Remove e devolve o ativo (com suas vulnerabilidades), ou None se não existir.

        As dependências de outros equipamentos para ele também são apagadas.
        """
        ativo = self.ativos.pop(id_, None)
        if ativo:
            self.por_nome.pop(ativo.nome.lower(), None)
            for outro in self.ativos.values():
                outro.dependencias.pop(id_, None)
        return ativo

    def definir_dependencia(self, id_dependente: int, id_origem: int, fracao: float) -> None:
        """A[dependente][origem] = fração; 0 remove a dependência.

        Lança ValueError se algum id não existir, se o equipamento depender de si mesmo, se a
        fração sair de [0, 1) ou se a soma da linha chegar a 1 (I − A deixaria de ser
        estritamente diagonal dominante e poderia não ser invertível).
        """
        dependente = self.buscar_por_id(id_dependente)
        if dependente is None or self.buscar_por_id(id_origem) is None:
            raise ValueError("Os dois equipamentos precisam estar cadastrados.")
        if id_dependente == id_origem:
            raise ValueError("Um equipamento não pode depender de si mesmo (A_ii = 0).")
        if not 0 <= fracao < FRACAO_LIMITE:
            raise ValueError("A fração da dependência deve estar no intervalo [0, 1).")
        outras = sum(f for origem, f in dependente.dependencias.items() if origem != id_origem)
        if outras + fracao >= FRACAO_LIMITE:
            raise ValueError(
                f"A soma das dependências de '{dependente.nome}' ficaria {outras + fracao:.2f}; "
                "ela precisa ser menor que 1."
            )
        if fracao == 0:
            dependente.dependencias.pop(id_origem, None)
        else:
            dependente.dependencias[id_origem] = fracao

    def _numerar(self, vuln: Vulnerabilidade) -> None:
        if vuln.id == 0:
            vuln.id = self._proximo_id_vulnerabilidade()

    def _proximo_id_vulnerabilidade(self) -> int:
        ids = [v.id for a in self.ativos.values() for v in a.vulnerabilidades]
        return max(ids, default=0) + 1
