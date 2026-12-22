// Sistematizar — sok. organizar arquivos, pastas e fluxos de trabalho sem ele clicar.
// Compactado por fora, extenso por dentro, tudo ligado pelo konector.
(function (global) {
  "use strict";
  var modo = { ia: "sok", nome: "Sistematizar", descricao: "organizar arquivos, pastas e fluxos de trabalho sem ele clicar",
    passos: ["ler tudo", "organizar", "manter atualizado"], ligaCom: ["kbd", "biblioteca"] };
  function executar(entrada) {
    return { modo: modo, entrada: entrada || {}, feito: true };
  }
  var api = { modo: modo, executar: executar };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  global.KorvilParte = global.KorvilParte || {};
  global.KorvilParte["sok/sistematizar"] = api;
})(typeof window !== "undefined" ? window : globalThis);
