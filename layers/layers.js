ol.proj.proj4.register(proj4);
//ol.proj.get("EPSG:4326").setExtent([-50.391663, -21.710796, -49.919903, -21.527601]);
var wms_layers = [];

var lyr_CartaTopogrficaIBGE1974_0 = new ol.layer.Tile({
                            source: new ol.source.TileWMS(({
                              url: "http://bdgex.eb.mil.br/mapcache",
                              attributions: ' ',
                              params: {
                                "LAYERS": "ctm50",
                                "TILED": "true",
                                "VERSION": "1.1.1"},
                            })),
                            title: 'Carta Topográfica IBGE - 1974',
                            popuplayertitle: 'Carta Topográfica IBGE - 1974',
                            type: 'base',
                            opacity: 1.000000,
                            
                            
                          });
              wms_layers.push([lyr_CartaTopogrficaIBGE1974_0, 0]);
var lyr_UsoeOcupao1974_1 = new ol.layer.Image({
        opacity: 1,
        
    title: 'Uso e Ocupação - 1974<br />\
    <img src="styles/legend/UsoeOcupao1974_1_0.png" /> 1 - Café<br />\
    <img src="styles/legend/UsoeOcupao1974_1_1.png" /> 2  -Cultivos Temporários (Arroz, Feijão)<br />\
    <img src="styles/legend/UsoeOcupao1974_1_2.png" /> 3 - Pastagem<br />\
    <img src="styles/legend/UsoeOcupao1974_1_3.png" /> 4 - Vegetação<br />' ,
        
        
        source: new ol.source.ImageStatic({
            url: "./layers/UsoeOcupao1974_1.png",
            attributions: ' ',
            projection: 'EPSG:4326',
            alwaysInRange: true,
            imageExtent: [-50.305746, -21.701860, -50.060775, -21.527227]
        })
    });
var lyr_UsoeOcupao2025_2 = new ol.layer.Image({
        opacity: 1,
        
    title: 'Uso e Ocupação - 2025<br />\
    <img src="styles/legend/UsoeOcupao2025_2_0.png" /> Pastagens<br />\
    <img src="styles/legend/UsoeOcupao2025_2_1.png" /> Vegetação<br />\
    <img src="styles/legend/UsoeOcupao2025_2_2.png" /> Cana-de-Açucar<br />' ,
        
        
        source: new ol.source.ImageStatic({
            url: "./layers/UsoeOcupao2025_2.png",
            attributions: ' ',
            projection: 'EPSG:4326',
            alwaysInRange: true,
            imageExtent: [-50.305746, -21.701860, -50.060775, -21.527227]
        })
    });
var lyr_ConversesdeUsos1974_2025_3 = new ol.layer.Image({
        opacity: 1,
        
    title: 'Conversões de Usos 1974_2025<br />\
    <img src="styles/legend/ConversesdeUsos1974_2025_3_0.png" /> CULTIVOS AGRICOLAS -> VEGETACAO<br />\
    <img src="styles/legend/ConversesdeUsos1974_2025_3_1.png" /> CULTIVOS AGRICOLAS -> CANA-DE-ACUCAR<br />\
    <img src="styles/legend/ConversesdeUsos1974_2025_3_2.png" /> PASTAGEM -> VEGETACAO<br />\
    <img src="styles/legend/ConversesdeUsos1974_2025_3_3.png" /> PASTAGEM -> CANA-DE-ACUCAR<br />\
    <img src="styles/legend/ConversesdeUsos1974_2025_3_4.png" /> VEGETACAO -> VEGETACAO<br />\
    <img src="styles/legend/ConversesdeUsos1974_2025_3_5.png" /> VEGETACAO -> CANA-DE-ACUCAR<br />\
    <img src="styles/legend/ConversesdeUsos1974_2025_3_6.png" /> SOLO EXPOSTO -> VEGETACAO<br />\
    <img src="styles/legend/ConversesdeUsos1974_2025_3_7.png" /> SOLO EXPOSTO -> CANA-DE-ACUCAR<br />' ,
        
        
        source: new ol.source.ImageStatic({
            url: "./layers/ConversesdeUsos1974_2025_3.png",
            attributions: ' ',
            projection: 'EPSG:4326',
            alwaysInRange: true,
            imageExtent: [-50.305746, -21.701860, -50.060775, -21.527227]
        })
    });

        var lyr_GoogleLabels_4 = new ol.layer.Tile({
            'title': 'Google Labels',
            'opacity': 1.000000,
            
            
            source: new ol.source.XYZ({
            attributions: '<a href="https://www.google.at/permissions/geoguidelines/attr-guide.html">Map data ©2015 Google</a>',
                url: 'https://mt1.google.com/vt/lyrs=h&x={x}&y={y}&z={z}'
            })
        });

lyr_CartaTopogrficaIBGE1974_0.setVisible(true);lyr_UsoeOcupao1974_1.setVisible(true);lyr_UsoeOcupao2025_2.setVisible(true);lyr_ConversesdeUsos1974_2025_3.setVisible(true);lyr_GoogleLabels_4.setVisible(true);
var layersList = [lyr_CartaTopogrficaIBGE1974_0,lyr_UsoeOcupao1974_1,lyr_UsoeOcupao2025_2,lyr_ConversesdeUsos1974_2025_3,lyr_GoogleLabels_4];
