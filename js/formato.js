/* js/formato.js — formatação pt-BR e utilidades de cor/DOM.
   Script clássico (sem módulos): tudo pendurado no namespace global AA. */

(function (global) {
  "use strict";

  var AA = global.AA = global.AA || {};

  var UMA_CASA = new Intl.NumberFormat("pt-BR", {
    minimumFractionDigits: 1, maximumFractionDigits: 1
  });
  var QUATRO_CASAS = new Intl.NumberFormat("pt-BR", {
    minimumFractionDigits: 4, maximumFractionDigits: 4
  });
  var CINCO_CASAS = new Intl.NumberFormat("pt-BR", {
    minimumFractionDigits: 5, maximumFractionDigits: 5
  });
  var INTEIRO = new Intl.NumberFormat("pt-BR", { maximumFractionDigits: 0 });

  var COR = /^#[0-9A-Fa-f]{6}$/;

  AA.formato = {

    /* Hectares e percentuais da legenda: uma casa decimal. */
    uma: function (n) {
      return Number.isFinite(n) ? UMA_CASA.format(n) : "—";
    },

    /* Valor completo, para o title da legenda e para o popup. */
    quatro: function (n) {
      return Number.isFinite(n) ? QUATRO_CASAS.format(n) : "—";
    },

    /* Latitude e longitude do popup. */
    cinco: function (n) {
      return Number.isFinite(n) ? CINCO_CASAS.format(n) : "—";
    },

    inteiro: function (n) {
      return Number.isFinite(n) ? INTEIRO.format(n) : "—";
    },

    corValida: function (cor) {
      return typeof cor === "string" && COR.test(cor);
    },

    /* Escurece uma cor #RRGGBB pela fração indicada (0,25 = 25%).
       Usada no contorno das feições temáticas e na borda do swatch. */
    escurecer: function (cor, fracao) {
      if (!AA.formato.corValida(cor)) { return "#000000"; }
      var f = typeof fracao === "number" ? fracao : 0.25;
      var escala = Math.max(0, Math.min(1, 1 - f));
      var saida = "#";
      for (var i = 1; i < 7; i += 2) {
        var canal = parseInt(cor.substr(i, 2), 16);
        var novo = Math.max(0, Math.min(255, Math.round(canal * escala)));
        saida += ("0" + novo.toString(16)).slice(-2);
      }
      return saida.toUpperCase();
    },

    limitar: function (valor, minimo, maximo) {
      var n = Number(valor);
      if (!Number.isFinite(n)) { return minimo; }
      return Math.max(minimo, Math.min(maximo, n));
    },

    inteiroValido: function (n) {
      return typeof n === "number" && Number.isInteger(n);
    },

    /* --- DOM ------------------------------------------------------------- */

    elemento: function (tag, classe, texto) {
      var el = document.createElement(tag);
      if (classe) { el.className = classe; }
      if (texto !== undefined && texto !== null) { el.textContent = texto; }
      return el;
    },

    limpar: function (el) {
      while (el && el.firstChild) { el.removeChild(el.firstChild); }
      return el;
    },

    /* "18.441,9 ha · 58,0%" — a forma publicada na legenda. */
    haEPct: function (areaHa, pct) {
      return AA.formato.uma(areaHa) + " ha · " + AA.formato.uma(pct) + "%";
    }
  };

}(window));
