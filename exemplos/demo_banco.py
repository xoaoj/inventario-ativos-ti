"""Demonstração do S3_19: cria o banco a partir do inventário de exemplo e executa
banco/consultas_exemplo.sql, mostrando o resultado de cada comando.

Uso (na raiz do projeto): python -m exemplos.demo_banco
"""

import sys
import tempfile
from pathlib import Path

from exemplos.dados_exemplo import inventario_exemplo
from repositorio import RepositorioSqlite

ARQ_CONSULTAS = Path(__file__).parent.parent / "banco" / "consultas_exemplo.sql"


def comandos_sql(texto: str) -> list[str]:
    """Separa o arquivo em comandos (um por ';'), ignorando linhas de comentário."""
    sem_comentarios = "\n".join(
        linha for linha in texto.splitlines() if not linha.lstrip().startswith("--")
    )
    return [comando.strip() for comando in sem_comentarios.split(";") if comando.strip()]


def main() -> None:
    """Executa as consultas de exemplo num banco temporário."""
    with tempfile.TemporaryDirectory() as pasta:
        repositorio = RepositorioSqlite(Path(pasta) / "demo.db")
        repositorio.salvar(inventario_exemplo())
        conexao = repositorio.conectar()
        for comando in comandos_sql(ARQ_CONSULTAS.read_text(encoding="utf-8")):
            print(f"\nsql> {' '.join(comando.split())}")
            cursor = conexao.execute(comando)
            if cursor.description:  # SELECT: mostra as linhas
                print("     " + " | ".join(col[0] for col in cursor.description))
                for linha in cursor.fetchall():
                    print("     " + " | ".join(str(valor) for valor in linha))
            else:
                print(f"     {cursor.rowcount} linha(s) afetada(s)")
        conexao.commit()
        conexao.close()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
