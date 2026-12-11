/* js/sobre.js — modal "Sobre" (seção 7.6).
   Todo o texto é fixo. */

(function (global) {
  "use strict";

  var AA = global.AA = global.AA || {};
  var fmt = AA.formato;

  var elModal = document.getElementById("aa-modal");
  var elConteudo = document.getElementById("aa-modal-conteudo");
  var elFechar = document.getElementById("aa-modal-fechar");
  var elBotao = document.getElementById("aa-botao-sobre");

  var SECOES = [
    {
      titulo: "Origem de cada camada",
      itens: [
        "1974: vetorização da carta topográfica IBGE 1:50.000, acessada via " +
        "BDGEx, com máscara urbana MapBiomas 2025.",
        "2025: classificação RF de uso a partir de imagens Landsat.",
        "Transição compatibilizada: cruzamento dos dados dos dois anos na " +
        "grade comum."
      ]
    },
    {
      titulo: "Bases cartográficas",
      paragrafos: [
        "Base folha topográfica 1:50.000 do BDGEx."
      ]
    },
    {
      titulo: "Atribuições",
      itens: [
        "Base cartográfica: BDGEx / Exército Brasileiro (cartas do IBGE).",
        "Drenagem: Base Hidrográfica Ottocodificada (BHO) 2017 / ANA.",
        "Rodovias: Planimetria GDSP/SP (2007).",
        "Limite municipal: IBGE.",
        "Classificações adaptadas de Porto, 2027."
      ]
    }
  ];

  function montar() {
    if (!elConteudo) { return; }
    fmt.limpar(elConteudo);

    SECOES.forEach(function (secao) {
      elConteudo.appendChild(fmt.elemento("h3", "aa-modal-secao", secao.titulo));
      (secao.paragrafos || []).forEach(function (t) {
        elConteudo.appendChild(fmt.elemento("p", null, t));
      });
      if (secao.itens) {
        var lista = fmt.elemento("ul", null);
        secao.itens.forEach(function (t) {
          lista.appendChild(fmt.elemento("li", null, t));
        });
        elConteudo.appendChild(lista);
      }
    });
  }

  var sobre = AA.sobre = AA.sobre || {};

  sobre.abrir = function () {
    if (!elModal) { return; }
    if (!elConteudo.firstChild) { montar(); }
    elModal.hidden = false;
  };

  sobre.fechar = function () {
    if (elModal) { elModal.hidden = true; }
  };

  if (elBotao) {
    elBotao.addEventListener("click", function () { sobre.abrir(); });
  }
  if (elFechar) {
    elFechar.addEventListener("click", function () { sobre.fechar(); });
  }
  if (elModal) {
    elModal.addEventListener("click", function (evento) {
      if (evento.target === elModal) { sobre.fechar(); }  /* clique fora */
    });
  }
  document.addEventListener("keydown", function (evento) {
    if (evento.key === "Escape") { sobre.fechar(); }
  });

}(window));
