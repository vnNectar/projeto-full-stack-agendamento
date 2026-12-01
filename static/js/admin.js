'use strict';
const $ = id => document.getElementById(id);
function mensagem(texto, erro=false){$('mensagem').textContent=texto;$('mensagem').classList.toggle('erro',erro);}
async function api(url,method='GET',body){
 const options={method,credentials:'same-origin',headers:{Accept:'application/json'}};
 if(body!==undefined){options.headers['Content-Type']='application/json';options.body=JSON.stringify(body);}
 const r=await fetch(url,options); const data=await r.json().catch(()=>null);
 if(r.status===401 && !$('login-form')){location.assign('/login');throw new Error('Sessão expirada.');}
 if(!r.ok)throw new Error(data?.mensagem || data?.erro || `Erro HTTP ${r.status}`);
 return data;
}
function lista(data,chave){const items=Array.isArray(data)?data:data?.[chave]??data?.dados;if(!Array.isArray(items))throw new Error('Formato da API incompatível: '+chave);return items;}
async function executar(botao,acao){botao.disabled=true;try{await acao();}catch(e){mensagem(e.message,true);}finally{botao.disabled=false;}}
if($('login-form')){$('login-form').addEventListener('submit',e=>{e.preventDefault();const f=e.currentTarget;executar(f.querySelector('button'),async()=>{await api('/api/login','POST',{email:f.usuario.value.trim(),senha:f.senha.value});location.assign('/admin');});});}
async function carregarAgenda(){
 const data=$('data').value;if(!data)throw new Error('Selecione uma data.');
 const registros=lista(await api('/api/admin/agendamentos?data='+encodeURIComponent(data)),'agendamentos');
 const tbody=$('agenda');tbody.replaceChildren();
 if(!registros.length){const tr=tbody.insertRow();const td=tr.insertCell();td.colSpan=7;td.textContent='Nenhum agendamento para esta data.';}
 for(const a of registros){const tr=tbody.insertRow();const status=a.status??a.situacao??'—';
 for(const valor of [a.nome??a.cliente??a.cliente_nome,a.telefone,a.servico_nome??a.servico?.nome??a.servico??a.servico_id,a.data,a.hora??a.horario,status])tr.insertCell().textContent=valor??'—';
 const td=tr.insertCell();if(!['cancelado','concluido','concluído'].includes(String(status).toLowerCase())){
 for(const [rotulo,novo] of [['Cancelar','cancelado'],['Concluir','concluido']]){const b=document.createElement('button');b.type='button';b.textContent=rotulo;td.append(b);b.onclick=()=>{if(!confirm(rotulo+' este agendamento?'))return;executar(b,async()=>{await api('/api/admin/agendamentos/'+encodeURIComponent(a.id)+'/status','PATCH',{status:novo});await carregarAgenda();mensagem('Agendamento atualizado.');});};}}
 }
}
async function carregarServicos(){const dados=lista(await api('/api/servicos'),'servicos');$('servicos').replaceChildren();for(const s of dados){const li=document.createElement('li');li.textContent=s.nome+' — '+Number(s.preco).toLocaleString('pt-BR',{style:'currency',currency:'BRL'});$('servicos').append(li);}}
if($('agenda')){const hoje=new Date();$('data').value=`${hoje.getFullYear()}-${String(hoje.getMonth()+1).padStart(2,'0')}-${String(hoje.getDate()).padStart(2,'0')}`;
 $('consultar').onclick=()=>executar($('consultar'),carregarAgenda);
 $('servico-form').addEventListener('submit',e=>{e.preventDefault();const f=e.currentTarget;executar(f.querySelector('button'),async()=>{const nome=f.nome.value.trim(),preco=Number(f.preco.value);if(!nome||!Number.isFinite(preco)||preco<=0)throw new Error('Informe nome e preço válido.');await api('/api/servicos','POST',{nome,preco});f.reset();await carregarServicos();mensagem('Serviço cadastrado.');});});
 Promise.all([carregarAgenda(),carregarServicos()]).catch(e=>mensagem(e.message,true));
}
