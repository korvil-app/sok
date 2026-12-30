import {salvar,ler,corrigirTexto,identificarArquivo} from "../../nucleo.js";
export const funcao="backup-completo",categoria="sincronizacao",dona="S.O.K";
export function executar(entrada=""){const texto=corrigirTexto(entrada);const registro={funcao,categoria,dona,entrada:texto,quando:new Date().toISOString(),arquivo:identificarArquivo(funcao+".txt",texto)};const h=ler("sok:sincronizacao:backup-completo",[]);h.push(registro);salvar("sok:sincronizacao:backup-completo",h.slice(-200));return{ok:true,dona,categoria,funcao,resultado:"backup completo: "+(texto||"pronto"),registro}}
export function historico(){return ler("sok:sincronizacao:backup-completo",[])}
