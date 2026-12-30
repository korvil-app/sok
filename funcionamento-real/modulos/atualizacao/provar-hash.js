import {salvar,ler,corrigirTexto,identificarArquivo} from "../../nucleo.js";
export const funcao="provar-hash",categoria="atualizacao",dona="S.O.K";
export function executar(entrada=""){const texto=corrigirTexto(entrada);const registro={funcao,categoria,dona,entrada:texto,quando:new Date().toISOString(),arquivo:identificarArquivo(funcao+".txt",texto)};const h=ler("sok:atualizacao:provar-hash",[]);h.push(registro);salvar("sok:atualizacao:provar-hash",h.slice(-200));return{ok:true,dona,categoria,funcao,resultado:"provar hash: "+(texto||"pronto"),registro}}
export function historico(){return ler("sok:atualizacao:provar-hash",[])}
