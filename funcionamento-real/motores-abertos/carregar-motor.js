// K-ONECTOR:motor:sok — carrega o motor aberto da dona sob demanda (pesos no aparelho)
export const MOTOR={"ia": "S.O.K", "key": "sok", "motor": "Workbox + Dexie", "licenca": "MIT / Apache-2.0", "fonte": "GoogleChrome/workbox + dexie/Dexie.js", "uso": "sistema operacional web offline/auto-save", "repo_dona": "sok", "regra": "arquivo do motor SO na dona; outras IAs so comando/link K-ONECTOR, sem duplicar arquivo inteiro", "pesos": "pesos grandes baixam uma vez no aparelho dele, nao pesam no repo"};
export async function carregarMotor(){return MOTOR}
