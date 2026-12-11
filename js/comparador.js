/* js/comparador.js — cortina vertical 1974 × 2025.
   O recorte não é visibilidade nem opacidade: tem dono próprio, com
   ativar()/desativar() chamadas por AA.app.aplicarEstado() na troca de modo.

   Decisão 1 do plano (achado 2): o input[type=range] cobre a largura do mapa
   mas tem pointer-events: none e serve só de alvo de TECLADO; o arraste é da
   div.aa-alca de 44x44 px. Assim o singleclick do OpenLayers continua chegando
   ao mapa e o popup abre no modo comparar. */

(function (global) {
  "use strict";

  var AA = global.AA = global.AA || {};
  var fmt = AA.formato;

  var comparador = AA.comparador = AA.comparador || {};

  comparador._chaves = [];       /* ol.EventsKey[] */

  var elCortina = document.getElementById("aa-cortina");
  var elAlca = document.getElementById("aa-alca");
  var elRange = document.getElementById("aa-cortina-range");
  var elBloco = document.getElementById("aa-bloco-comparacao");
  var elNota = document.getElementById("aa-nota-pegadas");
  var elMapa = document.getElementById("aa-mapa");

  /* --- recorte ------------------------------------------------------------ */

  function recortar(camada, lado) {
    var clipou = false;          /* garante o par save/restore */

    var k1 = camada.on("prerender", function (e) {
      var ctx = e.context;
      var tam = AA.mapa.getSize();
      if (!ctx || !tam) { clipou = false; return; }
      var x = tam[0] * AA.estado.cortina / 100;
      var a = lado === "esquerda" ? [0, 0] : [x, 0];
      var b = lado === "esquerda" ? [x, tam[1]] : [tam[0], tam[1]];
      var p1 = ol.render.getRenderPixel(e, a);
      var p2 = ol.render.getRenderPixel(e, [b[0], a[1]]);
      var p3 = ol.render.getRenderPixel(e, b);
      var p4 = ol.render.getRenderPixel(e, [a[0], b[1]]);
      ctx.save();
      ctx.beginPath();
      ctx.moveTo(p1[0], p1[1]);
      ctx.lineTo(p2[0], p2[1]);
      ctx.lineTo(p3[0], p3[1]);
      ctx.lineTo(p4[0], p4[1]);
      ctx.closePath();
      ctx.clip();
      clipou = true;
    });

    var k2 = camada.on("postrender", function (e) {
      if (clipou) { e.context.restore(); clipou = false; }
    });

    return [k1, k2];
  }

  comparador.ativar = function () {
    if (comparador._chaves.length) { return; }      /* idempotente */
    comparador._chaves = [].concat(
      recortar(AA.camadas.porId("uso_1974"), "esquerda"),
      recortar(AA.camadas.porId("uso_2025"), "direita"));
    comparador.definirCortina(AA.estado.cortina);
    if (elCortina) { elCortina.hidden = false; }
    if (elBloco) { elBloco.hidden = false; }
    escreverNota();
  };

  comparador.desativar = function () {
    if (elCortina) { elCortina.hidden = true; }
    if (elBloco) { elBloco.hidden = true; }
    if (!comparador._chaves.length) { return; }     /* idempotente */
    ol.Observable.unByKey(comparador._chaves);
    comparador._chaves = [];
    AA.camadas.porId("uso_1974").changed();
    AA.camadas.porId("uso_2025").changed();
  };

  /* --- posição da cortina ------------------------------------------------- */

  comparador.definirCortina = function (valor) {
    var pct = fmt.limitar(valor, 0, 100);
    AA.estado.cortina = pct;
    document.documentElement.style.setProperty("--cortina", String(pct));
    if (elRange && Number(elRange.value) !== pct) {
      elRange.value = String(pct);
    }
    /* render(), não aplicarEstado(): nada de reavaliar camadas por pixel */
    if (AA.mapa) { AA.mapa.render(); }
  };

  /* --- arraste (alça 44x44 com setPointerCapture) ------------------------- */

  function pctDoEvento(evento) {
    if (!elMapa) { return AA.estado.cortina; }
    var caixa = elMapa.getBoundingClientRect();
    if (!caixa.width) { return AA.estado.cortina; }
    return ((evento.clientX - caixa.left) / caixa.width) * 100;
  }

  if (elAlca) {
    elAlca.addEventListener("pointerdown", function (evento) {
      evento.preventDefault();
      evento.stopPropagation();  /* o mapa não deve interpretar como pan */
      elAlca.setPointerCapture(evento.pointerId);
      elAlca.classList.add("aa-alca--ativa");
    });

    elAlca.addEventListener("pointermove", function (evento) {
      if (!elAlca.hasPointerCapture(evento.pointerId)) { return; }
      evento.preventDefault();
      comparador.definirCortina(pctDoEvento(evento));
    });

    function soltar(evento) {
      if (elAlca.hasPointerCapture(evento.pointerId)) {
        elAlca.releasePointerCapture(evento.pointerId);
      }
      elAlca.classList.remove("aa-alca--ativa");
    }

    elAlca.addEventListener("pointerup", soltar);
    elAlca.addEventListener("pointercancel", soltar);
  }

  /* Teclado: o próprio range dá setas de 1% (step) e Home/End nos extremos. */
  if (elRange) {
    elRange.addEventListener("input", function () {
      comparador.definirCortina(elRange.value);
    });
  }

  /* --- nota das pegadas diferentes (seção 7.4) ---------------------------- */

  function escreverNota() {
    if (!elNota || !AA.legenda || !AA.legenda.dados) { return; }
    var camadas = AA.legenda.dados.camadas;
    elNota.textContent = "As áreas de 1974 e 2025 referem-se a pegadas " +
      "ligeiramente diferentes (" +
      fmt.inteiro(camadas.uso_1974.totalHa) + " ha e " +
      fmt.inteiro(camadas.uso_2025.totalHa) + " ha): a máscara de 2025 " +
      "inclui a área urbana ampliada. A comparação por transição (" +
      fmt.inteiro(camadas.transicao_1974_2025.totalHa) + " ha) usa a " +
      "interseção das duas.";
  }

  comparador._escreverNota = escreverNota;

}(window));
