"""A interface web é servida pela API (mesma origem, sem CORS)."""

# os nomes dos testes descrevem cada caso; docstring repetiria o nome
# pylint: disable=missing-function-docstring

import pytest
from fastapi.testclient import TestClient

from api.app import app


@pytest.fixture(name="cliente")
def fixture_cliente():
    return TestClient(app)


def test_raiz_redireciona_para_a_interface(cliente):
    resposta = cliente.get("/", follow_redirects=False)
    assert resposta.status_code == 307
    assert resposta.headers["location"] == "/app/"


@pytest.mark.parametrize(
    "caminho, tipo, trecho",
    [
        ("/app/", "text/html", 'id="grade-ativos"'),
        ("/app/estilos.css", "text/css", "grid-template-areas"),
        ("/app/app.js", "javascript", "async function requisitar"),
    ],
)
def test_arquivos_estaticos_sao_servidos(cliente, caminho, tipo, trecho):
    resposta = cliente.get(caminho)
    assert resposta.status_code == 200
    assert tipo in resposta.headers["content-type"]
    assert trecho in resposta.text
