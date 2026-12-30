import {salvar,ler,corrigirTexto,identificarArquivo} from "../../nucleo.js";
export const funcao="pausar-cancelar",categoria="controle",dona="S.O.K";
export function executar(entrada=""){const texto=corrigirTexto(entrada);const registro={funcao,categoria,dona,entrada:texto,quando:new Date().toISOString(),arquivo:identificarArquivo(funcao+".txt",texto)};const h=ler("sok:controle:pausar-cancelar",[]);h.push(registro);salvar("sok:controle:pausar-cancelar",h.slice(-200));return{ok:true,dona,categoria,funcao,resultado:"pausar cancelar: "+(texto||"pronto"),registro}}
export function historico(){return ler("sok:controle:pausar-cancelar",[])}
