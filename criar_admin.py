
from getpass import getpass
from werkzeug.security import generate_password_hash
from database import conectar


def criar_admin():
    print("=== Cadastro do administrador ===")

    nome = input("Nome do administrador: ").strip()
    email = input("E-mail: ").strip().lower()

    if len(nome) < 2 or len(nome) > 100:
        print("Nome inválido.")
        return

    if "@" not in email or len(email) > 150:
        print("E-mail inválido.")
        return

    senha = getpass("Digite a senha: ")
    confirmar_senha = getpass("Confirme a senha: ")

    if len(senha) < 8:
        print("A senha precisa ter pelo menos 8 caracteres.")
        return

    if senha != confirmar_senha:
        print("As senhas não coincidem.")
        return

    conexao = conectar()

    try:
        existe = conexao.execute(
            "SELECT id FROM usuarios WHERE email = ?",
            (email,)
        ).fetchone()

        if existe:
            print("Já existe um administrador com esse e-mail.")
            return

        senha_hash = generate_password_hash(senha)

        conexao.execute(
            """
            INSERT INTO usuarios (nome, email, senha_hash)
            VALUES (?, ?, ?)
            """,
            (nome, email, senha_hash)
        )

        conexao.commit()

        print("\nAdministrador cadastrado com sucesso!")

    finally:
        conexao.close()


if __name__ == "__main__":
    criar_admin()
