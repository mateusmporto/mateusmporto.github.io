# -*- coding: utf-8 -*-
"""Area geodesica da celula e matriz CONFERENCIAS (com CSV sintetico)."""

from __future__ import annotations

import numpy as np
import pytest
import rasterio
from rasterio.transform import from_origin

import apoio
from apoio import cfg

modulo02 = apoio.carregar_script("02_areas_referencia.py")

LAT_AOI = -21.6145437
LON_AOI = -50.1832605


def transform_sintetico(linhas: int = 3):
    """Grade sintetica de 3x3 celulas, no pixel e na latitude da AOI."""
    px = cfg.GRADE["pixel"]
    topo = LAT_AOI + (linhas / 2.0) * px
    return from_origin(LON_AOI, topo, px, px)


# --- area da celula ---------------------------------------------------------


def test_celula_geodesica_no_centro():
    areas = cfg.areas_celula_por_linha(transform_sintetico(), 3)
    assert abs(areas[1] - 832.63) < 0.01


def test_celula_diminui_para_o_sul():
    areas = cfg.areas_celula_por_linha(transform_sintetico(), 3)
    assert areas[0] > areas[1] > areas[2]
    assert abs(areas[0] - areas[2]) < 0.01


def test_celula_do_raster_real_bate_com_o_design():
    with rasterio.open(cfg.RASTERS["uso_1974"]["path"], "r") as src:
        transform = src.transform
    altura = cfg.GRADE["altura"]
    primeira = cfg.area_celula_m2(transform, 0)
    centro = cfg.area_celula_m2(transform, altura // 2)
    ultima = cfg.area_celula_m2(transform, altura - 1)
    assert abs(primeira - 833.1148) < 0.0001
    assert abs(centro - 832.6246) < 0.0001
    assert abs(ultima - 832.1341) < 0.0001
    assert primeira > centro > ultima


def test_ha_de_mascara_usa_a_area_da_linha():
    areas = np.array([100.0, 200.0, 300.0])
    mascara = np.array([[True, False], [True, True], [False, False]])
    # 1 px x 100 + 2 px x 200 = 500 m2
    assert cfg.ha_de_mascara(mascara, areas) == pytest.approx(500.0 / 10000.0)


# --- matriz CONFERENCIAS ----------------------------------------------------

HA = {
    ("uso_1974", 1): 8712.6119,
    ("uso_1974", 2): 3145.8531,
    ("uso_1974", 3): 18441.9099,
    ("uso_1974", 4): 1401.4900,
    ("uso_2025", 3): 4702.9644,
    ("uso_2025", 4): 2373.7283,
    ("uso_2025", 5): 24471.7616,
}
HA_PEGADA74 = {3: 4690.2225, 4: 2290.5715, 5: 24373.1635}
HA_TRANSICAO = {13: 964.4529, 14: 296.2061, 15: 7408.5632, 23: 323.2899,
                24: 126.1692, 25: 2677.9937, 33: 3324.6192, 34: 1293.1632,
                35: 13547.5787, 43: 76.5281, 44: 574.9498, 45: 735.1140}


def dados_sinteticos():
    """Medidas e CSVs que fecham exatamente, para depois serem perturbados."""
    medidas = {
        "uso_1974": {"classes": [{"cod": c, "px": 1, "ha": HA[("uso_1974", c)]}
                                 for c in (1, 2, 3, 4)]},
        "uso_2025": {"classes": [{"cod": c, "px": 1, "ha": HA[("uso_2025", c)]}
                                 for c in (3, 4, 5)]},
        "transicao_1974_2025": {
            "classes": [{"cod": c, "px": 1, "ha": HA_TRANSICAO[c]}
                        for c in cfg.CODIGOS_TRANSICAO]},
    }
    pegada_1974 = {c: {"px": 1, "ha": HA_PEGADA74[c]} for c in (3, 4, 5)}
    csvs = {
        ("area_uso_1974_1985_2025.csv", "1974"):
            {c: HA[("uso_1974", c)] for c in (1, 2, 3, 4)},
        ("area_uso_por_ano.csv", "2025"):
            {c: HA[("uso_2025", c)] for c in (3, 4, 5)},
        ("area_uso_1974_1985_2025.csv", "2025"): dict(HA_PEGADA74),
        ("transicoes_uso_1974_area.csv", "1974-2025"): dict(HA_TRANSICAO),
    }
    return medidas, pegada_1974, csvs


def test_conferencias_sem_divergencia():
    medidas, pegada, csvs = dados_sinteticos()
    resultados, avisos = modulo02.conferir(medidas, pegada, csvs)
    assert len(resultados) == len(cfg.CONFERENCIAS)
    assert avisos == []
    assert all(linha["situacao"] == "ok" for res in resultados
               for linha in res["classes"])


def test_conferencias_um_porcento_so_avisa():
    medidas, pegada, csvs = dados_sinteticos()
    chave = ("area_uso_1974_1985_2025.csv", "1974")
    csvs[chave][3] = HA[("uso_1974", 3)] * 0.99      # 1% de divergencia
    resultados, avisos = modulo02.conferir(medidas, pegada, csvs)
    assert len(avisos) == 1
    assert "classe 3" in avisos[0]
    situacoes = {linha["cod"]: linha["situacao"]
                 for linha in resultados[0]["classes"]}
    assert situacoes[3] == "aviso"
    assert situacoes[1] == situacoes[2] == situacoes[4] == "ok"


def test_conferencias_seis_porcento_e_fatal():
    medidas, pegada, csvs = dados_sinteticos()
    chave = ("area_uso_por_ano.csv", "2025")
    csvs[chave][5] = HA[("uso_2025", 5)] * 0.94      # 6% de divergencia
    with pytest.raises(cfg.PipelineError) as erro:
        modulo02.conferir(medidas, pegada, csvs)
    assert "conferência fatal" in str(erro.value)


def test_conferencias_classe_ausente_no_csv_e_fatal():
    medidas, pegada, csvs = dados_sinteticos()
    del csvs[("transicoes_uso_1974_area.csv", "1974-2025")][35]
    with pytest.raises(cfg.PipelineError):
        modulo02.conferir(medidas, pegada, csvs)


def test_codigos_transicao_nao_incluem_a_linha_zero():
    """Achado 5: 'todos' nao existe; a linha 0/SEM DADO fica fora da matriz."""
    linha = [c for c in cfg.CONFERENCIAS if c[0] == "transicao_1974_2025"][0]
    assert linha[4] == cfg.CODIGOS_TRANSICAO
    assert linha[4] == [13, 14, 15, 23, 24, 25, 33, 34, 35, 43, 44, 45]
    assert 0 not in linha[4]
    assert not any(classe == "todos" for _, _, _, _, classe, _ in cfg.CONFERENCIAS)


# --- assercoes de MASCARADO -------------------------------------------------


def arrays_sinteticos():
    arr74 = np.array([[0, 1, 255], [1, 1, 255]], dtype="uint8")
    arr25 = np.array([[3, 255, 255], [3, 3, 255]], dtype="uint8")
    arrt = np.array([[0, 0, 0], [13, 13, 0]], dtype="uint8")
    areas = np.array([1000.0, 1000.0])
    return arr74, arr25, arrt, areas


def test_mascarado_nunca_e_fatal():
    arr74, arr25, arrt, areas = arrays_sinteticos()
    csvs = {
        ("area_uso_1974_1985_2025.csv", "1974"): {"MASCARADO": 999999.0},
        ("area_uso_por_ano.csv", "2025"): {"MASCARADO": 0.0001},
        ("area_uso_1974_1985_2025.csv", "2025"): {"MASCARADO": -5.0},
        ("transicoes_uso_1974_area.csv", "1974-2025"): {0: 123456.0},
    }
    saida, avisos = modulo02.assercoes_mascarado(arr74, arr25, arrt, areas, csvs)
    chaves = {item["chave"] for item in saida}
    assert chaves == {"cod0", "nodata_total", "nodata_na_pegada_1974",
                      "cod0_transicao", "nodata_transicao"}
    assert len(avisos) == 4            # as quatro assertivas divergiram
    assert all(item["situacao"] in ("aviso", "informativo") for item in saida)


def test_mascarado_mede_as_semanticas_declaradas():
    arr74, arr25, arrt, areas = arrays_sinteticos()
    csvs = {
        ("area_uso_1974_1985_2025.csv", "1974"): {"MASCARADO": 0.1},
        ("area_uso_por_ano.csv", "2025"): {"MASCARADO": 0.3},
        ("area_uso_1974_1985_2025.csv", "2025"): {"MASCARADO": 0.1},
        ("transicoes_uso_1974_area.csv", "1974-2025"): {0: 0.2},
    }
    saida, _ = modulo02.assercoes_mascarado(arr74, arr25, arrt, areas, csvs)
    por_chave = {item["chave"]: item for item in saida}
    assert por_chave["cod0"]["px"] == 1                     # um pixel 0 em 1974
    assert por_chave["nodata_total"]["px"] == 3             # tres 255 em 2025
    assert por_chave["nodata_na_pegada_1974"]["px"] == 1    # 255 dentro de 1974
    assert por_chave["cod0_transicao"]["px"] == 2           # uniao das duas
    assert por_chave["nodata_transicao"]["px"] == 4         # NoData 0 do raster
    assert por_chave["nodata_transicao"]["haCsv"] is None


def test_mascarado_esperado_do_design():
    assert cfg.MASCARADO_ESPERADO == {
        "cod0": 117.5000,
        "nodata_total": 17495.8262,
        "nodata_na_pegada_1974": 465.4074,
        "cod0_transicao": 470.7369,
    }
