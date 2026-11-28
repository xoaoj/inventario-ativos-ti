"""Rotas REST do inventário. Regras de negócio ficam em modelos.py; aqui só HTTP e persistência.

Rodar: uvicorn api.app:app --reload   (documentação interativa em /docs)

shortcut: cada requisição carrega e regrava o inventário inteiro (reaproveita as regras do
Inventario); serve para um usuário e centenas de ativos. Se a base crescer ou houver acesso
concorrente, trocar por consultas e atualizações por id no RepositorioSqlite.
"""

import os
from dataclasses import asdict
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Response, status
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from api.esquemas import AtivoSaida, NovaVulnerabilidade, NovoAtivo, NovoStatus, DadosAtivo
from api.esquemas import AfetadosSaida, AnaliseRiscoSaida, NovaDependencia, VulnerabilidadeSaida
from api.registro import configurar_logs, log, registrar_requisicoes
from modelos import Ativo, Inventario, TipoAtivo, Vulnerabilidade, classe_do_tipo, criar_ativo
from persistencia import ARQ_JSON, ativo_para_dict, vulnerabilidade_para_dict
from repositorio import RepositorioInventario, RepositorioJson, RepositorioSqlite
from risco.analise import analisar
from risco.grafo import afetados_por

PASTA_WEB = Path(__file__).parent.parent / "web"

configurar_logs()
app = FastAPI(title="Inventário de Ativos de TI", version="3.0")
registrar_requisicoes(app)
# a interface web é servida pela mesma origem da API, então o navegador não precisa de CORS
app.mount("/app", StaticFiles(directory=PASTA_WEB, html=True), name="web")


@app.get("/", include_in_schema=False)
def pagina_inicial() -> RedirectResponse:
    """A raiz leva para a interface web."""
    return RedirectResponse("/app/")


def obter_repositorio() -> RepositorioInventario:
    """JSON (requisito 2 do Trabalho 02), o mesmo arquivo do terminal; caminho em INVENTARIO_JSON.

    shortcut: com INVENTARIO_DB definido a API usa o SQLite da S3_19, que não guarda as
    dependências entre equipamentos; para o risco efetivo, use o JSON.
    """
    if "INVENTARIO_DB" in os.environ:
        return RepositorioSqlite(Path(os.environ["INVENTARIO_DB"]))
    return RepositorioJson(Path(os.environ.get("INVENTARIO_JSON", ARQ_JSON)))


Repositorio = Annotated[RepositorioInventario, Depends(obter_repositorio)]


@app.get("/saude")
def saude() -> dict:
    """Verificação de funcionamento usada pelo healthcheck do container."""
    return {"status": "ok"}


@app.get("/riscos", response_model=AnaliseRiscoSaida)
def consultar_riscos(repositorio: Repositorio) -> dict:
    """Risco próprio e efetivo de cada equipamento; avisa quando I − A não é invertível."""
    analise = analisar(repositorio.carregar())
    if analise.aviso:
        log.warning("Análise de risco: %s", analise.aviso)
    return asdict(analise)


@app.put("/ativos/{id_ativo}/dependencias/{id_origem}", response_model=AtivoSaida)
def definir_dependencia(
    id_ativo: int, id_origem: int, dados: NovaDependencia, repositorio: Repositorio
) -> dict:
    """Define a fração do risco de id_origem transmitida a id_ativo (0 remove)."""
    inventario = repositorio.carregar()
    _ativo_ou_404(inventario, id_ativo)
    _ativo_ou_404(inventario, id_origem)
    try:
        inventario.definir_dependencia(id_ativo, id_origem, dados.fracao)
    except ValueError as erro:  # depender de si mesmo ou soma da linha >= 1
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(erro)) from erro
    repositorio.salvar(inventario)
    log.info(
        "Dependência definida: %d recebe %.2f do risco de %d", id_ativo, dados.fracao, id_origem
    )
    return ativo_para_dict(inventario.buscar_por_id(id_ativo))


@app.get("/ativos/{id_ativo}/afetados", response_model=AfetadosSaida)
def listar_afetados(id_ativo: int, repositorio: Repositorio) -> dict:
    """Quem herda, direta ou indiretamente, o risco deste equipamento (BFS)."""
    inventario = repositorio.carregar()
    _ativo_ou_404(inventario, id_ativo)
    return {"origem": id_ativo, "afetados": afetados_por(inventario, id_ativo)}


def _ativo_ou_404(inventario: Inventario, id_ativo: int) -> Ativo:
    ativo = inventario.buscar_por_id(id_ativo)
    if ativo is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"Ativo {id_ativo} não encontrado.")
    return ativo


def _vulnerabilidade_ou_404(ativo: Ativo, id_vuln: int) -> Vulnerabilidade:
    for vuln in ativo.vulnerabilidades:
        if vuln.id == id_vuln:
            return vuln
    raise HTTPException(
        status.HTTP_404_NOT_FOUND, f"Vulnerabilidade {id_vuln} não encontrada no ativo {ativo.id}."
    )


def _montar_ativo(id_ativo: int, dados: DadosAtivo, vulnerabilidades=None) -> Ativo:
    tipo = TipoAtivo[dados.tipo]
    extras = {campo: getattr(dados, campo) for campo in classe_do_tipo(tipo).CAMPOS_EXTRAS}
    return criar_ativo(
        tipo,
        id=id_ativo,
        nome=dados.nome,
        responsavel=dados.responsavel,
        setor=dados.setor,
        descricao=dados.descricao,
        vulnerabilidades=vulnerabilidades or [],
        **extras,
    )


