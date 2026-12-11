#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Etapa 04 — camadas auxiliares (drenagem, rodovias e limite municipal).

Contrato de leitura ordenado da secao 6.0, obrigatorio por fonte:

  1. bbox = extensao do raster REPROJETADA para o CRS da fonte, com folga
     (o bbox do pyogrio e interpretado no CRS do arquivo);
  2. gpd.read_file(path, layer=<explicito>, bbox=<no CRS da fonte>);
  3. .to_crs(4326);
  4. gpd.clip contra a extensao do raster, ja em 4326;
  5. selecao de atributos -> 6 casas decimais -> dados/<nome>.js.

Aborta se o layer declarado nao existir no arquivo ou se o CRS lido divergir de
crs_origem: nos dois casos o driver devolveria camada errada ou vazia em
silencio. Arquivo ausente ou recorte vazio apenas avisam e pulam a camada.

O nome do arquivo gerado e a CHAVE de FONTES_AUX, portanto a camada do limite
sai como dados/limite_municipal.js (achado 4).

Saidas: dados/drenagem.js, dados/rodovias.js, dados/limite_municipal.js
        e pipeline/saida/auxiliares.json
Uso:    python3 04_auxiliares.py        (de qualquer diretorio)
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

import geopandas as gpd
import pandas as pd
import pyogrio
import shapely
from shapely.geometry import box, mapping

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as cfg
from config import PipelineError


# --- funcoes unitarias (cobertas por pipeline/testes/test_vetorizacao.py) ----


def conferir_layer(path: Path, layer) -> list[str]:
    """Lista as camadas do arquivo e aborta se o layer declarado nao existir."""
    try:
        disponiveis = [str(linha[0]) for linha in pyogrio.list_layers(path)]
    except Exception as erro:              # noqa: BLE001 - driver sem leitura
        raise PipelineError("fonte auxiliar ilegível: %s (%s)" % (path, erro))
    if layer is not None and layer not in disponiveis:
        raise PipelineError(
            "layer %r ausente em %s (disponíveis: %s); sem layer explícito o "
            "driver devolveria a camada errada"
            % (layer, path.name, ", ".join(disponiveis)))
    if layer is None and len(disponiveis) > 1:
        raise PipelineError(
            "%s tem %d camadas (%s) e FONTES_AUX não declara layer"
            % (path.name, len(disponiveis), ", ".join(disponiveis)))
    return disponiveis


def conferir_crs(nome: str, lido, esperado: int) -> None:
    codigo = lido.to_epsg() if lido is not None else None
    if codigo != esperado:
        raise PipelineError(
            "%s: CRS lido EPSG:%s divergiu do declarado EPSG:%d em FONTES_AUX; "
            "bbox no CRS errado devolve 0 feições silenciosamente"
            % (nome, codigo, esperado))


def bbox_no_crs_da_fonte(crs_origem: int) -> tuple:
    """Extensao do raster reprojetada para o CRS da fonte, com folga."""
    caixa = gpd.GeoSeries([box(*cfg.EXTENSAO_4326)],
                          crs="EPSG:%d" % cfg.GRADE["epsg"])
    alvo = caixa.to_crs("EPSG:%d" % crs_origem)
    folga = (cfg.FOLGA_BBOX_GRAUS if alvo.crs.is_geographic
             else cfg.FOLGA_BBOX_METROS)
    x0, y0, x1, y1 = alvo.total_bounds
    return (x0 - folga, y0 - folga, x1 + folga, y1 + folga)


def ordem_strahler(valor) -> int:
    """Inteiro em 1..6, com 1 como padrao para nulo (achado 14)."""
    if valor is None or (isinstance(valor, float) and pd.isna(valor)):
        return cfg.ORDEM_STRAHLER_MIN
    try:
        inteiro = int(float(valor))
    except (TypeError, ValueError):
        return cfg.ORDEM_STRAHLER_MIN
    return max(cfg.ORDEM_STRAHLER_MIN, min(cfg.ORDEM_STRAHLER_MAX, inteiro))


def texto(valor) -> str:
    """String limpa; vazia quando nulo (achado 14)."""
    if valor is None or (isinstance(valor, float) and pd.isna(valor)):
        return ""
    return str(valor).strip()


def atributos_drenagem(linha) -> dict:
    return {"nome": texto(linha.get("noriocomp")),
            "ordem": ordem_strahler(linha.get("nustrahler"))}


def atributos_rodovias(linha) -> dict:
    sigla = texto(linha.get("nm_sigla"))
    if sigla == cfg.RODOVIA_SEM_TOPONIMIA:
        sigla = ""
    return {"sigla": sigla,
            "classe": texto(linha.get("cd_classe")),
            "pav": texto(linha.get("cd_tipo_pa"))}


def atributos_limite(linha) -> dict:       # noqa: ARG001 - sem atributos
    return {}


SELETORES = {
    "drenagem": atributos_drenagem,
    "rodovias": atributos_rodovias,
    "limite_municipal": atributos_limite,
}


def colecao_json(registros: list[dict]) -> str:
    feicoes = [{"type": "Feature",
                "properties": reg["props"],
                "geometry": mapping(reg["geom"])} for reg in registros]
    return json.dumps({"type": "FeatureCollection", "features": feicoes},
                      ensure_ascii=False, separators=(",", ":"), allow_nan=False)


