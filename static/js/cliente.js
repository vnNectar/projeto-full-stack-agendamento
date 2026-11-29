// ==========================================
// ELEMENTOS DA PÁGINA
// ==========================================

const listaServicos = document.getElementById('lista-servicos');
const selectServico = document.getElementById('servico');
const campoData = document.getElementById('data');
const listaHorarios = document.getElementById('lista-horarios');
const campoHora = document.getElementById('hora');
const formulario = document.getElementById('form-agendamento');
const mensagem = document.getElementById('mensagem');
const campoNome = document.getElementById('nome');
const campoTelefone = document.getElementById('telefone');
// Controlar consultas de horários
let identificadorConsultaHorarios = 0;

// Impedir seleção de datas anteriores ao dia atual
function obterDataAtual() {
    const hoje = new Date();
    const ano = hoje.getFullYear();
    const mes = String(hoje.getMonth() + 1).padStart(2, '0');
    const dia = String(hoje.getDate()).padStart(2, '0');

    return `${ano}-${mes}-${dia}`;
}

campoData.min = obterDataAtual();

// ==========================================
// BUSCAR SERVIÇOS NA API
// ==========================================

async function carregarServicos() {
    try {
        const resposta = await fetch('/api/servicos');

        if (!resposta.ok) {
            throw new Error('Erro ao buscar serviços.');
        }

        const dados = await resposta.json();

        const servicos = Array.isArray(dados)
            ? dados
            : dados.servicos;

        listaServicos.innerHTML = '';
        selectServico.innerHTML = '<option value="">Selecione um serviço</option>';

        servicos.forEach(servico => {
            // Mostrar serviço na seção de serviços
            const card = document.createElement('div');
            card.classList.add('card-servico');

            card.innerHTML = `
                <h3>${servico.nome}</h3>
                <p>R$ ${Number(servico.preco).toFixed(2).replace('.', ',')}</p>
            `;

            listaServicos.appendChild(card);

            // Adicionar serviço ao campo de seleção
            const option = document.createElement('option');
            option.value = servico.id;
            option.textContent = `${servico.nome} - R$ ${Number(servico.preco).toFixed(2).replace('.', ',')}`;

            selectServico.appendChild(option);
        });

    } catch (erro) {
        console.error(erro);

        listaServicos.innerHTML = '<p>Não foi possível carregar os serviços.</p>';
        selectServico.innerHTML = '<option value="">Erro ao carregar serviços</option>';
    }
}

// Carregar serviços assim que a página abrir
carregarServicos();
// ==========================================
// BUSCAR HORÁRIOS DISPONÍVEIS
// ==========================================

async function carregarHorarios() {
    const identificadorAtual = ++identificadorConsultaHorarios;

    const servicoId = selectServico.value;
    const dataSelecionada = campoData.value;

    // Limpar horário selecionado anteriormente
    campoHora.value = '';

    // Verificar se serviço e data foram selecionados
    if (!servicoId || !dataSelecionada) {
        listaHorarios.innerHTML = '<p>Selecione o serviço e a data.</p>';
        return;
    }

    listaHorarios.innerHTML = '<p>Carregando horários...</p>';

    try {
        const resposta = await fetch(
            `/api/horarios?data=${dataSelecionada}&servico_id=${servicoId}`
        );

        if (!resposta.ok) {
            throw new Error('Erro ao buscar horários.');
        }

    const dados = await resposta.json();

// Ignorar resposta de uma consulta antiga
if (identificadorAtual !== identificadorConsultaHorarios) {
    return;
}

const horarios = Array.isArray(dados)
    ? dados
    : dados.horarios_disponiveis || dados.horarios;

        listaHorarios.innerHTML = '';

        if (!horarios || horarios.length === 0) {
            listaHorarios.innerHTML = '<p>Não há horários disponíveis para esta data.</p>';
            return;
        }

        horarios.forEach(horario => {
            const botao = document.createElement('button');

            botao.type = 'button';
            botao.classList.add('botao-horario');
            botao.textContent = typeof horario === 'string'
                ? horario
                : horario.hora;

            botao.addEventListener('click', () => {
                // Remover seleção dos outros horários
                document.querySelectorAll('.botao-horario')
                    .forEach(botao => botao.classList.remove('selecionado'));

                // Selecionar horário clicado
                botao.classList.add('selecionado');
                campoHora.value = botao.textContent;

                mensagem.textContent = '';
            });

            listaHorarios.appendChild(botao);
        });

} catch (erro) {
    // Ignorar erros de consultas que já foram substituídas
    if (identificadorAtual !== identificadorConsultaHorarios) {
        return;
    }

    console.error(erro);
    listaHorarios.innerHTML = '<p>Erro ao carregar horários.</p>';
}
}

// Recarregar horários quando serviço ou data mudar
selectServico.addEventListener('change', carregarHorarios);
campoData.addEventListener('change', carregarHorarios);

// ==========================================
// ENVIAR AGENDAMENTO PARA A API
// ==========================================

formulario.addEventListener('submit', async (evento) => {
    evento.preventDefault();

    const nome = campoNome.value.trim();
    const telefone = campoTelefone.value.trim();
    const servicoId = selectServico.value;
    const dataSelecionada = campoData.value;
    const horaSelecionada = campoHora.value;

    // Verificar se todos os campos foram preenchidos
    if (!nome || !telefone || !servicoId || !dataSelecionada || !horaSelecionada) {
        mensagem.textContent = 'Preencha todos os campos e selecione um horário.';
        return;
    }

// Verificar se a data não está no passado
if (dataSelecionada < obterDataAtual()) {
    mensagem.textContent = 'Escolha uma data válida, a partir de hoje.';
    return;
}


    mensagem.textContent = 'Enviando agendamento...';

    try {
        const resposta = await fetch('/api/agendamentos', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                nome: nome,
                telefone: telefone,
                servico_id: Number(servicoId),
                data: dataSelecionada,
                hora: horaSelecionada
            })
        });

        const dados = await resposta.json();

        if (!resposta.ok) {
            throw new Error(dados.erro || dados.mensagem || 'Não foi possível realizar o agendamento.');
        }

        mensagem.textContent = dados.mensagem || 'Agendamento realizado com sucesso!';

        // Limpar formulário após o agendamento
        formulario.reset();
        campoHora.value = '';

        // Atualizar horários disponíveis
        listaHorarios.innerHTML = '<p>Selecione o serviço e a data.</p>';

    } catch (erro) {
        console.error(erro);
        mensagem.textContent = erro.message;
    }
});

// FORMATAR TELEFONE AUTOMATICAMENTE
campoTelefone.addEventListener('input', () => {
    let numeros = campoTelefone.value.replace(/\D/g, '').slice(0, 11);

    if (numeros.length > 10) {
        campoTelefone.value = `(${numeros.slice(0, 2)}) ${numeros.slice(2, 7)}-${numeros.slice(7)}`;
    } else if (numeros.length > 6) {
        campoTelefone.value = `(${numeros.slice(0, 2)}) ${numeros.slice(2, 6)}-${numeros.slice(6)}`;
    } else if (numeros.length > 2) {
        campoTelefone.value = `(${numeros.slice(0, 2)}) ${numeros.slice(2)}`;
    } else if (numeros.length > 0) {
        campoTelefone.value = `(${numeros}`;
    }
});
