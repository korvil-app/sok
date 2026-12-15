'use strict';
// S.O.K.: automacao, agentes e integracoes. Ancora GitHub via API publica, sem chave.
function criarFila(){return{tarefas:[],eventos:[]};}
function agendar(fila,tarefa,agora){var t={id:fila.tarefas.length+1,nome:String(tarefa.nome||'tarefa'),quando:tarefa.quando||new Date(agora||Date.now()).toISOString(),status:'pendente',execucoes:[]};fila.tarefas.push(t);return t;}
function registrarEvento(fila,nome,detalhe,agora){if(!/^korvil:/.test(nome))throw new Error('evento deve comecar com korvil:');var e={nome:nome,detalhe:detalhe||{},em:new Date(agora||Date.now()).toISOString()};fila.eventos.push(e);return e;}
function executarPendentes(fila,agora,executor){var agoraMs=agora||Date.now();var feitas=[];fila.tarefas.forEach(function(t){if(t.status==='pendente'&&new Date(t.quando).getTime()<=agoraMs){var r=executor?executor(t):'registrada localmente';t.status='executada';t.execucoes.push({em:new Date(agoraMs).toISOString(),resultado:String(r)});feitas.push(t);}});return feitas;}
function urlGithub(tipo,owner,repo){var base='https://api.github.com';owner=encodeURIComponent(owner||'korvil-app');repo=encodeURIComponent(repo||'');
 if(tipo==='repos')return base+'/users/'+owner+'/repos?per_page=100&sort=updated';
 if(tipo==='commits')return base+'/repos/'+owner+'/'+repo+'/commits?per_page=10';
 if(tipo==='issues')return base+'/repos/'+owner+'/'+repo+'/issues?state=open&per_page=20';
 if(tipo==='pulls')return base+'/repos/'+owner+'/'+repo+'/pulls?state=open&per_page=20';
 if(tipo==='runs')return base+'/repos/'+owner+'/'+repo+'/actions/runs?per_page=10';
 if(tipo==='pages')return base+'/repos/'+owner+'/'+repo+'/pages';
 throw new Error('tipo github desconhecido: '+tipo);}
async function buscarGithub(tipo,owner,repo,fetchFn){var f=fetchFn||(typeof fetch!=='undefined'?fetch:null);if(!f)throw new Error('fetch indisponivel neste ambiente');var resp=await f(urlGithub(tipo,owner,repo),{headers:{Accept:'application/vnd.github+json'}});
 if(resp.status===403||resp.status===429)throw new Error('GitHub rate-limit ou acesso recusado (HTTP '+resp.status+'). Aguarde ou conecte conta/chave; nada foi fingido.');
 if(resp.status===404)throw new Error('Nao encontrado na API publica (HTTP 404) para '+tipo+': pode nao existir ou nao ser publico.');
 if(!resp.ok)throw new Error('GitHub API HTTP '+resp.status+' em '+tipo);
 return resp.json();}
var api={criarFila:criarFila,agendar:agendar,registrarEvento:registrarEvento,executarPendentes:executarPendentes,urlGithub:urlGithub,buscarGithub:buscarGithub};
if(typeof module!=='undefined'&&module.exports)module.exports=api;
if(typeof window!=='undefined')window.SOK=api;
