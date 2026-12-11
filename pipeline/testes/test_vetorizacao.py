# -*- coding: utf-8 -*-
"""Arredondamento, politica de simplificacao e contrato de leitura auxiliar."""

from __future__ import annotations

import geopandas as gpd
import pytest
import shapely
from shapely.geometry import LineString, Point, Polygon, box

import apoio
from apoio import cfg

modulo03 = apoio.carregar_script("03_vetorizar.py")
modulo04 = apoio.carregar_script("04_auxiliares.py")


def escada(passos: int = 12, lado: float = cfg.GRADE["pixel"]) -> Polygon:
    """Poligono com aresta em escada, como a borda de uma grade de pixels."""
    pontos = [(-50.2, -21.6)]
    x, y = pontos[0]
    for _ in range(passos):
        x += lado
        pontos.append((x, y))
        y += lado
        pontos.append((x, y))
    pontos.append((x, y + 4 * lado))
    pontos.append((pontos[0][0], y + 4 * lado))
    return Polygon(pontos)


# --- arredondamento ---------------------------------------------------------


def test_arredondar_e_idempotente():
    geom = escada()
    uma = modulo03.arredondar(geom)
    duas = modulo03.arredondar(uma)
    assert uma.equals_exact(duas, 0.0)


def test_arredondar_desloca_no_maximo_12_cm():
    geom = escada()
    arredondada = modulo03.arredondar(geom)
    antes = shapely.get_coordinates(geom)
    depois = shapely.get_coordinates(arredondada)
    assert antes.shape == depois.shape
    # 1e-6 grau ~ 0,11 m em latitude e ~0,10 m em longitude nesta latitude
    deslocamento_graus = abs(antes - depois).max()
    assert deslocamento_graus <= 0.5e-6 + 1e-12
    assert deslocamento_graus * 111320.0 <= 0.12


def test_arredondar_preserva_validade_na_escada():
    arredondada = modulo03.arredondar(escada())
    assert arredondada.is_valid


def test_arredondar_nao_colapsa_vertice_do_pixel():
    """1e-6 grau contra pixel de 2,7e-4 grau: nenhum vértice se funde."""
    geom = escada()
    arredondada = modulo03.arredondar(geom)
    assert shapely.get_num_coordinates(arredondada) == \
        shapely.get_num_coordinates(geom)


# --- politica de simplificacao ---------------------------------------------


def test_tolerancia_zero_devolve_a_geometria_identica():
    assert cfg.TOLERANCIA_SIMPLIFICACAO == 0.0
    assert cfg.SIEVE_PIXELS == 0
    geom = escada()
    assert modulo03.simplificar(geom, cfg.TOLERANCIA_SIMPLIFICACAO) \
        .equals_exact(geom, 0.0)


def test_processar_classe_com_tolerancia_zero_nao_perde_area():
    geom = box(-50.2, -21.6, -50.19, -21.59)
    ha = cfg.area_geodesica_ha(geom)
    resultado = modulo03.processar_classe(3, geom, ha)
    assert resultado["cod"] == 3
    assert abs(resultado["erroVetorizacaoHa"]) < 1e-6
    assert abs(resultado["erroArredondamentoHa"]) <= cfg.TOL_HA_ABS
    assert resultado["geometria"].is_valid


def test_tolerancia_agressiva_levanta_pipeline_error():
    """Qualquer simplificação que degrade área acima de 2% é barrada."""
    geom = Point(-50.2, -21.6).buffer(0.01, quad_segs=64)
    ha = cfg.area_geodesica_ha(geom)
    assert cfg.area_geodesica_ha(modulo03.simplificar(geom, 0.004)) < ha * 0.98
    with pytest.raises(cfg.PipelineError) as erro:
        modulo03.processar_classe(5, geom, ha, tolerancia=0.004)
    assert "erro de vetorização" in str(erro.value)


def test_erro_de_arredondamento_acima_do_limite_e_fatal():
    with pytest.raises(cfg.PipelineError):
        modulo03.conferir_erro_arredondamento(35, 13547.5787, 13547.4)
    # dentro do limite composto max(0,1 ha; 0,001%)
    assert modulo03.conferir_erro_arredondamento(35, 13547.5787, 13547.6425) \
        == pytest.approx(0.0638, abs=1e-4)


