#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Etapa 03 — vetorizacao das tres camadas tematicas.

Politica (secao 5.1 do design, confirmada pelo adendo): rasterio.features.shapes
com connectivity=4 e mask = arr != nodata, dissolve por classe, SEM sieve e SEM
simplificacao, mantendo EPSG:4326 e arredondando coordenadas a 6 casas (~0,11 m
contra pixel de ~28 m).

O erro de area tem DUAS componentes e as duas sao medidas e registradas:
  ha_vetorizado  — geometria dissolvida, antes do arredondamento (fatal > 2%);
  ha_publicado   — depois do arredondamento (fatal > max(0,1 ha; 0,001%)).

Nao existe saida --geojson nem diretorio dados/geojson/ (decisao 4 do plano).

Saidas: dados/uso_1974.js, dados/uso_2025.js, dados/transicao_1974_2025.js
        e pipeline/saida/vetorizacao.json
Uso:    python3 03_vetorizar.py        (de qualquer diretorio)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import geopandas as gpd
import rasterio
import shapely
from rasterio import features
from shapely.geometry import mapping, shape

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as cfg
from config import PipelineError


# --- funcoes unitarias (cobertas por pipeline/testes/test_vetorizacao.py) ----


def arredondar(geometria, casas: int = cfg.CASAS_COORD):
    """Arredonda todas as coordenadas da geometria para 'casas' decimais."""
    return cfg.arredondar_coords(geometria, casas)


def simplificar(geometria, tolerancia: float):
    """Simplifica so se a tolerancia for positiva; 0 devolve a geometria igual."""
    if not tolerancia:
        return geometria
    return geometria.simplify(tolerancia, preserve_topology=True)


def contar_vertices(geometria) -> int:
    return int(shapely.get_num_coordinates(geometria))


def contar_poligonos(geometria) -> int:
    if geometria.geom_type == "Polygon":
        return 1
    return len(geometria.geoms)


def conferir_erro_vetorizacao(cod, ha_referencia: float, ha_vetorizado: float) -> float:
    """Fatal se a vetorizacao (antes do arredondamento) perder mais de 2%."""
    frac = abs(ha_vetorizado - ha_referencia) / ha_referencia
    if frac > cfg.ERRO_VETORIZACAO_FATAL:
        raise PipelineError(
            "classe %s: erro de vetorização de %.3f%% (%s ha contra %s ha de "
            "referência), acima do limite de %.0f%%; nada foi escrito em dados/"
            % (cod, frac * 100, cfg.num(ha_vetorizado), cfg.num(ha_referencia),
               cfg.ERRO_VETORIZACAO_FATAL * 100))
    return frac


def conferir_erro_arredondamento(cod, ha_referencia: float,
                                 ha_publicado: float) -> float:
    """Fatal acima de max(0,1 ha; 0,001% da classe) — secao 9.1."""
    erro = abs(ha_publicado - ha_referencia)
    limite = max(cfg.TOL_HA_ABS, cfg.TOL_HA_REL * ha_referencia)
    if erro > limite:
        raise PipelineError(
            "classe %s: erro de %s ha após arredondar a %d casas, acima do "
            "limite de %s ha; indicaria arredondamento mais agressivo que o "
            "declarado" % (cod, cfg.num(erro), cfg.CASAS_COORD, cfg.num(limite)))
    return erro


def processar_classe(cod, geometria, ha_referencia: float,
                     tolerancia: float = cfg.TOLERANCIA_SIMPLIFICACAO) -> dict:
    """Mede as duas areas de uma classe e devolve a geometria publicavel."""
    geometria = simplificar(geometria, tolerancia)
    ha_vetorizado = cfg.area_geodesica_ha(geometria)
    frac = conferir_erro_vetorizacao(cod, ha_referencia, ha_vetorizado)
    publicada = arredondar(geometria)
    if not publicada.is_valid:
        raise PipelineError("classe %s: geometria inválida após arredondar a %d "
                            "casas decimais" % (cod, cfg.CASAS_COORD))
    ha_publicado = cfg.area_geodesica_ha(publicada)
    erro_arred = conferir_erro_arredondamento(cod, ha_referencia, ha_publicado)
    return {
        "cod": int(cod),
        "geometria": publicada,
        "haReferencia": round(ha_referencia, 4),
        "haVetorizado": ha_vetorizado,
        "haPublicado": ha_publicado,
        "erroVetorizacaoHa": ha_vetorizado - ha_referencia,
        "erroVetorizacaoPct": (ha_vetorizado - ha_referencia) / ha_referencia * 100,
        "erroArredondamentoHa": ha_publicado - ha_referencia,
        "erroArredondamentoPct": (ha_publicado - ha_referencia) / ha_referencia * 100,
        "fracVetorizacao": frac,
        "erroArredondamentoAbs": erro_arred,
        "poligonos": contar_poligonos(publicada),
        "vertices": contar_vertices(publicada),
    }


