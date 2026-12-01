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


## Área Administrativa - Matheus

A área administrativa foi desenvolvida para permitir que o proprietário da barbearia gerencie os serviços e acompanhe os agendamentos realizados pelos clientes.

### Funcionalidades implementadas

- Tela de login do administrador.
- Autenticação integrada à API.
- Painel administrativo.
- Consulta de agendamentos por data.
- Visualização dos dados dos clientes.
- Cadastro de serviços e preços.
- Cancelamento de agendamentos.
- Conclusão de agendamentos.
- Encerramento da sessão (logout).

### Arquivos desenvolvidos

- templates/login.html
- templates/admin.html
- static/css/admin.css
- static/js/admin.js

Também foram adicionadas as rotas de acesso às páginas administrativas no arquivo app.py.

### Como acessar a área administrativa

1. Ative o ambiente virtual.
2. Instale as dependências do projeto.
3. Execute o comando `python criar_admin.py` para cadastrar o administrador.
4. Informe nome, e-mail e senha com pelo menos 8 caracteres.
5. Execute o comando `python app.py`.
6. Acesse http://127.0.0.1:5000/login.
7. Informe o e-mail e a senha cadastrados.

### Testes realizados

- [x] Cadastro do administrador.
- [x] Autenticação com sucesso.
- [x] Acesso ao painel administrativo.
- [x] Cadastro de serviços.
- [x] Consulta de agendamentos.
- [x] Conclusão de agendamentos.
- [x] Cancelamento de agendamentos.
- [x] Encerramento da sessão.
- [x] Bloqueio da consulta à agenda sem autenticação.

### Integrantes e responsabilidades

- Vinicius: banco de dados e back-end.
- Gustavo: front-end da página do cliente.
- Matheus: área administrativa, integração com a API e documentação.

### Versionamento

O desenvolvimento da área administrativa foi realizado na branch `admin-matheus`, utilizando Git e GitHub.
