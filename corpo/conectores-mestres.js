// Conectores mestres do sok: o sok recebe os prompts do genesis, transforma
// ja em comando e vira codigo. Cria o sok e os conectores mestres, um por IA,
// ja preparando as conexoes. Dentro dos conectores mestres do sok ficam as
// conexoes mestres, dentro as conexoes, pontes mestres, pontes, ancoras
// mestres, ancoras e ligacoes infinitas. Dentro de cada coisa de cada IA
// tambem, reestruturando assim.
(function (global) {
  "use strict";
  var ias = ["genesis","sok","alfa","kor","kbd","klone","konversa","kod","armageddon",
    "forja","komfome","kai","keditor","apocalipse","omega","korvil-app","kl","kuantus",
    "sistemak","ktp","kafortunado","kalma"];
  var camadas = ["conectores mestres","conexoes mestres","conexoes","pontes mestres",
    "pontes","ancoras mestres","ancoras","ligacoes infinitas"];
  function promptParaCodigo(prompt) {
    return { prompt: prompt, comando: "K- sok konector alfa K-", codigo: "executar: " + prompt };
  }
  function criarConectoresMestres() {
    return ias.map(function (ia) { return { ia: ia, camadas: camadas }; });
  }
  var api = { ias: ias, camadas: camadas, promptParaCodigo: promptParaCodigo, criarConectoresMestres: criarConectoresMestres };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  global.KorvilConectoresMestres = api;
})(typeof window !== "undefined" ? window : globalThis);
