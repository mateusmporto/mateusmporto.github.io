/* js/dados.js — registro arquivo → global, validação POR CAMADA e loader
   sob demanda por injeção de <script> (funciona em file://, sem fetch). */

(function (global) {
  "use strict";

  var AA = global.AA = global.AA || {};
  var dados = AA.dados = AA.dados || {};

  var TIMEOUT_MS = 30000;

  /* Mapeamento arquivo → global (seção 4 do design). Não é derivável do nome,
     por isso é explícito; precisa casar com config.GLOBAL_POR_CAMADA do
     pipeline (testado em pipeline/testes/test_integracao.py). */
  dados.REGISTRO = {
    uso_1974: "AA_DADOS_USO_1974",
    uso_2025: "AA_DADOS_USO_2025",
    transicao_1974_2025: "AA_DADOS_TRANSICAO",
    drenagem: "AA_DADOS_DRENAGEM",
    rodovias: "AA_DADOS_RODOVIAS",
    limite_municipal: "AA_DADOS_LIMITE"
  };

  /* Validação POR CAMADA (achado 1): as camadas auxiliares publicadas pelo
     pipeline NÃO têm properties.cod — drenagem traz {nome, ordem}, rodovias
     {sigla, classe, pav} e o limite municipal não traz atributo algum. Uma
     regra única exigindo cod desabilitaria as três. Espelha
     pipeline/testes/apoio.py (ESQUEMA + validar_colecao). */
  dados.ESQUEMA = {
    uso_1974: { obrig: { cod: "int" }, opc: {}, codNaLegenda: true },
    uso_2025: { obrig: { cod: "int" }, opc: {}, codNaLegenda: true },
    transicao_1974_2025: { obrig: { cod: "int" }, opc: {}, codNaLegenda: true },
    drenagem: { obrig: {}, opc: { nome: "str", ordem: "int" } },
    rodovias: { obrig: {}, opc: { sigla: "str", classe: "str", pav: "str" } },
    limite_municipal: { obrig: {}, opc: {} }
  };

  dados.ORDEM_MIN = 1;
  dados.ORDEM_MAX = 6;

  dados._promessas = {};

  function tipoOk(valor, tipo) {
    if (tipo === "int") {
      return typeof valor === "number" && Number.isInteger(valor);
    }
    return typeof valor === "string";
  }

  /* Devolve a lista de problemas; vazia significa coleção válida. */
  dados.validar = function (nome, colecao) {
    var esquema = dados.ESQUEMA[nome];
    if (!esquema) { return ["camada desconhecida: " + nome]; }
    if (!colecao || typeof colecao !== "object") { return ["coleção não é objeto"]; }
    if (colecao.type !== "FeatureCollection") { return ["type != FeatureCollection"]; }
    if (!Array.isArray(colecao.features) || colecao.features.length === 0) {
      return ["features ausente, não-array ou vazio"];
    }

    var codigos = null;
    if (esquema.codNaLegenda && AA.legenda && AA.legenda.codigosDeclarados) {
      codigos = AA.legenda.codigosDeclarados(nome);
    }

    var problemas = [];
    for (var i = 0; i < colecao.features.length && problemas.length < 10; i += 1) {
      var feicao = colecao.features[i];
      if (!feicao || typeof feicao !== "object") {
        problemas.push("feição " + i + " não é objeto");
        continue;
      }
      if (!feicao.geometry) { problemas.push("feição " + i + " sem geometria"); }
      var props = feicao.properties || {};
      var chave;
      for (chave in esquema.obrig) {
        if (!Object.prototype.hasOwnProperty.call(esquema.obrig, chave)) { continue; }
        if (!(chave in props)) {
          problemas.push("feição " + i + " sem " + chave);
        } else if (!tipoOk(props[chave], esquema.obrig[chave])) {
          problemas.push("feição " + i + ": " + chave + " não é " +
                         esquema.obrig[chave]);
        }
      }
      for (chave in esquema.opc) {
        if (!Object.prototype.hasOwnProperty.call(esquema.opc, chave)) { continue; }
        if (chave in props && !tipoOk(props[chave], esquema.opc[chave])) {
          problemas.push("feição " + i + ": " + chave + " não é " +
                         esquema.opc[chave]);
        }
      }
      if (nome === "drenagem" && "ordem" in props) {
        var ordem = props.ordem;
        if (!Number.isInteger(ordem) ||
            ordem < dados.ORDEM_MIN || ordem > dados.ORDEM_MAX) {
          problemas.push("feição " + i + ": ordem fora de " +
                         dados.ORDEM_MIN + ".." + dados.ORDEM_MAX);
        }
      }
      if (codigos && codigos.indexOf(props.cod) === -1) {
        problemas.push("feição " + i + ": cod " + props.cod +
                       " sem entrada na legenda");
      }
    }
    return problemas;
  };

  /* Checagem amostrada de coordenadas (seção 10): avisa uma vez, não bloqueia. */
  var EXTENSAO = [-50.36, -21.76, -50.01, -21.47];
  var FOLGA = 0.01;
  var avisouCoordenada = false;

  function conferirCoordenadas(nome, colecao) {
    if (avisouCoordenada) { return; }
    var vistos = {};
    for (var i = 0; i < colecao.features.length; i += 1) {
      var props = colecao.features[i].properties || {};
      var marca = String(props.cod);
      if (vistos[marca]) { continue; }
      vistos[marca] = true;
      var ponto = primeiroPonto(colecao.features[i].geometry);
      if (!ponto) { continue; }
      if (ponto[0] < EXTENSAO[0] - FOLGA || ponto[0] > EXTENSAO[2] + FOLGA ||
          ponto[1] < EXTENSAO[1] - FOLGA || ponto[1] > EXTENSAO[3] + FOLGA) {
        avisouCoordenada = true;
        global.console.warn("coordenada fora da extensão esperada em " + nome +
                            ": " + ponto.join(", "));
        return;
      }
    }
  }

  function primeiroPonto(geometria) {
    if (!geometria || !geometria.coordinates) { return null; }
    var atual = geometria.coordinates;
    while (Array.isArray(atual) && Array.isArray(atual[0])) { atual = atual[0]; }
    return (Array.isArray(atual) && typeof atual[0] === "number") ? atual : null;
  }

  function injetar(nome) {
    var url = "./dados/" + nome + ".js";
    var nomeGlobal = dados.REGISTRO[nome];
    return new Promise(function (resolver, rejeitar) {
      var script = document.createElement("script");
      var encerrado = false;
      var relogio = global.setTimeout(function () {
        terminar({ tipo: "timeout", nome: nome, url: url, global: nomeGlobal,
                   detalhe: "tempo esgotado (30 s)" });
      }, TIMEOUT_MS);

      function terminar(erro, colecao) {
        if (encerrado) { return; }
        encerrado = true;
        global.clearTimeout(relogio);
        script.onload = null;
        script.onerror = null;
        if (erro) {
          /* Achado 16: apagar a promessa permite "tentar novamente". */
          delete dados._promessas[nome];
          global.console.error("falha ao carregar camada", erro);
          rejeitar(erro);
        } else {
          resolver(colecao);
        }
      }

      script.onload = function () {
        var colecao = global[nomeGlobal];
        if (colecao === undefined) {
          terminar({ tipo: "invalido", nome: nome, url: url, global: nomeGlobal,
                     detalhe: "global ausente após a carga" });
          return;
        }
        var problemas = dados.validar(nome, colecao);
        if (problemas.length) {
          terminar({ tipo: "invalido", nome: nome, url: url, global: nomeGlobal,
                     detalhe: problemas.join("; ") });
          return;
        }
        conferirCoordenadas(nome, colecao);
        terminar(null, colecao);
      };

      script.onerror = function () {
        terminar({ tipo: "rede", nome: nome, url: url, global: nomeGlobal,
                   detalhe: "script.onerror" });
      };

      script.src = url;
      script.async = true;
      document.head.appendChild(script);
    });
  }

  /* AA.dados.carregar(nome, cb)
       sucesso: cb(null, colecao)
       falha:   cb({tipo: "rede"|"timeout"|"invalido", nome, url, global, detalhe})
     cb é sempre chamado assincronamente (via Promise) e exatamente uma vez por
     chamada, inclusive em acerto de cache (achado 16). */
  dados.carregar = function (nome, cb) {
    var promessa = dados._promessas[nome];
    if (!promessa) {
      promessa = injetar(nome);
      /* consumidor próprio da rejeição: sem ele, uma chamada sem cb deixaria
         uma rejeição não tratada no console */
      promessa.catch(function () {});
      dados._promessas[nome] = promessa;
    }
    if (typeof cb !== "function") { return promessa; }
    promessa.then(function (colecao) { cb(null, colecao); },
                  function (erro) { cb(erro); });
    return promessa;
  };

  dados.carregada = function (nome) {
    return Object.prototype.hasOwnProperty.call(dados._promessas, nome);
  };

}(window));
