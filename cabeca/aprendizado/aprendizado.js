// aprendizado de sok (corpo completo, sistematiza): ponte para a cabeca do alfa,
// dono unico de cerebro/memoria/mentalidade, sem duplicar memoria.
(function (global) {
  "use strict";
  var modo = { ia: "sok", pasta: "aprendizado", dono: "alfa",
    comando: "K- alfa konector sok aprendizado K-" };
  function executar(entrada) { return { modo: modo, entrada: entrada || {}, feito: true }; }
  var api = { modo: modo, executar: executar };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  global.KorvilCabecaIA = global.KorvilCabecaIA || {};
  global.KorvilCabecaIA["sok/aprendizado"] = api;
})(typeof window !== "undefined" ? window : globalThis);
