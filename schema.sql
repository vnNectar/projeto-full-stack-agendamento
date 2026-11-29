-- Tabela de serviços oferecidos pela barbearia
CREATE TABLE IF NOT EXISTS servicos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    descricao TEXT,
    preco REAL NOT NULL CHECK (preco >= 0),
    duracao_minutos INTEGER NOT NULL DEFAULT 30,
    ativo INTEGER NOT NULL DEFAULT 1
);

-- Tabela de usuários administrativos
CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    senha_hash TEXT NOT NULL
);

-- Tabela de agendamentos dos clientes
CREATE TABLE IF NOT EXISTS agendamentos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cliente_nome TEXT NOT NULL,
    telefone TEXT NOT NULL,
    servico_id INTEGER NOT NULL,
    data TEXT NOT NULL,
    hora TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'agendado'
        CHECK (status IN ('agendado', 'cancelado', 'concluido')),
    criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (servico_id) REFERENCES servicos(id)
);

-- Impede dois agendamentos ativos no mesmo horário
CREATE UNIQUE INDEX IF NOT EXISTS idx_agendamentos_horario
ON agendamentos(data, hora)
WHERE status != 'cancelado';