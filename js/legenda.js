/* js/legenda.js — a legenda é desenhada a partir de AA_LEGENDA, nunca do HTML.
   Cor, rótulo, hectare e subtotal de grupo têm uma única origem: o pipeline. */

(function (global) {
  "use strict";

  var AA = global.AA = global.AA || {};
  var fmt = AA.formato;

  var FRASE_METODO = "Áreas medidas no raster original (grade ~30 m), cálculo " +
    "geodésico WGS84.";
  var FRASE_REGRA_TRANSICOES = "Matiz indica o processo; o tom, a classe de " +
    "origem. As permanências usam o matiz da classe correspondente, " +
    "dessaturado, para recuarem visualmente.";
  var CABECALHOS_COMPARAR = {
    uso_1974: "1974 (esquerda)",
    uso_2025: "2025 (direita)"
  };

  var legenda = AA.legenda = AA.legenda || {};

  legenda.dados = null;          /* referência a AA_LEGENDA já validada */
  legenda._indice = {};          /* camada -> cod -> classe válida */
  legenda._declarados = {};      /* camada -> [cod declarado em AA_LEGENDA] */
  legenda._falhas = {};          /* camada -> mensagem de falha do loader */
  legenda._semLegenda = {};      /* camada -> [cod sem entrada na legenda] */

  var REGEX_COR = /^#[0-9A-Fa-f]{6}$/;

  /* --- validação de item (seção 10) -------------------------------------- */

  function itemValido(classe) {
    return classe && typeof classe === "object" &&
      Number.isInteger(classe.cod) &&
      typeof classe.rotulo === "string" && classe.rotulo !== "" &&
      typeof classe.cor === "string" && REGEX_COR.test(classe.cor) &&
      Number.isFinite(classe.areaHa) && classe.areaHa >= 0 &&
      Number.isFinite(classe.pct) && classe.pct >= 0 && classe.pct <= 100 &&
      Number.isInteger(classe.ordem) &&
      (classe.grupo === null || typeof classe.grupo === "string");
  }

  /* Monta os índices. Item individual inválido é ignorado com console.error:
     a classe passa a ser desenhada em magenta (seção 10). */
  legenda.preparar = function (dadosLegenda) {
    legenda.dados = dadosLegenda;
    legenda._indice = {};
    legenda._declarados = {};
    Object.keys(dadosLegenda.camadas).forEach(function (nome) {
      var camada = dadosLegenda.camadas[nome];
      legenda._indice[nome] = {};
      legenda._declarados[nome] = [];
      (camada.classes || []).forEach(function (classe) {
        if (classe && Number.isInteger(classe.cod)) {
          legenda._declarados[nome].push(classe.cod);
        }
        if (!itemValido(classe)) {
          global.console.error("item inválido na legenda de " + nome, classe);
          return;
        }
        legenda._indice[nome][String(classe.cod)] = classe;
      });
    });
  };

  legenda.classe = function (nome, cod) {
    var camada = legenda._indice[nome];
    return (camada && camada[String(cod)]) || null;
  };

  /* Códigos declarados em AA_LEGENDA, usados pela validação de js/dados.js. */
  legenda.codigosDeclarados = function (nome) {
    return legenda._declarados[nome] || [];
  };

  legenda.registrarSemLegenda = function (nome, cod) {
    var lista = legenda._semLegenda[nome] = legenda._semLegenda[nome] || [];
    if (lista.indexOf(cod) === -1) {
      lista.push(cod);
      legenda.desenhar();
    }
  };

  legenda.marcarFalha = function (nome, mensagem) {
    legenda._falhas[nome] = mensagem;
    legenda.desenhar();
  };

  legenda.limparFalha = function (nome) {
    delete legenda._falhas[nome];
    legenda.desenhar();
  };

  /* --- desenho ------------------------------------------------------------ */

  function classesOrdenadas(camada) {
    return (camada.classes || []).filter(itemValido);
  }

  function criarItem(classe, indentado) {
    var item = fmt.elemento("div", "aa-legenda-item" +
                            (indentado ? " aa-legenda-item--indentado" : ""));
    item.title = classe.rotulo + ": " + fmt.quatro(classe.areaHa) + " ha (" +
      fmt.uma(classe.pct) + "%) — código " + classe.cod;

    var swatch = fmt.elemento("span", "aa-swatch");
    swatch.style.backgroundColor = classe.cor;
    swatch.style.borderColor = fmt.escurecer(classe.cor, 0.25);
    item.appendChild(swatch);

    var texto = fmt.elemento("span", "aa-legenda-texto");
    texto.appendChild(fmt.elemento("span", "aa-legenda-rotulo", classe.rotulo));
    texto.appendChild(fmt.elemento("span", "aa-legenda-valor",
                                   fmt.haEPct(classe.areaHa, classe.pct)));
    item.appendChild(texto);
    return item;
  }

  function criarEstado(texto, nome, comBotao) {
    var linha = fmt.elemento("p", "aa-legenda-estado", texto);
    if (comBotao) {
      linha.appendChild(global.document.createTextNode(" "));
      var botao = fmt.elemento("button", "aa-legenda-acao", "tentar novamente");
      botao.type = "button";
      botao.addEventListener("click", function () {
        if (AA.app && AA.app.tentarNovamente) { AA.app.tentarNovamente(nome); }
      });
      linha.appendChild(botao);
    }
    return linha;
  }

  function blocoDeCamada(nome, cabecalho) {
    var camada = legenda.dados.camadas[nome];
    var bloco = fmt.elemento("div", "aa-legenda-bloco");
    bloco.setAttribute("data-camada", nome);

    bloco.appendChild(fmt.elemento("h3", "aa-legenda-cabecalho",
                                   cabecalho || camada.titulo));

    var grupos = camada.grupos;
    if (grupos && grupos.length) {
      bloco.appendChild(fmt.elemento("p", "aa-legenda-regra",
                                     FRASE_REGRA_TRANSICOES));
    }

    if (legenda._falhas[nome]) {
      bloco.appendChild(criarEstado(legenda._falhas[nome], nome, true));
    } else if (AA.camadas && AA.camadas.vazia(nome)) {
      bloco.appendChild(criarEstado("carregando…", nome, false));
    }

    var classes = classesOrdenadas(camada);

    if (grupos && grupos.length) {
      /* subtotal LIDO de grupos: o JS nunca soma área (achado 9) */
      grupos.slice().sort(function (a, b) { return a.ordem - b.ordem; })
        .forEach(function (grupo) {
          var cabeca = fmt.elemento("div", "aa-legenda-grupo");
          cabeca.appendChild(fmt.elemento("span", "aa-legenda-grupo-nome",
                                          grupo.nome));
          cabeca.appendChild(global.document.createTextNode(" "));
          cabeca.appendChild(fmt.elemento(
            "span", "aa-legenda-grupo-subtotal",
            fmt.haEPct(grupo.subtotalHa, grupo.pct)));
          cabeca.title = grupo.nome + ": " + fmt.quatro(grupo.subtotalHa) +
            " ha (" + fmt.uma(grupo.pct) + "%)";
          bloco.appendChild(cabeca);

          classes.filter(function (classe) {
            return classe.grupo === grupo.nome;
          }).sort(function (a, b) { return a.ordem - b.ordem; })
            .forEach(function (classe) {
              bloco.appendChild(criarItem(classe, true));
            });
        });
    } else {
      classes.slice().sort(function (a, b) { return a.ordem - b.ordem; })
        .forEach(function (classe) {
          bloco.appendChild(criarItem(classe, false));
        });
    }

    (legenda._semLegenda[nome] || []).forEach(function (cod) {
      bloco.appendChild(fmt.elemento("p", "aa-legenda-estado",
                                     "classe " + cod + " sem legenda"));
    });

    var rodape = fmt.elemento("p", "aa-legenda-rodape",
                              "Total da camada: " + fmt.uma(camada.totalHa) +
                              " ha. " + FRASE_METODO);
    rodape.title = "Total: " + fmt.quatro(camada.totalHa) + " ha";
    bloco.appendChild(rodape);
    return bloco;
  }

  legenda.desenhar = function () {
    var alvo = document.getElementById("aa-legenda");
    if (!alvo || !legenda.dados) { return; }
    fmt.limpar(alvo);

    if (AA.estado && AA.estado.modo === "comparar") {
      /* achado 10: dois blocos EMPILHADOS, não lado a lado (painel de 340 px) */
      ["uso_1974", "uso_2025"].forEach(function (nome) {
        alvo.appendChild(blocoDeCamada(nome, CABECALHOS_COMPARAR[nome]));
      });
      return;
    }

    var nome = (AA.estado && AA.estado.camada) || "uso_1974";
    alvo.appendChild(blocoDeCamada(nome, null));
  };

}(window));
