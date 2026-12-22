// Montar o corpo — sok. sok é o corpo, estrutura toda: montar e sistematizar o corpo inteiro, cada parte no seu lugar.
// Compactado por fora, extenso por dentro, tudo ligado pelo konector.
(function (global) {
  "use strict";
  var modo = { ia: "sok", nome: "Montar o corpo", descricao: "sok é o corpo, estrutura toda: montar e sistematizar o corpo inteiro, cada parte no seu lugar",
    passos: ["pegar cada IA", "colocar no lugar", "sistematizar tudo"], ligaCom: ["genesis", "alfa"] };
  function executar(entrada) {
    return { modo: modo, entrada: entrada || {}, feito: true };
  }
  var api = { modo: modo, executar: executar };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  global.KorvilParte = global.KorvilParte || {};
  global.KorvilParte["sok/montar-corpo"] = api;
})(typeof window !== "undefined" ? window : globalThis);
