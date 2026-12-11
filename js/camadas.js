/* js/camadas.js — as seis camadas de dado, criadas uma única vez com fonte
   vazia e zIndex fixo, e os estilos. O loader (js/dados.js) apenas alimenta a
   fonte: a ordem de desenho não depende da ordem dos cliques do usuário. */

(function (global) {
  "use strict";

  var AA = global.AA = global.AA || {};
  var fmt = AA.formato;

  var Z = { base: 0, tematica: 10, rodovias: 20, drenagem: 30, limite: 40 };

  var OPACIDADE_PADRAO = 0.8;    /* AA.app.aplicarEstado() é quem manda */
  var ZOOM_ROTULO = 13;
  var SEM_LEGENDA = "#FF00FF";   /* falha visível, de propósito (seção 9.2) */

  var CAMADAS_TEMATICAS = ["uso_1974", "uso_2025", "transicao_1974_2025"];

  /* --- estilos temáticos -------------------------------------------------- */

  AA.estilos = AA.estilos || {};

  AA.estilos.tematico = function (idCamada) {
    var cache = {};
    var reclamados = {};

    return function (feicao) {
      var cod = feicao.get("cod");
      var chave = String(cod);
      if (cache[chave]) { return cache[chave]; }

      var classe = (AA.legenda && AA.legenda.classe)
        ? AA.legenda.classe(idCamada, cod) : null;
      var cor = (classe && fmt.corValida(classe.cor)) ? classe.cor : null;

      if (!cor) {
        cor = SEM_LEGENDA;
        if (!reclamados[chave]) {
          reclamados[chave] = true;
          global.console.error("classe " + chave + " sem legenda em " +
                               idCamada + ": desenhada em magenta");
          if (AA.legenda && AA.legenda.registrarSemLegenda) {
            AA.legenda.registrarSemLegenda(idCamada, cod);
          }
        }
      }

      cache[chave] = new ol.style.Style({
        fill: new ol.style.Fill({ color: cor }),
        stroke: new ol.style.Stroke({
          color: fmt.escurecer(cor, 0.25),
          width: 0.7
        })
      });
      return cache[chave];
    };
  };

  /* --- estilos das camadas de referência (seção 7.2) --------------------- */

  function zoomAtual() {
    var z = AA.mapa ? AA.mapa.getView().getZoom() : 0;
    return typeof z === "number" ? z : 0;
  }

  function textoLinha(texto) {
    return new ol.style.Text({
      text: texto,
      placement: "line",
      font: "11px system-ui, sans-serif",
      fill: new ol.style.Fill({ color: "#1F5F8B" }),
      stroke: new ol.style.Stroke({ color: "#FFFFFF", width: 3 }),
      overflow: false
    });
  }

  AA.estilos.drenagem = function (feicao) {
    /* achado 14: ordem nula produziria largura NaN (linha invisível, sem erro) */
    var ordem = Math.min(6, Math.max(1, feicao.get("ordem") || 1));
    var nome = feicao.get("nome") || "";
    return new ol.style.Style({
      stroke: new ol.style.Stroke({
        color: "#3B7EA1",
        width: 0.8 + 0.35 * ordem
      }),
      text: (nome !== "" && zoomAtual() >= ZOOM_ROTULO)
        ? textoLinha(nome) : undefined
    });
  };

  AA.estilos.rodovias = function (feicao) {
    var classe = feicao.get("classe") || "";
    var pav = feicao.get("pav") || "";
    var sigla = feicao.get("sigla") || "";
    var largura = classe === "Rodovia" ? 1.8 : 1.0;
    var tracos = pav === "Não Pavimentada" ? [6, 4] : undefined;

    var halo = new ol.style.Style({
      stroke: new ol.style.Stroke({ color: "#FFFFFF", width: largura + 3 })
    });
    var traco = new ol.style.Style({
      stroke: new ol.style.Stroke({
        color: "#6B6B6B",
        width: largura,
        lineDash: tracos
      }),
      text: (sigla !== "" && zoomAtual() >= ZOOM_ROTULO)
        ? textoLinha(sigla) : undefined
    });
    return [halo, traco];
  };

  AA.estilos.limite = new ol.style.Style({
    stroke: new ol.style.Stroke({ color: "#333333", width: 1.2 })
  });

  /* --- criação das seis camadas ------------------------------------------ */

  function vetorial(opcoes) {
    return new ol.layer.Vector({
      source: new ol.source.Vector(),
      zIndex: opcoes.zIndex,
      visible: false,
      opacity: opcoes.opacidade === undefined ? 1 : opcoes.opacidade,
      declutter: !!opcoes.declutter,
      style: opcoes.style
    });
  }

  var porId = {};

  CAMADAS_TEMATICAS.forEach(function (id) {
    porId[id] = vetorial({
      zIndex: Z.tematica,
      opacidade: OPACIDADE_PADRAO,
      style: AA.estilos.tematico(id)
    });
  });

  porId.rodovias = vetorial({
    zIndex: Z.rodovias, declutter: true, style: AA.estilos.rodovias
  });
  porId.drenagem = vetorial({
    zIndex: Z.drenagem, declutter: true, style: AA.estilos.drenagem
  });
  porId.limite_municipal = vetorial({
    zIndex: Z.limite, style: AA.estilos.limite
  });

  Object.keys(porId).forEach(function (id) {
    AA.mapa.addLayer(porId[id]);
  });

  var formatoGeoJSON = new ol.format.GeoJSON();

  AA.camadas = {
    Z: Z,
    TEMATICAS: CAMADAS_TEMATICAS,
    REFERENCIAS: ["drenagem", "rodovias", "limite_municipal"],

    /* devolve sempre a camada para os seis ids conhecidos; null só para
       id desconhecido (seção 7) */
    porId: function (id) {
      return Object.prototype.hasOwnProperty.call(porId, id) ? porId[id] : null;
    },

    vazia: function (id) {
      var camada = AA.camadas.porId(id);
      return !camada || camada.getSource().getFeatures().length === 0;
    },

    alimentar: function (id, colecao) {
      var camada = AA.camadas.porId(id);
      if (!camada) { return 0; }
      var feicoes = formatoGeoJSON.readFeatures(colecao, {
        dataProjection: "EPSG:4326",
        featureProjection: "EPSG:3857"
      });
      camada.getSource().addFeatures(feicoes);
      return feicoes.length;
    }
  };

}(window));
