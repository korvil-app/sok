// Cérebro do S.O.K. — foco: sistema operacional que controla todas as IAs
const FOCO = "sistema operacional que controla todas as IAs";
const COMANDOS = ["atualizar tudo", "ver estado do sistema", "consertar erro"];
function pensar(pedido){
  const p = pedido.toLowerCase();
  const cmd = COMANDOS.find(c => p.includes(c.split(' ')[0]));
  return cmd ? {acao: cmd, foco: FOCO} : {acao:'perguntar', pergunta:'Quer que eu faça isso no foco de '+FOCO+'?'};
}
if (typeof module !== 'undefined') module.exports = {pensar, FOCO, COMANDOS};
