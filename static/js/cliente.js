
const listaServicos = document.getElementById('lista-servicos');
const selectServico = document.getElementById('servico');
const campoData = document.getElementById('data');
const listaHorarios = document.getElementById('lista-horarios');
const campoHora = document.getElementById('hora');
const formulario = document.getElementById('form-agendamento');
const mensagem = document.getElementById('mensagem');
const campoNome = document.getElementById('nome');
const campoTelefone = document.getElementById('telefone');

let identificadorConsultaHorarios = 0;

function obterDataAtual() {
    const hoje = new Date();
    const ano = hoje.getFullYear();
    const mes = String(hoje.getMonth() + 1).padStart(2, '0');
    const dia = String(hoje.getDate()).padStart(2, '0');

    return `${ano}-${mes}-${dia}`;
}

campoData.min = obterDataAtual();
campoData.max = '2027-12-31';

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
            const card = document.createElement('div');
            card.classList.add('card-servico');

            card.innerHTML = `
                <h3>${servico.nome}</h3>
                <p>R$ ${Number(servico.preco).toFixed(2).replace('.', ',')}</p>
            `;

            listaServicos.appendChild(card);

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

carregarServicos();

async function carregarHorarios() {
    const identificadorAtual = ++identificadorConsultaHorarios;

    const servicoId = selectServico.value;
    const dataSelecionada = campoData.value;

    campoHora.value = '';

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
                document.querySelectorAll('.botao-horario')
                    .forEach(botao => botao.classList.remove('selecionado'));

                botao.classList.add('selecionado');
                campoHora.value = botao.textContent;

                mensagem.textContent = '';
            });

            listaHorarios.appendChild(botao);
        });

    } catch (erro) {
        if (identificadorAtual !== identificadorConsultaHorarios) {
            return;
        }

        console.error(erro);
        listaHorarios.innerHTML = '<p>Erro ao carregar horários.</p>';
    }
}

selectServico.addEventListener('change', carregarHorarios);
campoData.addEventListener('change', carregarHorarios);

formulario.addEventListener('submit', async (evento) => {
    evento.preventDefault();

    const nome = campoNome.value.trim();
    const telefone = campoTelefone.value.trim();
    const servicoId = selectServico.value;
    const dataSelecionada = campoData.value;
    const horaSelecionada = campoHora.value;

    if (!nome || !telefone || !servicoId || !dataSelecionada || !horaSelecionada) {
        mensagem.textContent = 'Preencha todos os campos e selecione um horário.';
        return;
    }

    if (dataSelecionada < obterDataAtual() || dataSelecionada > '2027-12-31') {
        mensagem.textContent = 'Escolha uma data entre hoje e 31/12/2027.';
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

        formulario.reset();
        campoHora.value = '';

        campoData.min = obterDataAtual();
        campoData.max = '2027-12-31';

        listaHorarios.innerHTML = '<p>Selecione o serviço e a data.</p>';

    } catch (erro) {
        console.error(erro);
        mensagem.textContent = erro.message;
    }
});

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
