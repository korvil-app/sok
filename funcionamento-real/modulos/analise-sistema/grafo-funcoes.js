import {salvar,ler,corrigirTexto,identificarArquivo} from "../../nucleo.js";
export const funcao="grafo-funcoes",categoria="analise-sistema",dona="S.O.K";
export function executar(entrada=""){const texto=corrigirTexto(entrada);const registro={funcao,categoria,dona,entrada:texto,quando:new Date().toISOString(),arquivo:identificarArquivo(funcao+".txt",texto)};const h=ler("sok:analise-sistema:grafo-funcoes",[]);h.push(registro);salvar("sok:analise-sistema:grafo-funcoes",h.slice(-200));return{ok:true,dona,categoria,funcao,resultado:"grafo funcoes: "+(texto||"pronto"),registro}}
export function historico(){return ler("sok:analise-sistema:grafo-funcoes",[])}