def colecao_json(itens: list[dict]) -> str:
    """GeoJSON compacto; cada feicao leva apenas properties.cod (secao 4)."""
    feicoes = [{"type": "Feature",
                "properties": {"cod": int(item["cod"])},
                "geometry": mapping(item["geometria"])}
               for item in itens]
    colecao = {"type": "FeatureCollection", "features": feicoes}
    return json.dumps(colecao, ensure_ascii=False, separators=(",", ":"),
                      allow_nan=False)


# --- etapa ------------------------------------------------------------------


def poligonizar(nome: str) -> tuple[gpd.GeoDataFrame, int]:
    """Devolve (gdf por classe, numero de poligonos brutos)."""
    meta = cfg.RASTERS[nome]
    if not meta["path"].exists():
        raise PipelineError("raster de entrada ausente: %s" % meta["path"])
    with rasterio.open(meta["path"], "r") as src:
        arr = src.read(1)
        transform = src.transform
    nodata = meta["nodata"]
    brutos, codigos = [], []
    for geom, valor in features.shapes(arr, mask=arr != nodata,
                                       transform=transform,
                                       connectivity=cfg.CONECTIVIDADE):
        brutos.append(shape(geom))
        codigos.append(int(valor))
    if not brutos:
        raise PipelineError("%s: nenhum polígono gerado" % nome)
    gdf = gpd.GeoDataFrame({"cod": codigos}, geometry=brutos,
                           crs="EPSG:%d" % cfg.GRADE["epsg"])
    quantidade_bruta = len(gdf)
    if cfg.DISSOLVER_POR_CLASSE:
        gdf = gdf.dissolve(by="cod", as_index=False)
    gdf = gdf.sort_values("cod").reset_index(drop=True)
    if gdf.crs.to_epsg() != cfg.GRADE["epsg"]:
        raise PipelineError("%s: CRS inesperado após a vetorização: %s"
                            % (nome, gdf.crs))
    return gdf, quantidade_bruta


def vetorizar_camada(nome: str, areas: dict) -> dict:
    referencia = {c["cod"]: c["ha"] for c in areas["camadas"][nome]["classes"]}
    gdf, brutos = poligonizar(nome)
    codigos_gdf = sorted(int(c) for c in gdf["cod"])
    if codigos_gdf != sorted(referencia):
        raise PipelineError("%s: classes vetorizadas %s divergem das medidas %s"
                            % (nome, codigos_gdf, sorted(referencia)))
    itens = []
    for _, linha in gdf.iterrows():
        itens.append(processar_classe(int(linha["cod"]), linha.geometry,
                                      referencia[int(linha["cod"])]))
    destino = cfg.escrever_js_dados(nome, colecao_json(itens), "03_vetorizar.py")
    return {
        "camada": nome,
        "arquivo": destino.name,
        "bytes": destino.stat().st_size,
        "poligonosBrutos": brutos,
        "feicoes": len(itens),
        "poligonos": sum(i["poligonos"] for i in itens),
        "vertices": sum(i["vertices"] for i in itens),
        "dissolvidoPorClasse": cfg.DISSOLVER_POR_CLASSE,
        "sievePixels": cfg.SIEVE_PIXELS,
        "toleranciaSimplificacao": cfg.TOLERANCIA_SIMPLIFICACAO,
        "casasCoord": cfg.CASAS_COORD,
        "classes": [{k: (round(v, 6) if isinstance(v, float) else v)
                     for k, v in item.items() if k != "geometria"}
                    for item in itens],
    }


def main() -> int:
    cfg.garantir_diretorios()
    areas = cfg.ler_json(cfg.ARQ_AREAS, "02_areas_referencia.py")
    camadas = []
    for nome in cfg.CAMADAS_TEMATICAS:
        resultado = vetorizar_camada(nome, areas)
        camadas.append(resultado)
        pior_vet = max(abs(c["erroVetorizacaoHa"]) for c in resultado["classes"])
        pior_arr = max(abs(c["erroArredondamentoHa"]) for c in resultado["classes"])
        print("03_vetorizar: %-20s %5d polígonos brutos -> %2d feições, "
              "%6d vértices, %8.1f KB; erro máx. vetorização %.6f ha, "
              "arredondamento %.4f ha"
              % (nome, resultado["poligonosBrutos"], resultado["feicoes"],
                 resultado["vertices"], resultado["bytes"] / 1024.0,
                 pior_vet, pior_arr))
    relatorio = {
        "geradoEm": cfg.hoje(),
        "politica": {
            "dissolverPorClasse": cfg.DISSOLVER_POR_CLASSE,
            "sievePixels": cfg.SIEVE_PIXELS,
            "toleranciaSimplificacao": cfg.TOLERANCIA_SIMPLIFICACAO,
            "conectividade": cfg.CONECTIVIDADE,
            "casasCoord": cfg.CASAS_COORD,
            "saidaGeojson": False,
        },
        "camadas": camadas,
    }
    cfg.escrever_json(cfg.ARQ_VETORIZACAO, relatorio)
    print("03_vetorizar: %s" % cfg.ARQ_VETORIZACAO)
    return 0


if __name__ == "__main__":
    raise SystemExit(cfg.executar(main))
