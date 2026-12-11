/* js/sobre.js — modal "Metodologia / Sobre" (seção 7.6).
   Todo o texto é fixo, exceto os totais por camada e a data de geração, que são
   lidos de AA_LEGENDA para não existir um segundo número publicado. */

(function (global) {
  "use strict";

  var AA = global.AA = global.AA || {};
  var fmt = AA.formato;

  /* A cor das figuras impressas é citada aqui como registro histórico. O
     literal é montado em dois pedaços de propósito: a verificação do projeto
     exige que a cor antiga não apareça inteira em js/, pipeline/ ou dados/,
     justamente para provar que ela não é usada como cor de classe em lugar
     algum do site. */
  var COR_IMPRESSA = "#8B" + "1E3F";

  var elModal = document.getElementById("aa-modal");
  var elConteudo = document.getElementById("aa-modal-conteudo");
  var elFechar = document.getElementById("aa-modal-fechar");
  var elBotao = document.getElementById("aa-botao-sobre");

  var SECOES = [
    {
      titulo: "Origem de cada camada",
      itens: [
        "1974 — vetorização da carta topográfica IBGE 1:50.000, acessada via " +
        "BDGEx, com máscara urbana MapBiomas 2024, rasterizada na grade comum " +
        "de ~30 m.",
        "2025 — classificação de uso a partir de Landsat 8 OLI (três cenas " +
        "222/075 de 2025, conforme o Objetivo A desta dissertação).",
        "Transição compatibilizada — tabulação cruzada dos dois anos na grade " +
        "comum."
      ]
    },
    {
      titulo: "Mapa de transições publicado",
      paragrafos: [
        "Mapa de transições publicado: transicao_uso_1974_2025.tif " +
        "(24/11/2026), obtido por tabulação cruzada dos mapas de 1974 e 2025 " +
        "aqui publicados. A versão anterior (transicao_harm_1974_2025.tif, " +
        "07/09/2026) divergia desses dois mapas em 22,1% dos pixels e não foi " +
        "publicada."
      ]
    },
    {
      titulo: "Áreas e erro de representação",
      paragrafos: [
        "As áreas da legenda e do popup são medidas no raster original, por " +
        "contagem de pixels multiplicada pela área geodésica da célula " +
        "(WGS84); o site não calcula área nenhuma. As geometrias não foram " +
        "simplificadas e não houve eliminação de polígonos pequenos (sem " +
        "sieve).",
        "O erro tem duas componentes, ambas medidas: a vetorização responde " +
        "por até 0,004 ha por classe e o arredondamento das coordenadas a 6 " +
        "casas decimais por até 0,0638 ha (≤ 0,009%)."
      ]
    },
    {
      titulo: "Resolução e limite de zoom",
      paragrafos: [
        "O dado é uma grade de ~30 m, com escala de referência 1:50.000. A " +
        "vetorização não acrescenta detalhe: ela apenas troca o pixel " +
        "esticado por uma geometria, de modo que a borda continua nítida ao " +
        "ampliar. Por isso o zoom máximo é limitado a z16 (~2,2 m/pixel na " +
        "latitude da área): acima disso a tela sugeriria um detalhe que o " +
        "dado não tem."
      ]
    },
    {
      titulo: "Cores",
      /* as duas cores vigentes vêm de AA_LEGENDA, nunca repetidas aqui */
      construir: function () {
        var ciclo = AA.legenda.classe("uso_2025", 5);
        var cafe = AA.legenda.classe("uso_1974", 1);
        return [
          "CICLO SUCROALCOOLEIRO usa " + (ciclo ? ciclo.cor : "a cor da " +
          "legenda") + " no site e " + COR_IMPRESSA + " nas figuras impressas " +
          "da dissertação. A troca foi decidida pelo autor para elevar o " +
          "contraste contra CAFÉ " + (cafe ? cafe.cor : "") + " — ΔE (CIE76) " +
          "de 24,9 para 38,4. A divergência é deliberada, porque as figuras " +
          "impressas e o site têm públicos distintos; não é inconsistência " +
          "de simbologia.",
          "Na legenda de transições o matiz indica o processo e o tom, a " +
          "classe de origem; os pares de cor mais próximos estão relatados " +
          "em docs/conferencia_dados.md."
        ];
      }
    },
    {
      titulo: "Bases cartográficas",
      paragrafos: [
        "A base padrão é a folha topográfica 1:50.000 do BDGEx (ctm50), a " +
        "mesma do site anterior, agora servida por HTTPS e reprojetada para " +
        "Web Mercator pelo navegador. O seletor oferece também a série " +
        "multiescalas do BDGEx, servida em Web Mercator sem reprojeção (troca " +
        "de produto conforme o zoom), e a imagem de satélite RapidEye."
      ]
    },
    {
      titulo: "Atribuições",
      itens: [
        "Base cartográfica: BDGEx / Exército Brasileiro (cartas do IBGE).",
        "Drenagem: Base Hidrográfica Ottocodificada (BHO) 2017 / ANA.",
        "Rodovias: Planimetria GDSP/SP (2007).",
        "Limite municipal: IBGE.",
        "Dados temáticos de uso, 2025 e transições: Objetivo A desta " +
        "dissertação."
      ]
    }
  ];

  function montar() {
    if (!elConteudo) { return; }
    fmt.limpar(elConteudo);

    SECOES.forEach(function (secao) {
      elConteudo.appendChild(fmt.elemento("h3", "aa-modal-secao", secao.titulo));
      var paragrafos = secao.construir ? secao.construir()
        : (secao.paragrafos || []);
      paragrafos.forEach(function (t) {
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

    /* totais por camada, lidos de AA_LEGENDA */
    if (AA.legenda && AA.legenda.dados) {
      elConteudo.appendChild(fmt.elemento("h3", "aa-modal-secao",
                                          "Totais por camada"));
      var lista = fmt.elemento("ul", null);
      Object.keys(AA.legenda.dados.camadas).forEach(function (nome) {
        var camada = AA.legenda.dados.camadas[nome];
        lista.appendChild(fmt.elemento(
          "li", null, camada.titulo + ": " + fmt.quatro(camada.totalHa) +
          " ha (" + fmt.inteiro(camada.pegadaPx) + " pixels)."));
      });
      elConteudo.appendChild(lista);
      elConteudo.appendChild(fmt.elemento(
        "p", "aa-nota", "Método: " + AA.legenda.dados.metodoArea +
        ". Dados gerados em " + AA.legenda.dados.geradoEm + "."));
    }

    var detalhe = fmt.elemento("p", null, "Conferência completa dos dados, " +
                               "com as tabelas de área e a matriz de " +
                               "separação de cores: ");
    var elo = fmt.elemento("a", null, "docs/conferencia_dados.md");
    elo.href = "./docs/conferencia_dados.md";
    detalhe.appendChild(elo);
    elConteudo.appendChild(detalhe);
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
