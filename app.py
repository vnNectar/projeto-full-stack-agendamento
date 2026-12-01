
import secrets
import sqlite3
from pathlib import Path
from datetime import datetime, timedelta
from functools import wraps

from flask import Flask, jsonify, request, session, render_template
from flask_session import Session
from werkzeug.security import check_password_hash

from database import inicializar_banco, conectar


DATA_MAXIMA_AGENDAMENTO = datetime(2027, 12, 31).date()


# Caminho principal do projeto
BASE_DIR = Path(__file__).resolve().parent

# Cria uma chave secreta local caso ainda não exista
ARQUIVO_CHAVE = BASE_DIR / "secret.key"

if not ARQUIVO_CHAVE.exists():
    ARQUIVO_CHAVE.write_text(
        secrets.token_hex(32),
        encoding="utf-8"
    )


# Configuração do Flask
app = Flask(__name__)

app.config.update(
    SECRET_KEY=ARQUIVO_CHAVE.read_text(encoding="utf-8").strip(),
    SESSION_TYPE="filesystem",
    SESSION_FILE_DIR=str(BASE_DIR / "flask_session"),
    SESSION_PERMANENT=False,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=False
)

Session(app)

# Inicializa o banco de dados
inicializar_banco()


# Proteção para rotas administrativas
def login_obrigatorio(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if "usuario_id" not in session:
            return jsonify({
                "erro": "Autenticação necessária."
            }), 401

        return func(*args, **kwargs)

    return wrapper


# Página inicial
@app.route("/")
def inicio():
    return render_template("index.html")


# Listar serviços disponíveis
@app.route("/api/servicos", methods=["GET"])
def listar_servicos():
    conexao = conectar()

    try:
        servicos = conexao.execute(
            "SELECT * FROM servicos WHERE ativo = 1"
        ).fetchall()

        resultado = [dict(servico) for servico in servicos]

        return jsonify(resultado)

    finally:
        conexao.close()


# Cadastrar um novo serviço
@app.route("/api/servicos", methods=["POST"])
@login_obrigatorio
def cadastrar_servico():
    dados = request.get_json(silent=True)

    if not isinstance(dados, dict):
        return jsonify({
            "erro": "Envie os dados em formato JSON."
        }), 400

    nome = dados.get("nome")
    descricao = dados.get("descricao", "")
    preco = dados.get("preco")
    duracao = dados.get("duracao_minutos", 30)

    if not isinstance(nome, str):
        return jsonify({
            "erro": "Informe um nome válido."
        }), 400

    nome = nome.strip()

    if len(nome) < 2 or len(nome) > 100:
        return jsonify({
            "erro": "O nome deve ter entre 2 e 100 caracteres."
        }), 400

    if descricao is None:
        descricao = ""

    if not isinstance(descricao, str) or len(descricao) > 500:
        return jsonify({
            "erro": "Descrição inválida."
        }), 400

    if isinstance(preco, bool) or not isinstance(preco, (int, float)):
        return jsonify({
            "erro": "Informe um preço válido."
        }), 400

    if preco < 0 or preco > 100000:
        return jsonify({
            "erro": "O preço informado é inválido."
        }), 400

    if isinstance(duracao, bool) or not isinstance(duracao, int):
        return jsonify({
            "erro": "Informe uma duração válida em minutos."
        }), 400

    if duracao < 5 or duracao > 480:
        return jsonify({
            "erro": "A duração deve estar entre 5 e 480 minutos."
        }), 400

    conexao = conectar()

    try:
        cursor = conexao.execute(
            """
            INSERT INTO servicos
            (nome, descricao, preco, duracao_minutos)
            VALUES (?, ?, ?, ?)
            """,
            (nome, descricao, preco, duracao)
        )

        conexao.commit()

        return jsonify({
            "mensagem": "Serviço cadastrado com sucesso!",
            "servico": {
                "id": cursor.lastrowid,
                "nome": nome,
                "descricao": descricao,
                "preco": preco,
                "duracao_minutos": duracao,
                "ativo": 1
            }
        }), 201

    finally:
        conexao.close()


# Realizar login do administrador
@app.route("/api/login", methods=["POST"])
def login():
    dados = request.get_json(silent=True)

    if not isinstance(dados, dict):
        return jsonify({
            "erro": "Envie os dados em formato JSON."
        }), 400

    email = dados.get("email")
    senha = dados.get("senha")

    if not isinstance(email, str) or not isinstance(senha, str):
        return jsonify({
            "erro": "Informe um e-mail e uma senha válidos."
        }), 400

    email = email.strip().lower()

    if not email or not senha:
        return jsonify({
            "erro": "E-mail e senha são obrigatórios."
        }), 400

    conexao = conectar()

    try:
        usuario = conexao.execute(
            """
            SELECT id, nome, email, senha_hash
            FROM usuarios
            WHERE email = ?
            """,
            (email,)
        ).fetchone()

        if usuario is None or not check_password_hash(
            usuario["senha_hash"], senha
        ):
            return jsonify({
                "erro": "E-mail ou senha incorretos."
            }), 401

        session.clear()
        session["usuario_id"] = usuario["id"]
        session["usuario_nome"] = usuario["nome"]

        return jsonify({
            "mensagem": "Login realizado com sucesso!",
            "usuario": {
                "id": usuario["id"],
                "nome": usuario["nome"],
                "email": usuario["email"]
            }
        })

    finally:
        conexao.close()


# Encerrar sessão do administrador
@app.route("/api/logout", methods=["POST"])
def logout():
    session.clear()

    return jsonify({
        "mensagem": "Logout realizado com sucesso!"
    })


# Verificar administrador conectado
@app.route("/api/admin/me", methods=["GET"])
@login_obrigatorio
def verificar_login():
    return jsonify({
        "autenticado": True,
        "usuario": {
            "id": session["usuario_id"],
            "nome": session["usuario_nome"]
        }
    })


# Listar agendamentos de uma data
@app.route("/api/admin/agendamentos", methods=["GET"])
@login_obrigatorio
def listar_agendamentos_admin():
    data = request.args.get("data")

    if not data:
        return jsonify({
            "erro": "Informe a data para consultar os agendamentos."
        }), 400

    try:
        datetime.strptime(data, "%Y-%m-%d")
    except ValueError:
        return jsonify({
            "erro": "Data inválida. Use o formato AAAA-MM-DD."
        }), 400

    conexao = conectar()

    try:
        agendamentos = conexao.execute(
            """
            SELECT
                a.id,
                a.cliente_nome,
                a.telefone,
                a.data,
                a.hora,
                a.status,
                s.nome AS servico,
                s.preco,
                s.duracao_minutos
            FROM agendamentos a
            JOIN servicos s ON a.servico_id = s.id
            WHERE a.data = ?
            ORDER BY a.hora
            """,
            (data,)
        ).fetchall()

        resultado = [
            dict(agendamento)
            for agendamento in agendamentos
        ]

        return jsonify({
            "data": data,
            "total": len(resultado),
            "agendamentos": resultado
        })

    finally:
        conexao.close()


# Alterar status de um agendamento
@app.route(
    "/api/admin/agendamentos/<int:agendamento_id>/status",
    methods=["PATCH"]
)
@login_obrigatorio
def alterar_status_agendamento(agendamento_id):
    dados = request.get_json(silent=True)

    if not isinstance(dados, dict):
        return jsonify({
            "erro": "Envie os dados em formato JSON."
        }), 400

    novo_status = dados.get("status")

    if novo_status not in ["cancelado", "concluido"]:
        return jsonify({
            "erro": "Status inválido. Use cancelado ou concluido."
        }), 400

    conexao = conectar()

    try:
        agendamento = conexao.execute(
            """
            SELECT id, status
            FROM agendamentos
            WHERE id = ?
            """,
            (agendamento_id,)
        ).fetchone()

        if agendamento is None:
            return jsonify({
                "erro": "Agendamento não encontrado."
            }), 404

        if agendamento["status"] == "cancelado":
            return jsonify({
                "erro": "Não é possível alterar um agendamento cancelado."
            }), 409

        if agendamento["status"] == "concluido":
            return jsonify({
                "erro": "Esse agendamento já foi concluído."
            }), 409

        conexao.execute(
            """
            UPDATE agendamentos
            SET status = ?
            WHERE id = ?
            """,
            (novo_status, agendamento_id)
        )

        conexao.commit()

        return jsonify({
            "mensagem": "Status do agendamento atualizado!",
            "agendamento": {
                "id": agendamento_id,
                "status": novo_status
            }
        })

    finally:
        conexao.close()


# Verificar disponibilidade de um horário
def horario_disponivel(conexao, data, hora, duracao):
    inicio = datetime.strptime(
        f"{data} {hora}", "%Y-%m-%d %H:%M"
    )

    fim = inicio + timedelta(minutes=duracao)

    agendamentos = conexao.execute(
        """
        SELECT a.hora, s.duracao_minutos
        FROM agendamentos a
        JOIN servicos s ON a.servico_id = s.id
        WHERE a.data = ?
        AND a.status != 'cancelado'
        """,
        (data,)
    ).fetchall()

    for agendamento in agendamentos:
        inicio_existente = datetime.strptime(
            f"{data} {agendamento['hora']}", "%Y-%m-%d %H:%M"
        )

        fim_existente = inicio_existente + timedelta(
            minutes=agendamento["duracao_minutos"]
        )

        if inicio < fim_existente and fim > inicio_existente:
            return False

    return True


# Consultar horários disponíveis
@app.route("/api/horarios", methods=["GET"])
def consultar_horarios():
    data = request.args.get("data")
    servico_id = request.args.get("servico_id")

    if not data or not servico_id:
        return jsonify({
            "erro": "Informe a data e o serviço."
        }), 400

    try:
        data_obj = datetime.strptime(data, "%Y-%m-%d")
        servico_id = int(servico_id)

        if servico_id <= 0:
            raise ValueError

    except ValueError:
        return jsonify({
            "erro": "Data ou serviço inválido."
        }), 400

    if data_obj.date() < datetime.now().date():
        return jsonify({
            "erro": "Não é possível consultar datas passadas."
        }), 400

    if data_obj.date() > DATA_MAXIMA_AGENDAMENTO:
        return jsonify({
            "erro": "Não é possível consultar datas posteriores a 31/12/2027."
        }), 400

    conexao = conectar()

    try:
        servico = conexao.execute(
            """
            SELECT duracao_minutos
            FROM servicos
            WHERE id = ? AND ativo = 1
            """,
            (servico_id,)
        ).fetchone()

        if servico is None:
            return jsonify({
                "erro": "Serviço não encontrado."
            }), 404

        duracao = servico["duracao_minutos"]
        horarios = []

        inicio_expediente = datetime.strptime(
            f"{data} 09:00", "%Y-%m-%d %H:%M"
        )

        fim_expediente = datetime.strptime(
            f"{data} 18:00", "%Y-%m-%d %H:%M"
        )

        horario_atual = inicio_expediente

        while horario_atual + timedelta(minutes=duracao) <= fim_expediente:
            if horario_atual > datetime.now():
                hora = horario_atual.strftime("%H:%M")

                if horario_disponivel(conexao, data, hora, duracao):
                    horarios.append(hora)

            horario_atual += timedelta(minutes=30)

        return jsonify({
            "horarios_disponiveis": horarios
        })

    finally:
        conexao.close()


# Cadastrar agendamento
@app.route("/api/agendamentos", methods=["POST"])
def cadastrar_agendamento():
    dados = request.get_json(silent=True)

    if not isinstance(dados, dict):
        return jsonify({
            "erro": "Envie os dados em formato JSON."
        }), 400

    nome = dados.get("nome")
    telefone = dados.get("telefone")
    servico_id = dados.get("servico_id")
    data = dados.get("data")
    hora = dados.get("hora")

    if not all([nome, telefone, servico_id, data, hora]):
        return jsonify({
            "erro": "Todos os campos são obrigatórios."
        }), 400

    if not isinstance(nome, str) or not isinstance(telefone, str):
        return jsonify({
            "erro": "Nome ou telefone inválido."
        }), 400

    if not isinstance(data, str) or not isinstance(hora, str):
        return jsonify({
            "erro": "Data ou horário inválido."
        }), 400

    nome = nome.strip()
    telefone = telefone.strip()

    if len(nome) < 2 or len(nome) > 100:
        return jsonify({
            "erro": "Informe um nome válido."
        }), 400

    telefone_numeros = "".join(
        caractere for caractere in telefone
        if caractere.isdigit()
    )

    if len(telefone_numeros) < 10 or len(telefone_numeros) > 13:
        return jsonify({
            "erro": "Informe um telefone válido."
        }), 400

    try:
        servico_id = int(servico_id)

        if servico_id <= 0:
            raise ValueError

        data_hora = datetime.strptime(
            f"{data} {hora}", "%Y-%m-%d %H:%M"
        )

    except (ValueError, TypeError):
        return jsonify({
            "erro": "Serviço, data ou horário inválido."
        }), 400

    if data_hora.date() > DATA_MAXIMA_AGENDAMENTO:
        return jsonify({
            "erro": "Não é possível agendar após 31/12/2027."
        }), 400

    if data_hora <= datetime.now():
        return jsonify({
            "erro": "Não é possível agendar em uma data ou horário passado."
        }), 400

    conexao = conectar()

    try:
        conexao.execute("BEGIN IMMEDIATE")

        servico = conexao.execute(
            """
            SELECT id, nome, preco, duracao_minutos
            FROM servicos
            WHERE id = ? AND ativo = 1
            """,
            (servico_id,)
        ).fetchone()

        if servico is None:
            conexao.rollback()

            return jsonify({
                "erro": "Serviço não encontrado."
            }), 404

        duracao = servico["duracao_minutos"]

        inicio_expediente = datetime.strptime(
            f"{data} 09:00", "%Y-%m-%d %H:%M"
        )

        fim_expediente = datetime.strptime(
            f"{data} 18:00", "%Y-%m-%d %H:%M"
        )

        fim_agendamento = data_hora + timedelta(minutes=duracao)

        if (
            data_hora < inicio_expediente
            or fim_agendamento > fim_expediente
            or data_hora.minute % 30 != 0
            or data_hora.second != 0
        ):
            conexao.rollback()

            return jsonify({
                "erro": "Horário fora do expediente ou inválido."
            }), 400

        if not horario_disponivel(conexao, data, hora, duracao):
            conexao.rollback()

            return jsonify({
                "erro": "Esse horário não está disponível."
            }), 409

        cursor = conexao.execute(
            """
            INSERT INTO agendamentos
            (cliente_nome, telefone, servico_id, data, hora)
            VALUES (?, ?, ?, ?, ?)
            """,
            (nome, telefone, servico_id, data, hora)
        )

        conexao.commit()

        return jsonify({
            "mensagem": "Agendamento realizado com sucesso!",
            "agendamento": {
                "id": cursor.lastrowid,
                "nome": nome,
                "telefone": telefone,
                "servico": servico["nome"],
                "data": data,
                "hora": hora,
                "preco": servico["preco"]
            }
        }), 201

    except sqlite3.IntegrityError:
        conexao.rollback()

        return jsonify({
            "erro": "Esse horário não está disponível."
        }), 409

    except Exception:
        conexao.rollback()
        app.logger.exception("Erro ao cadastrar agendamento")

        return jsonify({
            "erro": "Ocorreu um erro ao realizar o agendamento."
        }), 500

    finally:
        conexao.close()

# Páginas administrativas - Matheus

@app.route("/login")
def pagina_login():
    return render_template("login.html")


@app.route("/admin")
def pagina_admin():
    return render_template("admin.html")
if __name__ == "__main__":
    app.run(debug=True)
