"""Formato JSON aceito e devolvido pela API, validado pelo Pydantic (erro de validação = 422)."""

# modelos Pydantic são só declarações de dados, sem métodos públicos
# pylint: disable=too-few-public-methods

from pydantic import BaseModel, Field, PositiveInt, field_validator

from modelos import Severidade, StatusVulnerabilidade, TipoAtivo

TEXTO_OBRIGATORIO = Field(min_length=1, max_length=200)


class DadosAtivo(BaseModel):
    """Campos que o cliente envia para criar ou substituir um ativo."""

    tipo: str = Field(description="Nome do TipoAtivo, ex.: SERVIDOR")
    nome: str = TEXTO_OBRIGATORIO
    responsavel: str = TEXTO_OBRIGATORIO
    setor: str = TEXTO_OBRIGATORIO
    descricao: str = ""
    sistema_operacional: str = Field("", description="Usado só por NOTEBOOK")
    endereco_ip: str = Field("", description="Usado só por SERVIDOR")
    versao_firmware: str = Field("", description="Usado só por ROTEADOR")

    @field_validator("tipo")
    @classmethod
    def tipo_existente(cls, valor: str) -> str:
        """Aceita só nomes de TipoAtivo (maiúsculas ou minúsculas)."""
        nome = valor.upper()
        if nome not in TipoAtivo.__members__:
            raise ValueError(f"tipo deve ser um de {', '.join(TipoAtivo.__members__)}")
        return nome


class NovoAtivo(DadosAtivo):
    """Criação: o cliente escolhe o id, como no menu do terminal."""

    id: PositiveInt


class NovaVulnerabilidade(BaseModel):
    """Campos para registrar uma vulnerabilidade em um ativo."""

    descricao: str = TEXTO_OBRIGATORIO
    categoria: str = TEXTO_OBRIGATORIO
    severidade: Severidade
    status: StatusVulnerabilidade = StatusVulnerabilidade.ABERTA


class NovoStatus(BaseModel):
    """Atualização parcial (PATCH) do status de tratamento."""

    status: StatusVulnerabilidade


class VulnerabilidadeSaida(NovaVulnerabilidade):
    """Vulnerabilidade como devolvida pela API."""

    id: int


class AtivoSaida(BaseModel):
    """Ativo como devolvido pela API; só aparece o campo específico do seu tipo."""

    id: int
    tipo: str
    nome: str
    responsavel: str
    setor: str
    descricao: str
    sistema_operacional: str | None = None
    endereco_ip: str | None = None
    versao_firmware: str | None = None
    vulnerabilidades: list[VulnerabilidadeSaida]