def test_colecao_json_tem_apenas_cod_nas_propriedades():
    geom = box(-50.2, -21.6, -50.19, -21.59)
    texto = modulo03.colecao_json([{"cod": 13, "geometria": geom}])
    assert texto.startswith('{"type":"FeatureCollection"')
    assert '"properties":{"cod":13}' in texto
    assert " " not in texto.split('"coordinates"')[0]


# --- contrato de leitura das fontes auxiliares (secao 6.0) ------------------


def test_fontes_aux_usam_caminhos_derivados_de_dados():
    assert set(cfg.FONTES_AUX) == {"drenagem", "rodovias", "limite_municipal"}
    for nome, fonte in cfg.FONTES_AUX.items():
        assert str(fonte["path"]).startswith(str(cfg.DADOS)), nome
        assert fonte["crs_origem"] in (4326, 4674)


def test_gpkg_multicamada_sem_layer_levanta_pipeline_error(tmp_path):
    caminho = tmp_path / "duas_camadas.gpkg"
    gpd.GeoDataFrame({"a": [1]}, geometry=[box(0, 0, 1, 1)], crs="EPSG:4674") \
        .to_file(caminho, layer="poligonos", driver="GPKG")
    gpd.GeoDataFrame({"a": [1]}, geometry=[LineString([(0, 0), (1, 1)])],
                     crs="EPSG:4674").to_file(caminho, layer="linhas",
                                              driver="GPKG")
    with pytest.raises(cfg.PipelineError) as erro:
        modulo04.conferir_layer(caminho, None)
    assert "2 camadas" in str(erro.value)


def test_layer_inexistente_levanta_pipeline_error(tmp_path):
    caminho = tmp_path / "uma_camada.gpkg"
    gpd.GeoDataFrame({"a": [1]}, geometry=[box(0, 0, 1, 1)], crs="EPSG:4674") \
        .to_file(caminho, layer="linhas", driver="GPKG")
    assert modulo04.conferir_layer(caminho, "linhas") == ["linhas"]
    with pytest.raises(cfg.PipelineError) as erro:
        modulo04.conferir_layer(caminho, "drenagem")
    assert "ausente" in str(erro.value)


def test_crs_divergente_levanta_pipeline_error():
    import pyproj

    modulo04.conferir_crs("drenagem", pyproj.CRS.from_epsg(4674), 4674)
    with pytest.raises(cfg.PipelineError) as erro:
        modulo04.conferir_crs("drenagem", pyproj.CRS.from_epsg(31982), 4674)
    assert "CRS lido" in str(erro.value)
    with pytest.raises(cfg.PipelineError):
        modulo04.conferir_crs("drenagem", None, 4674)


def test_bbox_da_fonte_sai_no_crs_declarado():
    bbox = modulo04.bbox_no_crs_da_fonte(4674)
    assert bbox[0] < cfg.EXTENSAO_4326[0]        # com folga
    assert bbox[2] > cfg.EXTENSAO_4326[2]
    assert -51 < bbox[0] < -50                   # ainda em graus
    projetado = modulo04.bbox_no_crs_da_fonte(32722)
    assert projetado[0] > 1000                   # metros, nao graus


def test_ordem_strahler_nunca_e_nula():
    assert modulo04.ordem_strahler(None) == 1
    assert modulo04.ordem_strahler(float("nan")) == 1
    assert modulo04.ordem_strahler("") == 1
    assert modulo04.ordem_strahler(0) == 1
    assert modulo04.ordem_strahler(3) == 3
    assert modulo04.ordem_strahler(3.0) == 3
    assert modulo04.ordem_strahler(99) == cfg.ORDEM_STRAHLER_MAX


def test_atributos_das_auxiliares():
    assert modulo04.atributos_drenagem({"noriocomp": None,
                                        "nustrahler": None}) == \
        {"nome": "", "ordem": 1}
    assert modulo04.atributos_drenagem({"noriocomp": " Rio Aguapeí ",
                                        "nustrahler": 4}) == \
        {"nome": "Rio Aguapeí", "ordem": 4}
    rodovia = modulo04.atributos_rodovias({"nm_sigla": cfg.RODOVIA_SEM_TOPONIMIA,
                                           "cd_classe": "Rodovia",
                                           "cd_tipo_pa": "Pavimentada"})
    assert rodovia == {"sigla": "", "classe": "Rodovia", "pav": "Pavimentada"}
    assert modulo04.atributos_limite({"NM_MUN": "Alto Alegre"}) == {}
