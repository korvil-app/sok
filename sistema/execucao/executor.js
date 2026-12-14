// Executor do S.O.K.: transforma comando em ação no foco (sistema operacional que controla todas as IAs)
const TAREFAS = ["atualizar tudo", "ver estado do sistema", "consertar erro"];
async function executar(comando, dados = {}){
  if (!TAREFAS.includes(comando)) return {ok:false, motivo:'comando fora do foco; chamar a IA dona'};
  return {ok:true, comando, dados, quando:new Date().toISOString()};
}
if (typeof module !== 'undefined') module.exports = {executar, TAREFAS};
