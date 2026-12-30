import {salvar,ler,corrigirTexto,identificarArquivo} from "../../nucleo.js";
export const funcao="sincronizar-metadados",categoria="sincronizacao",dona="S.O.K";
export function executar(entrada=""){const texto=corrigirTexto(entrada);const registro={funcao,categoria,dona,entrada:texto,quando:new Date().toISOString(),arquivo:identificarArquivo(funcao+".txt",texto)};const h=ler("sok:sincronizacao:sincronizar-metadados",[]);h.push(registro);salvar("sok:sincronizacao:sincronizar-metadados",h.slice(-200));return{ok:true,dona,categoria,funcao,resultado:"sincronizar metadados: "+(texto||"pronto"),registro}}
export function historico(){return ler("sok:sincronizacao:sincronizar-metadados",[])}
