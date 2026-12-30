import {salvar,ler,corrigirTexto,identificarArquivo} from "../../nucleo.js";
export const funcao="inventario-licencas",categoria="analise-sistema",dona="S.O.K";
export function executar(entrada=""){const texto=corrigirTexto(entrada);const registro={funcao,categoria,dona,entrada:texto,quando:new Date().toISOString(),arquivo:identificarArquivo(funcao+".txt",texto)};const h=ler("sok:analise-sistema:inventario-licencas",[]);h.push(registro);salvar("sok:analise-sistema:inventario-licencas",h.slice(-200));return{ok:true,dona,categoria,funcao,resultado:"inventario licencas: "+(texto||"pronto"),registro}}
export function historico(){return ler("sok:analise-sistema:inventario-licencas",[])}
