"""Evidência do S3_18: sobe a API de verdade (uvicorn), faz chamadas HTTP reais e mostra
método, URL, status e corpo de cada uma. O banco é temporário e o servidor é encerrado no fim.

Uso (na raiz do projeto): python -m exemplos.demo_api
"""

import json
import os
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import httpx

from exemplos.dados_exemplo import inventario_exemplo
from persistencia import ativo_para_dict

ESPERA_MAXIMA_S = 15


def porta_livre() -> int:
    """Pede ao sistema uma porta TCP livre."""
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def aguardar_servidor(base_url: str) -> None:
    """Espera o uvicorn responder; lança TimeoutError se não subir a tempo."""
    limite = time.monotonic() + ESPERA_MAXIMA_S
    while time.monotonic() < limite:
        try:
            httpx.get(f"{base_url}/ativos", timeout=1)
            return
        except httpx.TransportError:
            time.sleep(0.2)
    raise TimeoutError("a API não respondeu a tempo")


def chamar(cliente: httpx.Client, metodo: str, caminho: str, corpo: dict | None = None) -> None:
    """Executa uma requisição e imprime o par requisição/resposta."""
    resposta = cliente.request(metodo, caminho, json=corpo)
    print(
        f"\n> {metodo} {caminho}"
        + (f"\n  {json.dumps(corpo, ensure_ascii=False)}" if corpo else "")
    )
    print(f"< {resposta.status_code} {resposta.reason_phrase}")
    if resposta.content:
        print("  " + json.dumps(resposta.json(), ensure_ascii=False))


def main() -> None:
    """Roteiro de chamadas cobrindo GET, POST, PUT, PATCH, DELETE e os códigos de erro."""
    porta = porta_livre()
    base_url = f"http://127.0.0.1:{porta}"
    with tempfile.TemporaryDirectory() as pasta:
        ambiente = {**os.environ, "INVENTARIO_DB": str(Path(pasta) / "demo.db")}
        # sem "with": o servidor precisa ficar no ar durante as chamadas; o finally o encerra
        servidor = subprocess.Popen(  # pylint: disable=consider-using-with
            [sys.executable, "-m", "uvicorn", "api.app:app", "--port", str(porta)],
            env=ambiente,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        try:
            aguardar_servidor(base_url)
            print(f"API rodando em {base_url}")
            servidor_web = {
                campo: valor
                for campo, valor in ativo_para_dict(inventario_exemplo().buscar_por_id(1)).items()
                if campo != "vulnerabilidades"
            }
            with httpx.Client(base_url=base_url, timeout=5) as cliente:
                chamar(cliente, "POST", "/ativos", servidor_web)
                chamar(cliente, "POST", "/ativos", servidor_web)  # 409
                chamar(cliente, "POST", "/ativos", {**servidor_web, "id": 2, "tipo": "IMPRESSORA"})
                vuln = {
                    "descricao": "OpenSSL desatualizado",
                    "categoria": "software",
                    "severidade": "critica",
                }
                chamar(cliente, "POST", "/ativos/1/vulnerabilidades", vuln)
                chamar(cliente, "GET", "/ativos")
                chamar(
                    cliente,
                    "PUT",
                    "/ativos/1",
                    {
                        **{k: v for k, v in servidor_web.items() if k != "id"},
                        "responsavel": "Beatriz",
                    },
                )
                chamar(cliente, "PATCH", "/ativos/1/vulnerabilidades/1", {"status": "corrigida"})
                chamar(cliente, "GET", "/ativos/1/vulnerabilidades")
                chamar(cliente, "DELETE", "/ativos/1")
                chamar(cliente, "GET", "/ativos/1")  # 404
        finally:
            servidor.terminate()
            servidor.wait(timeout=10)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
