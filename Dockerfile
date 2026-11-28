# Imagem da API do inventário (requisito 3 do Trabalho 02).
# O menu interativo não fica de pé sozinho num container (termina sem um terminal ligado);
# o processo contínuo é a API, que usa o mesmo domínio e o mesmo JSON do menu.
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# dependências primeiro: a camada fica em cache enquanto requirements.txt não mudar
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# roda sem root; dados/ é o único lugar onde a aplicação escreve
RUN useradd --create-home inventario && mkdir -p dados && chown inventario dados
USER inventario

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/saude')"

# 0.0.0.0: escuta em todas as interfaces do container, senão só o próprio container alcança a API
CMD ["uvicorn", "api.app:app", "--host", "0.0.0.0", "--port", "8000"]
