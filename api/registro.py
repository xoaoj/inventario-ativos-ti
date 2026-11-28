"""Logs da API (S4_18): uma linha por requisição, com status e tempo, e o erro completo se falhar.

Os logs vão para a saída padrão; no container, `docker compose logs` os mostra. As chamadas do
healthcheck a /saude, a cada 30 s, ficam registradas: são a evidência do funcionamento contínuo.
"""

import logging
import os
import time

from fastapi import FastAPI, Request

FORMATO = "%(asctime)s %(levelname)s %(name)s: %(message)s"
NIVEL_PADRAO = "INFO"
STATUS_DE_ERRO = 400

log = logging.getLogger("inventario")


def configurar_logs() -> None:
    """Nível vindo de LOG_LEVEL (padrão INFO), com data e hora em cada linha."""
    logging.basicConfig(level=os.environ.get("LOG_LEVEL", NIVEL_PADRAO).upper(), format=FORMATO)


def registrar_requisicoes(app: FastAPI) -> None:
    """Registra método, caminho, status e duração de toda requisição; 4xx e 5xx como WARNING."""

    @app.middleware("http")
    async def registrar(request: Request, call_next):
        inicio = time.perf_counter()
        try:
            resposta = await call_next(request)
        except Exception:
            log.exception("%s %s -> erro não tratado", request.method, request.url.path)
            raise
        duracao_ms = (time.perf_counter() - inicio) * 1000
        nivel = logging.WARNING if resposta.status_code >= STATUS_DE_ERRO else logging.INFO
        log.log(
            nivel,
            "%s %s -> %d (%.1f ms)",
            request.method,
            request.url.path,
            resposta.status_code,
            duracao_ms,
        )
        return resposta
