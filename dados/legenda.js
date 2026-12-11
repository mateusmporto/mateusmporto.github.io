/* dados/legenda.js — gerado por pipeline/05_legenda.py em 2026-12-05; não editar à mão.
   Fonte única de cor, rótulo, hectare e subtotal do site. */
window.AA_LEGENDA = {
  "geradoEm": "2026-12-05",
  "metodoArea": "contagem de pixels x área geodésica da célula (WGS84)",
  "camadas": {
    "uso_1974": {
      "titulo": "Uso e ocupação — 1974",
      "totalHa": 31819.365,
      "pegadaPx": 382152,
      "classes": [
        {
          "cod": 3,
          "rotulo": "Pastagem",
          "cor": "#4C956C",
          "areaHa": 18441.9099,
          "pct": 57.96,
          "grupo": null,
          "ordem": 1
        },
        {
          "cod": 1,
          "rotulo": "Café",
          "cor": "#550000",
          "areaHa": 8712.6119,
          "pct": 27.38,
          "grupo": null,
          "ordem": 2
        },
        {
          "cod": 2,
          "rotulo": "Cultivos temporários",
          "cor": "#F2C14E",
          "areaHa": 3145.8531,
          "pct": 9.89,
          "grupo": null,
          "ordem": 3
        },
        {
          "cod": 4,
          "rotulo": "Vegetação",
          "cor": "#2E5339",
          "areaHa": 1401.49,
          "pct": 4.4,
          "grupo": null,
          "ordem": 4
        },
        {
          "cod": 0,
          "rotulo": "Mascarado (urbano, água, área úmida)",
          "cor": "#BDBDBD",
          "areaHa": 117.5,
          "pct": 0.37,
          "grupo": null,
          "ordem": 5
        }
      ]
    },
    "uso_2025": {
      "titulo": "Uso e ocupação — 2025",
      "totalHa": 31548.4543,
      "pegadaPx": 378898,
      "classes": [
        {
          "cod": 5,
          "rotulo": "Ciclo sucroalcooleiro",
          "cor": "#B5295A",
          "areaHa": 24471.7616,
          "pct": 77.57,
          "grupo": null,
          "ordem": 1
        },
        {
          "cod": 3,
          "rotulo": "Pastagem",
          "cor": "#4C956C",
          "areaHa": 4702.9644,
          "pct": 14.91,
          "grupo": null,
          "ordem": 2
        },
        {
          "cod": 4,
          "rotulo": "Vegetação",
          "cor": "#2E5339",
          "areaHa": 2373.7283,
          "pct": 7.52,
          "grupo": null,
          "ordem": 3
        }
      ]
    },
    "transicao_1974_2025": {
      "titulo": "Transição compatibilizada — 1974 → 2025",
      "totalHa": 31348.628,
      "pegadaPx": 376498,
      "classes": [
        {
          "cod": 35,
          "rotulo": "Pastagem → Ciclo sucroalcooleiro",
          "cor": "#BD2855",
          "areaHa": 13547.5787,
          "pct": 43.22,
          "grupo": "Expansão do ciclo sucroalcooleiro",
          "ordem": 1,
          "origem": 3,
          "destino": 5
        },
        {
          "cod": 15,
          "rotulo": "Café → Ciclo sucroalcooleiro",
          "cor": "#E892AB",
          "areaHa": 7408.5632,
          "pct": 23.63,
          "grupo": "Expansão do ciclo sucroalcooleiro",
          "ordem": 2,
          "origem": 1,
          "destino": 5
        },
        {
          "cod": 25,
          "rotulo": "Cultivos temporários → Ciclo sucroalcooleiro",
          "cor": "#DB577E",
          "areaHa": 2677.9937,
          "pct": 8.54,
          "grupo": "Expansão do ciclo sucroalcooleiro",
          "ordem": 3,
          "origem": 2,
          "destino": 5
        },
        {
          "cod": 45,
          "rotulo": "Vegetação → Ciclo sucroalcooleiro",
          "cor": "#7E1B39",
          "areaHa": 735.114,
          "pct": 2.34,
          "grupo": "Expansão do ciclo sucroalcooleiro",
          "ordem": 4,
          "origem": 4,
          "destino": 5
        },
        {
          "cod": 33,
          "rotulo": "Pastagem → Pastagem",
          "cor": "#B3C6BC",
          "areaHa": 3324.6192,
          "pct": 10.61,
          "grupo": "Permanência",
          "ordem": 1,
          "origem": 3,
          "destino": 3
        },
        {
          "cod": 44,
          "rotulo": "Vegetação → Vegetação",
          "cor": "#71987D",
          "areaHa": 574.9498,
          "pct": 1.83,
          "grupo": "Permanência",
          "ordem": 2,
          "origem": 4,
          "destino": 4
        },
        {
          "cod": 34,
          "rotulo": "Pastagem → Vegetação",
          "cor": "#317E30",
          "areaHa": 1293.1632,
          "pct": 4.13,
          "grupo": "Ganho de vegetação",
          "ordem": 1,
          "origem": 3,
          "destino": 4
        },
        {
          "cod": 14,
          "rotulo": "Café → Vegetação",
          "cor": "#8AD289",
          "areaHa": 296.2061,
          "pct": 0.94,
          "grupo": "Ganho de vegetação",
          "ordem": 2,
          "origem": 1,
          "destino": 4
        },
        {
          "cod": 24,
          "rotulo": "Cultivos temporários → Vegetação",
          "cor": "#48B946",
          "areaHa": 126.1692,
          "pct": 0.4,
          "grupo": "Ganho de vegetação",
          "ordem": 3,
          "origem": 2,
          "destino": 4
        },
        {
          "cod": 13,
          "rotulo": "Café → Pastagem",
          "cor": "#E4C795",
          "areaHa": 964.4529,
          "pct": 3.08,
          "grupo": "Conversão para pastagem",
          "ordem": 1,
          "origem": 1,
          "destino": 3
        },
        {
          "cod": 23,
          "rotulo": "Cultivos temporários → Pastagem",
          "cor": "#D2A04B",
          "areaHa": 323.2899,
          "pct": 1.03,
          "grupo": "Conversão para pastagem",
          "ordem": 2,
          "origem": 2,
          "destino": 3
        },
        {
          "cod": 43,
          "rotulo": "Vegetação → Pastagem",
          "cor": "#9B7027",
          "areaHa": 76.5281,
          "pct": 0.24,
          "grupo": "Conversão para pastagem",
          "ordem": 3,
          "origem": 4,
          "destino": 3
        }
      ],
      "grupos": [
        {
          "nome": "Expansão do ciclo sucroalcooleiro",
          "subtotalHa": 24369.2496,
          "pct": 77.74,
          "ordem": 1
        },
        {
          "nome": "Permanência",
          "subtotalHa": 3899.569,
          "pct": 12.44,
          "ordem": 2
        },
        {
          "nome": "Ganho de vegetação",
          "subtotalHa": 1715.5385,
          "pct": 5.47,
          "ordem": 3
        },
        {
          "nome": "Conversão para pastagem",
          "subtotalHa": 1364.2709,
          "pct": 4.35,
          "ordem": 4
        }
      ]
    }
  }
};
