import {salvar,ler,corrigirTexto,identificarArquivo} from "../../nucleo.js";
export const funcao="buscar-em-tudo",categoria="analise-sistema",dona="S.O.K";
export function executar(entrada=""){const texto=corrigirTexto(entrada);const registro={funcao,categoria,dona,entrada:texto,quando:new Date().toISOString(),arquivo:identificarArquivo(funcao+".txt",texto)};const h=ler("sok:analise-sistema:buscar-em-tudo",[]);h.push(registro);salvar("sok:analise-sistema:buscar-em-tudo",h.slice(-200));return{ok:true,dona,categoria,funcao,resultado:"buscar em tudo: "+(texto||"pronto"),registro}}
export function historico(){return ler("sok:analise-sistema:buscar-em-tudo",[])}
