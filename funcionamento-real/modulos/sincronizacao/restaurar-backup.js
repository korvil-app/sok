import {salvar,ler,corrigirTexto,identificarArquivo} from "../../nucleo.js";
export const funcao="restaurar-backup",categoria="sincronizacao",dona="S.O.K";
export function executar(entrada=""){const texto=corrigirTexto(entrada);const registro={funcao,categoria,dona,entrada:texto,quando:new Date().toISOString(),arquivo:identificarArquivo(funcao+".txt",texto)};const h=ler("sok:sincronizacao:restaurar-backup",[]);h.push(registro);salvar("sok:sincronizacao:restaurar-backup",h.slice(-200));return{ok:true,dona,categoria,funcao,resultado:"restaurar backup: "+(texto||"pronto"),registro}}
export function historico(){return ler("sok:sincronizacao:restaurar-backup",[])}
