# Sistema de Agendamento - Barbearia

Projeto desenvolvido em grupo para gerenciamento de agendamentos de uma barbearia.

## Tecnologias

- Python
- Flask
- SQLite
- HTML
- CSS
- JavaScript

## Instalação

1. Clone o repositório.
2. Crie um ambiente virtual:

   python -m venv venv

3. Ative o ambiente virtual:

   venv\Scripts\activate

4. Instale as dependências:

   pip install -r requirements.txt

5. Prepare o banco de dados:

   python database.py

6. Crie o usuário administrador:

   python criar_admin.py

7. Inicie o servidor:

   python app.py

O servidor será iniciado em http://127.0.0.1:5000

## Principais rotas da API

| Método | Rota | Descrição |
|---|---|---|
| GET | /api/servicos | Lista serviços |
| POST | /api/servicos | Cadastra serviço |
| POST | /api/login | Login administrativo |
| POST | /api/logout | Logout |
| GET | /api/admin/me | Verifica autenticação |
| GET | /api/horarios | Consulta horários |
| POST | /api/agendamentos | Cria agendamento |
| GET | /api/admin/agendamentos | Consulta agenda |
| PATCH | /api/admin/agendamentos/ID/status | Atualiza status |

## Observações

- As rotas administrativas exigem autenticação.
- O banco de dados utilizado é SQLite.
- O usuário administrador é criado pelo arquivo criar_admin.py.
