import {salvar,ler,corrigirTexto,identificarArquivo} from "../../nucleo.js";
export const funcao="resolver-conflito",categoria="sincronizacao",dona="S.O.K";
export function executar(entrada=""){const texto=corrigirTexto(entrada);const registro={funcao,categoria,dona,entrada:texto,quando:new Date().toISOString(),arquivo:identificarArquivo(funcao+".txt",texto)};const h=ler("sok:sincronizacao:resolver-conflito",[]);h.push(registro);salvar("sok:sincronizacao:resolver-conflito",h.slice(-200));return{ok:true,dona,categoria,funcao,resultado:"resolver conflito: "+(texto||"pronto"),registro}}
export function historico(){return ler("sok:sincronizacao:resolver-conflito",[])}
