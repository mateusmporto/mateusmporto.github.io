/* js/mapa.js — vista, bases do BDGEx e controles.
   Este arquivo é o ÚNICO ponto do projeto que define o zoom máximo (16). */

(function (global) {
  "use strict";

  var AA = global.AA = global.AA || {};

  var ATRIBUICAO = "Base: Carta Topográfica — BDGEx / Exército Brasileiro " +
    "(base cartográfica IBGE). Drenagem: BHO 2017 / ANA. Rodovias: " +
    "Planimetria GDSP/SP. Limite municipal: IBGE. Dados temáticos: " +
    "Objetivo A desta dissertação.";

  /* Duas extensões, com papéis diferentes (seção 7.1):
     - a de NAVEGAÇÃO limita o pan e é deliberadamente mais larga que o dado
       (36,24 × 32,11 km);
     - a do DADO é a extensão do raster (25,36 × 19,34 km) e é a usada para
       enquadrar, como manda o design: view.fit(extensaoDoRaster, {padding:
       [20, 20, 20, 20]}).
     Dimensões medidas por via geodésica (WGS84), largura no paralelo central e
     altura no meridiano central; conferem com a grade (909 px × 27,903 m e
     648 px × 29,840 m, o pixel não é quadrado em metros). Enquadrar pela caixa
     de navegação desperdiçaria 1,43× da largura e 1,66× da altura do quadro. */
  var EXTENSAO_4326 = [-50.36, -21.76, -50.01, -21.47];
  var EXTENSAO_3857 = ol.proj.transformExtent(EXTENSAO_4326,
                                              "EPSG:4326", "EPSG:3857");

  /* idêntica a config.EXTENSAO_4326 do pipeline (origem do raster de 909×648) */
  var EXTENSAO_DADO_4326 = [-50.305745742, -21.701859960232927,
                            -50.06077516402048, -21.527227469];
  var EXTENSAO_DADO_3857 = ol.proj.transformExtent(EXTENSAO_DADO_4326,
                                                   "EPSG:4326", "EPSG:3857");

  var vista = new ol.View({
    projection: "EPSG:3857",
    center: ol.proj.fromLonLat([-50.1832605, -21.6145437]),
    zoom: 12,
    minZoom: 10,
    maxZoom: 16,                 /* única definição de zoom máximo do projeto */
    extent: EXTENSAO_3857,
    constrainOnlyCenter: true
  });

  /* --- bases (seção 3.4; todas em https, nunca http) --------------------- */

  function wms(camadaWms) {
    return new ol.source.TileWMS({
      url: "https://bdgex.eb.mil.br/mapcache",
      params: {
        LAYERS: camadaWms,
        VERSION: "1.1.1",
        TILED: true,
        FORMAT: "image/png"
      },
      projection: "EPSG:4326",
      crossOrigin: "anonymous",
      attributions: ATRIBUICAO
    });
  }

  var fontes = {
    ctm50: wms("ctm50"),
    ctm_multi: new ol.source.XYZ({
      url: "https://bdgex.eb.mil.br/mapcache/tms/1.0.0/" +
           "ctmmultiescalas_mercator@GoogleMapsCompatible/{z}/{x}/{-y}.png",
      maxZoom: 18,
      crossOrigin: "anonymous",
      attributions: ATRIBUICAO
    }),
    rapideye: wms("rapideye")
  };

  var camadasBase = {};
  Object.keys(fontes).forEach(function (id) {
    camadasBase[id] = new ol.layer.Tile({
      source: fontes[id],
      zIndex: 0,
      visible: id === "ctm50"
    });
  });

  /* --- mapa --------------------------------------------------------------- */

  var escala = new ol.control.ScaleLine({
    bar: true,
    steps: 4,
    text: true,
    minWidth: 130,
    units: "metric",
    target: document.getElementById("aa-escala")
  });

  var atribuicao = new ol.control.Attribution({
    collapsible: false,
    target: document.getElementById("aa-atribuicao")
  });

  var enquadrar = new ol.control.ZoomToExtent({
    extent: EXTENSAO_DADO_3857,
    tipLabel: "Enquadrar a área"
  });

  var mapa = new ol.Map({
    target: "aa-mapa",
    view: vista,
    layers: Object.keys(camadasBase).map(function (id) {
      return camadasBase[id];
    }),
    controls: [new ol.control.Zoom(), escala, atribuicao, enquadrar]
  });

  /* O OpenLayers fixa z-index 0 nos seus containers de overlay, o que criaria
     um contexto de empilhamento abaixo da cortina (.aa-cortina, z-index 5) e
     esconderia o popup atrás da linha branca. Subir o container que hospeda o
     ol.Overlay do popup e os controles mantém o popup acima da cortina, como
     declara o css (.aa-popup, z-index 20). */
  mapa.getOverlayContainerStopEvent().style.zIndex = "20";

  AA.mapa = mapa;

  AA.base = {
    CAMADAS: camadasBase,
    IDS: Object.keys(camadasBase),

    definir: function (id) {
      if (!camadasBase[id]) { return false; }
      AA.base.IDS.forEach(function (outro) {
        camadasBase[outro].setVisible(outro === id);
      });
      return true;
    }
  };

  AA.vista = {
    EXTENSAO_4326: EXTENSAO_4326,          /* navegação (extent da View) */
    EXTENSAO_3857: EXTENSAO_3857,
    EXTENSAO_DADO_4326: EXTENSAO_DADO_4326,  /* enquadramento (raster) */
    EXTENSAO_DADO_3857: EXTENSAO_DADO_3857,

    enquadrar: function () {
      vista.fit(EXTENSAO_DADO_3857, { padding: [20, 20, 20, 20] });
    }
  };

  /* --- portão de tiles: 3 erros em 10 s => banner dispensável ------------- */

  var erros = [];
  var avisou = false;

  function registrarErro() {
    var agora = Date.now();
    erros.push(agora);
    erros = erros.filter(function (t) { return agora - t <= 10000; });
    global.console.warn("tile da base não carregou (" + erros.length +
                        " erro(s) em 10 s)");
    if (erros.length >= 3 && !avisou && AA.app && AA.app.avisar) {
      avisou = true;
      /* A base NÃO é trocada automaticamente: a escolha é do usuário. */
      AA.app.avisar("O serviço BDGEx não respondeu. Tente outra base no " +
                    "seletor ou recarregue.");
    }
  }

  Object.keys(fontes).forEach(function (id) {
    fontes[id].on("tileloaderror", registrarErro);
  });

}(window));
