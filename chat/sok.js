// S.O.K — sistematiza o fluxo entre as partes (parte do Chat Ao Vivo, sem API)
window.KORVIL_CHAT_PARTS=window.KORVIL_CHAT_PARTS||{};
window.KORVIL_CHAT_PARTS['S.O.K']={nome:'S.O.K',funcao:'sistematiza o fluxo entre as partes',
fluxo:[],registrar(passo){this.fluxo.push({passo,quando:new Date().toISOString()});return this.fluxo.slice(-20)}
};
