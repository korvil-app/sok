import {salvar,ler,corrigirTexto,identificarArquivo} from "../../nucleo.js";
export const funcao="verificar-versao",categoria="atualizacao",dona="S.O.K";
export function executar(entrada=""){const texto=corrigirTexto(entrada);const registro={funcao,categoria,dona,entrada:texto,quando:new Date().toISOString(),arquivo:identificarArquivo(funcao+".txt",texto)};const h=ler("sok:atualizacao:verificar-versao",[]);h.push(registro);salvar("sok:atualizacao:verificar-versao",h.slice(-200));return{ok:true,dona,categoria,funcao,resultado:"verificar versao: "+(texto||"pronto"),registro}}
export function historico(){return ler("sok:atualizacao:verificar-versao",[])}