# --- etapa ------------------------------------------------------------------


def preparar(nome: str, fonte: dict) -> dict | None:
    """Aplica o contrato de leitura e devolve o resumo da camada (ou None)."""
    path = Path(fonte["path"])
    if not path.exists():
        print("AVISO: fonte auxiliar ausente, camada %s não será publicada: %s"
              % (nome, path), file=sys.stderr)
        return None
    conferir_layer(path, fonte["layer"])

    # 1) bbox no CRS da fonte
    bbox = bbox_no_crs_da_fonte(fonte["crs_origem"])
    # 2) leitura com layer explicito
    gdf = gpd.read_file(path, layer=fonte["layer"], bbox=bbox)
    conferir_crs(nome, gdf.crs, fonte["crs_origem"])
    lidas = len(gdf)
    # 3) reprojecao
    gdf = gdf.to_crs("EPSG:%d" % cfg.GRADE["epsg"])
    # 4) recorte, ja em 4326
    caixa = gpd.GeoDataFrame(geometry=[box(*cfg.EXTENSAO_4326)],
                             crs="EPSG:%d" % cfg.GRADE["epsg"])
    gdf = gpd.clip(gdf, caixa)
    gdf = gdf[gdf.geometry.notna() & ~gdf.geometry.is_empty]
    if gdf.empty:
        print("AVISO: recorte de %s não deixou nenhuma feição; camada não "
              "publicada" % nome, file=sys.stderr)
        return None
    tipos = set(gdf.geometry.geom_type)
    if not tipos <= set(fonte["geometria"]):
        raise PipelineError("%s: geometria %s fora do esperado %s"
                            % (nome, sorted(tipos), list(fonte["geometria"])))

    # 5) atributos -> 6 casas -> .js
    seletor = SELETORES[nome]
    registros = []
    for _, linha in gdf.iterrows():
        registros.append({"props": seletor(linha),
                          "geom": cfg.arredondar_coords(linha.geometry)})
    destino = cfg.escrever_js_dados(nome, colecao_json(registros),
                                    "04_auxiliares.py")

    metrico = gdf.to_crs("EPSG:%d" % cfg.EPSG_METRICO)
    resumo = {
        "camada": nome,
        "arquivo": destino.name,
        "bytes": destino.stat().st_size,
        "fonte": str(path),
        "layer": fonte["layer"] or path.stem,
        "crsOrigem": fonte["crs_origem"],
        "mtimeFonte": cfg.mtime_br(path),
        "feicoesLidas": lidas,
        "feicoes": len(registros),
        "vertices": int(sum(shapely.get_num_coordinates(r["geom"])
                            for r in registros)),
        "atributos": sorted(registros[0]["props"]),
    }
    if nome == "limite_municipal":
        resumo["areaHaUtm"] = round(float(metrico.area.sum() / 10000.0), 4)
        resumo["perimetroKm"] = round(float(metrico.length.sum() / 1000.0), 3)
    else:
        resumo["km"] = round(float(metrico.length.sum() / 1000.0), 3)
    if nome == "drenagem":
        ordens = Counter(r["props"]["ordem"] for r in registros)
        resumo["strahler"] = {str(k): ordens[k] for k in sorted(ordens)}
        resumo["ordemNula"] = 0
        resumo["cursosNomeados"] = sorted({r["props"]["nome"] for r in registros
                                           if r["props"]["nome"]})
    if nome == "rodovias":
        resumo["classes"] = dict(Counter(r["props"]["classe"] for r in registros))
        resumo["pavimentacao"] = dict(Counter(r["props"]["pav"] for r in registros))
        resumo["siglas"] = dict(Counter(r["props"]["sigla"] or "(sem sigla)"
                                        for r in registros))
    return resumo


def main() -> int:
    cfg.garantir_diretorios()
    camadas, puladas = [], []
    for nome, fonte in cfg.FONTES_AUX.items():
        resumo = preparar(nome, fonte)
        if resumo is None:
            puladas.append(nome)
            continue
        camadas.append(resumo)
        extra = ("%s km" % cfg.num(resumo["km"], 1) if "km" in resumo
                 else "%s ha" % cfg.num(resumo["areaHaUtm"]))
        print("04_auxiliares: %-18s %4d feições (%4d lidas), %s, %7.1f KB -> %s"
              % (nome, resumo["feicoes"], resumo["feicoesLidas"], extra,
                 resumo["bytes"] / 1024.0, resumo["arquivo"]))
    if camadas and any(c["camada"] == "drenagem" for c in camadas):
        dre = next(c for c in camadas if c["camada"] == "drenagem")
        print("04_auxiliares: drenagem Strahler %s, %d cursos nomeados"
              % (dre["strahler"], len(dre["cursosNomeados"])))
    cfg.escrever_json(cfg.ARQ_AUXILIARES, {
        "geradoEm": cfg.hoje(),
        "camadas": camadas,
        "puladas": puladas,
    })
    print("04_auxiliares: %s" % cfg.ARQ_AUXILIARES)
    return 0


if __name__ == "__main__":
    raise SystemExit(cfg.executar(main))
