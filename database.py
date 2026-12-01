
import sqlite3
from pathlib import Path

# Caminho do banco de dados
BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "barbearia.db"


def conectar():
    conexao = sqlite3.connect(DATABASE)
    conexao.row_factory = sqlite3.Row
    conexao.execute("PRAGMA foreign_keys = ON")
    return conexao


def inicializar_banco():
    conexao = conectar()

    caminho_schema = BASE_DIR / "schema.sql"

    with open(caminho_schema, "r", encoding="utf-8") as arquivo:
        script = arquivo.read()

    conexao.executescript(script)
    conexao.commit()
    conexao.close()


def cadastrar_servicos_teste():
    conexao = conectar()

    servicos = [
        ("Corte masculino", "Corte tradicional", 30.00, 30),
        ("Barba", "Aparar e modelar a barba", 20.00, 20),
        ("Corte + barba", "Corte e barba completos", 45.00, 50)
    ]

    for nome, descricao, preco, duracao in servicos:
        existe = conexao.execute(
            "SELECT id FROM servicos WHERE nome = ?",
            (nome,)
        ).fetchone()

        if existe is None:
            conexao.execute(
                """
                INSERT INTO servicos
                (nome, descricao, preco, duracao_minutos)
                VALUES (?, ?, ?, ?)
                """,
                (nome, descricao, preco, duracao)
            )

    conexao.execute(
        "UPDATE servicos SET ativo = 0 WHERE nome = ?",
        ("Serviço de teste",)
    )

    conexao.commit()
    conexao.close()

    print("Serviços cadastrados e serviço de teste desativado!")


if __name__ == "__main__":
    inicializar_banco()
    cadastrar_servicos_teste()
    print("Banco de dados preparado com sucesso!")
