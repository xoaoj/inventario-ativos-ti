"""Teste de integração ponta a ponta: HTTP -> FastAPI -> domínio -> SQLite -> resposta JSON."""

from fastapi.testclient import TestClient

from api.app import app

ROTEADOR = {
    "id": 10,
    "tipo": "ROTEADOR",
    "nome": "rt-filial",
    "responsavel": "Bruno",
    "setor": "Rede",
    "versao_firmware": "1.0.3",
}


def test_ciclo_de_vida_completo(tmp_path, monkeypatch):
    """Cria ativo e vulnerabilidade, atualiza, lista, exclui e confirma o 404,
    usando o banco SQLite real indicado por INVENTARIO_DB (sem substituir dependências)."""
    monkeypatch.setenv("INVENTARIO_DB", str(tmp_path / "integracao.db"))
    cliente = TestClient(app)

    criado = cliente.post("/ativos", json=ROTEADOR)
    assert criado.status_code == 201
    assert criado.headers["content-type"] == "application/json"

    vuln = cliente.post(
        "/ativos/10/vulnerabilidades",
        json={"descricao": "Senha padrão", "categoria": "senha fraca", "severidade": "alta"},
    )
    assert vuln.status_code == 201
    id_vuln = vuln.json()["id"]

    atualizado = cliente.put("/ativos/10", json={**ROTEADOR, "versao_firmware": "1.1.0"})
    assert atualizado.json()["versao_firmware"] == "1.1.0"
    corrigida = cliente.patch(
        f"/ativos/10/vulnerabilidades/{id_vuln}", json={"status": "corrigida"}
    )
    assert corrigida.json()["status"] == "corrigida"

    listados = cliente.get("/ativos").json()
    assert [(a["nome"], a["vulnerabilidades"][0]["status"]) for a in listados] == [
        ("rt-filial", "corrigida")
    ]

    assert (tmp_path / "integracao.db").exists()  # gravou no arquivo, não só em memória
    assert cliente.delete("/ativos/10").status_code == 204
    assert cliente.get("/ativos/10").status_code == 404
    assert cliente.get("/ativos/10/vulnerabilidades").status_code == 404
