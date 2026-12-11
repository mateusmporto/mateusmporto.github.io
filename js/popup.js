/* js/popup.js — identificação por clique (ol.Overlay).
   A geometria é dissolvida por classe, então o popup diz sempre "Área total da
   classe": o número continua igual ao da legenda. */

(function (global) {
  "use strict";

  var AA = global.AA = global.AA || {};
  var fmt = AA.formato;

  var FRASE_COMPARAR = "Ambos os anos são informados, mesmo fora do lado " +
    "visível da cortina.";
  var ANOS = [
    { nome: "uso_1974", rotulo: "1974 (esquerda)", ano: "1974" },
    { nome: "uso_2025", rotulo: "2025 (direita)", ano: "2025" }
  ];

  var elPopup = document.getElementById("aa-popup");
  var elConteudo = document.getElementById("aa-popup-conteudo");
  var elFechar = document.getElementById("aa-popup-fechar");

  var overlay = new ol.Overlay({
    element: elPopup,
    positioning: "bottom-center",
    offset: [0, -14],
    stopEvent: true,
    autoPan: { margin: 20, animation: { duration: 200 } }
  });
  AA.mapa.addOverlay(overlay);

  var popup = AA.popup = AA.popup || {};

  popup.fechar = function () {
    overlay.setPosition(undefined);
    if (elPopup) { elPopup.hidden = true; }
  };

  function abrir(coordenada) {
    elPopup.hidden = false;
    overlay.setPosition(coordenada);
  }

  function texto(pai, conteudo, classe) {
    pai.appendChild(fmt.elemento("p", classe || null, conteudo));
  }

  function rotuloDe(nomeCamada, cod) {
    var classe = AA.legenda.classe(nomeCamada, cod);
    return classe ? classe.rotulo : "classe " + cod + " sem legenda";
  }

  function linhaArea(classe) {
    return "Área total da classe: " + fmt.quatro(classe.areaHa) + " ha (" +
      fmt.uma(classe.pct) + "%)";
  }

  function conteudoCamada(nome, cod) {
    var camada = AA.legenda.dados.camadas[nome];
    var classe = AA.legenda.classe(nome, cod);
    var caixa = global.document.createDocumentFragment();

    caixa.appendChild(fmt.elemento("h3", "aa-popup-titulo", camada.titulo));
    texto(caixa, "Classe: " + (classe ? classe.rotulo : "sem legenda") +
          " (código " + cod + ")");
    if (classe) {
      texto(caixa, linhaArea(classe));
      if (Number.isInteger(classe.origem) && Number.isInteger(classe.destino)) {
        texto(caixa, "Origem (1974): " + rotuloDe("uso_1974", classe.origem));
        texto(caixa, "Destino (2025): " + rotuloDe("uso_2025", classe.destino));
      }
    }
    return caixa;
  }

  function conteudoComparar(achados) {
    var caixa = global.document.createDocumentFragment();
    caixa.appendChild(fmt.elemento("h3", "aa-popup-titulo",
                                   "Comparação 1974 × 2025"));

    ANOS.forEach(function (ano) {
      var cod = achados[ano.nome];
      if (cod === undefined) {
        /* regra fixa da seção 7.5: a pegada citada é a do ano sem feição */
        texto(caixa, ano.rotulo + ": sem dado (fora da pegada de " +
              ano.ano + ")");
        return;
      }
      var classe = AA.legenda.classe(ano.nome, cod);
      texto(caixa, ano.rotulo + ": " +
            (classe ? classe.rotulo : "sem legenda") + " (cód " + cod + ")" +
            (classe ? " — " + fmt.quatro(classe.areaHa) + " ha (" +
             fmt.uma(classe.pct) + "%)" : ""));
    });

    texto(caixa, FRASE_COMPARAR, "aa-popup-nota");
    return caixa;
  }

  function coordenadaTexto(coordenada) {
    var lonLat = ol.proj.toLonLat(coordenada);
    return "lat " + fmt.cinco(lonLat[1]) + " / lon " + fmt.cinco(lonLat[0]);
  }

  /* --- clique -------------------------------------------------------------- */

  AA.mapa.on("singleclick", function (evento) {
    if (!AA.legenda || !AA.legenda.dados) { return; }

    var achados = {};
    AA.mapa.forEachFeatureAtPixel(evento.pixel, function (feicao, camada) {
      if (!camada) { return; }
      var id = null;
      AA.camadas.TEMATICAS.forEach(function (nome) {
        if (AA.camadas.porId(nome) === camada) { id = nome; }
      });
      if (id && achados[id] === undefined) {
        achados[id] = feicao.get("cod");
      }
    }, {
      hitTolerance: 0,
      layerFilter: function (camada) {
        return AA.camadas.TEMATICAS.some(function (nome) {
          return AA.camadas.porId(nome) === camada;
        });
      }
    });

    var comparando = AA.estado.modo === "comparar";
    var encontrou = Object.keys(achados).length > 0;

    if (!encontrou) {            /* clique em área sem feição fecha o popup */
      popup.fechar();
      return;
    }

    fmt.limpar(elConteudo);

    if (comparando) {
      elConteudo.appendChild(conteudoComparar(achados));
    } else {
      var nome = AA.estado.camada;
      if (achados[nome] === undefined) { popup.fechar(); return; }
      elConteudo.appendChild(conteudoCamada(nome, achados[nome]));
    }

    texto(elConteudo, coordenadaTexto(evento.coordinate), "aa-popup-coord");
    abrir(evento.coordinate);
  });

  if (elFechar) {
    elFechar.addEventListener("click", function () { popup.fechar(); });
  }

  document.addEventListener("keydown", function (evento) {
    if (evento.key === "Escape") { popup.fechar(); }
  });

}(window));