def _incluir_ou_409(inventario: Inventario, ativo: Ativo) -> None:
    try:
        inventario.adicionar(ativo)
    except ValueError as erro:  # id ou nome repetido
        raise HTTPException(status.HTTP_409_CONFLICT, str(erro)) from erro


# ---------------------------------------------------------------- ativos


@app.get("/ativos", response_model=list[AtivoSaida], response_model_exclude_none=True)
def listar_ativos(repositorio: Repositorio, tipo: str | None = None) -> list[dict]:
    """Lista os ativos; ?tipo=SERVIDOR filtra por tipo."""
    ativos = repositorio.carregar().ativos.values()
    if tipo:
        ativos = [a for a in ativos if a.tipo.name == tipo.upper()]
    return [ativo_para_dict(a) for a in ativos]


@app.get("/ativos/{id_ativo}", response_model=AtivoSaida, response_model_exclude_none=True)
def obter_ativo(id_ativo: int, repositorio: Repositorio) -> dict:
    """Um ativo com suas vulnerabilidades."""
    return ativo_para_dict(_ativo_ou_404(repositorio.carregar(), id_ativo))


@app.post(
    "/ativos",
    status_code=status.HTTP_201_CREATED,
    response_model=AtivoSaida,
    response_model_exclude_none=True,
)
def criar(dados: NovoAtivo, repositorio: Repositorio) -> dict:
    """Cadastra um ativo; 409 se o id ou o nome já existirem."""
    inventario = repositorio.carregar()
    ativo = _montar_ativo(dados.id, dados)
    _incluir_ou_409(inventario, ativo)
    repositorio.salvar(inventario)
    return ativo_para_dict(ativo)


@app.put("/ativos/{id_ativo}", response_model=AtivoSaida, response_model_exclude_none=True)
def substituir(id_ativo: int, dados: DadosAtivo, repositorio: Repositorio) -> dict:
    """Substitui os dados do ativo (pode mudar o tipo); as vulnerabilidades são mantidas."""
    inventario = repositorio.carregar()
    atual = _ativo_ou_404(inventario, id_ativo)
    novo = _montar_ativo(id_ativo, dados, atual.vulnerabilidades)
    inventario.remover(id_ativo)  # remover + adicionar atualiza os índices e revalida o nome
    _incluir_ou_409(inventario, novo)
    repositorio.salvar(inventario)
    return ativo_para_dict(novo)


@app.delete("/ativos/{id_ativo}", status_code=status.HTTP_204_NO_CONTENT)
def excluir(id_ativo: int, repositorio: Repositorio) -> Response:
    """Exclui o ativo e, junto, suas vulnerabilidades."""
    inventario = repositorio.carregar()
    _ativo_ou_404(inventario, id_ativo)
    inventario.remover(id_ativo)
    repositorio.salvar(inventario)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ---------------------------------------------------------------- vulnerabilidades


@app.get("/ativos/{id_ativo}/vulnerabilidades", response_model=list[VulnerabilidadeSaida])
def listar_vulnerabilidades(id_ativo: int, repositorio: Repositorio) -> list[dict]:
    """Vulnerabilidades de um ativo."""
    ativo = _ativo_ou_404(repositorio.carregar(), id_ativo)
    return [vulnerabilidade_para_dict(v) for v in ativo.vulnerabilidades]


@app.post(
    "/ativos/{id_ativo}/vulnerabilidades",
    status_code=status.HTTP_201_CREATED,
    response_model=VulnerabilidadeSaida,
)
def registrar_vulnerabilidade(
    id_ativo: int, dados: NovaVulnerabilidade, repositorio: Repositorio
) -> dict:
    """Registra uma vulnerabilidade; o id é numerado pelo inventário."""
    inventario = repositorio.carregar()
    ativo = _ativo_ou_404(inventario, id_ativo)
    vuln = Vulnerabilidade(dados.descricao, dados.categoria, dados.severidade, dados.status)
    inventario.registrar_vulnerabilidade(ativo, vuln)
    repositorio.salvar(inventario)
    return vulnerabilidade_para_dict(vuln)


@app.patch("/ativos/{id_ativo}/vulnerabilidades/{id_vuln}", response_model=VulnerabilidadeSaida)
def atualizar_status(
    id_ativo: int, id_vuln: int, dados: NovoStatus, repositorio: Repositorio
) -> dict:
    """Muda só o status de tratamento da vulnerabilidade."""
    inventario = repositorio.carregar()
    vuln = _vulnerabilidade_ou_404(_ativo_ou_404(inventario, id_ativo), id_vuln)
    vuln.status = dados.status
    repositorio.salvar(inventario)
    return vulnerabilidade_para_dict(vuln)


@app.delete("/ativos/{id_ativo}/vulnerabilidades/{id_vuln}", status_code=status.HTTP_204_NO_CONTENT)
def excluir_vulnerabilidade(id_ativo: int, id_vuln: int, repositorio: Repositorio) -> Response:
    """Remove a vulnerabilidade do ativo."""
    inventario = repositorio.carregar()
    ativo = _ativo_ou_404(inventario, id_ativo)
    ativo.vulnerabilidades.remove(_vulnerabilidade_ou_404(ativo, id_vuln))
    repositorio.salvar(inventario)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
