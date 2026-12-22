// Peso leve — sok. sok cuida do peso: sempre o mais leve possível, sem ficar sem nada, ajudando a velocidade das pernas e pés.
// Compactado por fora, extenso por dentro, tudo ligado pelo konector.
(function (global) {
  "use strict";
  var modo = { ia: "sok", nome: "Peso leve", descricao: "sok cuida do peso: sempre o mais leve possível, sem ficar sem nada, ajudando a velocidade das pernas e pés",
    passos: ["compactar", "não duplicar", "carregar só o necessário"], ligaCom: ["apocalipse", "omega"] };
  function executar(entrada) {
    return { modo: modo, entrada: entrada || {}, feito: true };
  }
  var api = { modo: modo, executar: executar };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  global.KorvilParte = global.KorvilParte || {};
  global.KorvilParte["sok/peso-leve"] = api;
})(typeof window !== "undefined" ? window : globalThis);
