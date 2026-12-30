import {salvar,ler,corrigirTexto,identificarArquivo} from "../../nucleo.js";
export const funcao="atualizar-por-cima",categoria="atualizacao",dona="S.O.K";
export function executar(entrada=""){const texto=corrigirTexto(entrada);const registro={funcao,categoria,dona,entrada:texto,quando:new Date().toISOString(),arquivo:identificarArquivo(funcao+".txt",texto)};const h=ler("sok:atualizacao:atualizar-por-cima",[]);h.push(registro);salvar("sok:atualizacao:atualizar-por-cima",h.slice(-200));return{ok:true,dona,categoria,funcao,resultado:"atualizar por cima: "+(texto||"pronto"),registro}}
export function historico(){return ler("sok:atualizacao:atualizar-por-cima",[])}
