/* js/app.js — estado único, aplicarEstado() e inicialização.
   AA.app.aplicarEstado() é a ÚNICA função que mexe em visibilidade, opacidade
   e modo de comparação. */

(function (global) {
  "use strict";

  var AA = global.AA = global.AA || {};
  var fmt = AA.formato;

  AA.estado = {
    modo: "camada",              /* "camada" | "comparar" */
    camada: "uso_1974",          /* uso_1974 | uso_2025 | transicao_1974_2025 */
    opacidade: 0.8,              /* [0.2, 1] */
    base: "ctm50",               /* ctm50 | ctm_multi | rapideye */
    referencias: {drenagem: false, rodovias: false, limite_municipal: false},
    cortina: 50                  /* [0, 100] */
  };

  var estado = AA.estado;
  var app = AA.app = AA.app || {};

  var carregando = {};
  var falhas = {};
  var legendaFatal = false;

  var elBannerFatal = document.getElementById("aa-banner-fatal");
  var elBannerAviso = document.getElementById("aa-banner-aviso");
  var elBannerAvisoTexto = document.getElementById("aa-banner-aviso-texto");
  var elBannerAvisoFechar = document.getElementById("aa-banner-aviso-fechar");
  var elOpacidade = document.getElementById("aa-opacidade");
  var elOpacidadeValor = document.getElementById("aa-opacidade-valor");
  var elBase = document.getElementById("aa-base");
  var elPainel = document.getElementById("aa-painel");
  var elGaveta = document.getElementById("aa-gaveta-botao");
  var elEnquadrar = document.getElementById("aa-botao-enquadrar");

  /* --- banners ------------------------------------------------------------- */

  app.falhaFatal = function (texto) {
    legendaFatal = true;
    if (elBannerFatal) {
      elBannerFatal.textContent = texto;
      elBannerFatal.hidden = false;
    }
  };

  app.avisar = function (texto) {
    if (!elBannerAviso) { return; }
    elBannerAvisoTexto.textContent = texto;
    elBannerAviso.hidden = false;
  };

  if (elBannerAvisoFechar) {
    elBannerAvisoFechar.addEventListener("click", function () {
      elBannerAviso.hidden = true;
    });
  }

  /* --- validação de AA_LEGENDA (caminho fatal da seção 9.2) -------------- */

  function legendaValida(dados) {
    if (!dados || typeof dados !== "object" || !dados.camadas ||
        typeof dados.camadas !== "object") {
      return false;
    }
    return AA.camadas.TEMATICAS.every(function (nome) {
      var camada = dados.camadas[nome];
      return camada && typeof camada.titulo === "string" &&
        Number.isFinite(camada.totalHa) &&
        Array.isArray(camada.classes) && camada.classes.length > 0;
    });
  }

  /* --- carga sob demanda --------------------------------------------------- */

  function mensagemDeErro(erro) {
    if (erro && erro.tipo === "timeout") {
      return "falha ao carregar esta camada (tempo esgotado)";
    }
    if (erro && erro.tipo === "invalido") {
      return "falha ao carregar esta camada (conteúdo inválido)";
    }
    return "falha ao carregar esta camada";
  }

  function referenciaControle(nome) {
    return document.querySelector('[data-ref="' + nome + '"]');
  }

  function marcarFalhaDeReferencia(nome, mensagem) {
    var controle = referenciaControle(nome);
    if (!controle) { return; }
    controle.checked = false;
    controle.disabled = true;
    var opcao = controle.closest(".aa-opcao");
    if (!opcao || opcao.querySelector(".aa-legenda-estado")) { return; }
    var nota = fmt.elemento("span", "aa-legenda-estado", mensagem + " ");
    var botao = fmt.elemento("button", "aa-legenda-acao", "tentar novamente");
    botao.type = "button";
    botao.addEventListener("click", function () { app.tentarNovamente(nome); });
    nota.appendChild(botao);
    opcao.parentNode.insertBefore(nota, opcao.nextSibling);
  }

  function limparFalhaDeReferencia(nome) {
    var controle = referenciaControle(nome);
    if (!controle) { return; }
    controle.disabled = false;
    var opcao = controle.closest(".aa-opcao");
    var nota = opcao && opcao.nextSibling;
    if (nota && nota.classList && nota.classList.contains("aa-legenda-estado")) {
      nota.parentNode.removeChild(nota);
    }
  }

  function garantirDado(nome) {
    if (!nome || !AA.camadas.porId(nome)) { return; }
    if (!AA.camadas.vazia(nome)) { return; }
    if (carregando[nome] || falhas[nome]) { return; }
    carregando[nome] = true;

    AA.dados.carregar(nome, function (erro, colecao) {
      carregando[nome] = false;
      if (erro) {
        falhas[nome] = mensagemDeErro(erro);
        if (AA.camadas.TEMATICAS.indexOf(nome) !== -1) {
          AA.legenda.marcarFalha(nome, falhas[nome]);
        } else {
          marcarFalhaDeReferencia(nome, falhas[nome]);
          estado.referencias[nome] = false;
          AA.camadas.porId(nome).setVisible(false);
        }
        return;
      }
      /* em acerto de cache o callback roda de novo: só alimenta se vazia */
      if (AA.camadas.vazia(nome)) { AA.camadas.alimentar(nome, colecao); }
      AA.legenda.desenhar();
      AA.mapa.render();
    });
  }

  app.tentarNovamente = function (nome) {
    delete falhas[nome];
    if (AA.camadas.TEMATICAS.indexOf(nome) !== -1) {
      AA.legenda.limparFalha(nome);
    } else {
      limparFalhaDeReferencia(nome);
    }
    garantirDado(nome);
  };

  /* --- a única função que mexe em visibilidade, opacidade e modo ---------- */

  app.aplicarEstado = function () {
    estado.opacidade = fmt.limitar(estado.opacidade, 0.2, 1);
    estado.cortina = fmt.limitar(estado.cortina, 0, 100);

    AA.base.definir(estado.base);

    if (legendaFatal) {
      /* sem legenda não existe cor nem área: nenhuma temática é desenhada */
      AA.camadas.TEMATICAS.forEach(function (nome) {
        AA.camadas.porId(nome).setVisible(false);
      });
      AA.comparador.desativar();
    } else if (estado.modo === "comparar") {
      /* estado.camada é preservado e ignorado neste modo (seção 7) */
      ["uso_1974", "uso_2025"].forEach(function (nome) {
        var camada = AA.camadas.porId(nome);
        camada.setVisible(true);
        camada.setOpacity(estado.opacidade);
        garantirDado(nome);
      });
      AA.camadas.porId("transicao_1974_2025").setVisible(false);
      AA.comparador.ativar();
    } else {
      AA.comparador.desativar();
      AA.camadas.TEMATICAS.forEach(function (nome) {
        var camada = AA.camadas.porId(nome);
        camada.setVisible(nome === estado.camada);
        camada.setOpacity(estado.opacidade);
      });
      garantirDado(estado.camada);
    }

    AA.camadas.REFERENCIAS.forEach(function (nome) {
      var ligada = !!estado.referencias[nome];
      AA.camadas.porId(nome).setVisible(ligada);
      if (ligada) { garantirDado(nome); }
    });

    AA.legenda.desenhar();
  };

  /* --- ligação dos controles do painel ----------------------------------- */

  function mostrarOpacidade() {
    if (elOpacidadeValor) {
      elOpacidadeValor.textContent =
        fmt.inteiro(Math.round(estado.opacidade * 100)) + "%";
    }
  }

  Array.prototype.forEach.call(
    document.querySelectorAll('input[name="aa-camada"]'),
    function (radio) {
      radio.addEventListener("change", function () {
        if (!radio.checked) { return; }
        if (radio.value === "comparar") {
          estado.modo = "comparar";
        } else {
          estado.modo = "camada";
          estado.camada = radio.value;
        }
        if (AA.popup) { AA.popup.fechar(); }
        app.aplicarEstado();
      });
    });

  if (elOpacidade) {
    elOpacidade.addEventListener("input", function () {
      estado.opacidade = fmt.limitar(Number(elOpacidade.value) / 100, 0.2, 1);
      mostrarOpacidade();
      app.aplicarEstado();
    });
  }

  Array.prototype.forEach.call(
    document.querySelectorAll("[data-ref]"),
    function (caixa) {
      caixa.addEventListener("change", function () {
        estado.referencias[caixa.getAttribute("data-ref")] = caixa.checked;
        app.aplicarEstado();
      });
    });

  if (elBase) {
    elBase.addEventListener("change", function () {
      estado.base = elBase.value;
      app.aplicarEstado();
    });
  }

  if (elEnquadrar) {
    elEnquadrar.addEventListener("click", function () { AA.vista.enquadrar(); });
  }

  if (elGaveta && elPainel) {
    elGaveta.addEventListener("click", function () {
      var aberto = elPainel.classList.toggle("aa-painel--aberto");
      elGaveta.setAttribute("aria-expanded", aberto ? "true" : "false");
    });
  }

  /* --- inicialização ------------------------------------------------------- */

  if (legendaValida(global.AA_LEGENDA)) {
    AA.legenda.preparar(global.AA_LEGENDA);
  } else {
    global.console.error("AA_LEGENDA ausente ou inválida: " +
                         "nenhuma camada temática será desenhada");
    app.falhaFatal("Não foi possível carregar a legenda; o mapa não será " +
                   "exibido.");
  }

  if (elOpacidade) {
    estado.opacidade = fmt.limitar(Number(elOpacidade.value) / 100, 0.2, 1);
  }
  mostrarOpacidade();
  if (elBase) { elBase.value = estado.base; }
  AA.comparador.definirCortina(estado.cortina);
  AA.comparador._escreverNota();

  app.aplicarEstado();

}(window));
