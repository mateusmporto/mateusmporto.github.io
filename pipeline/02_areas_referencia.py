#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Etapa 02 — areas de referencia por classe.

Area de referencia = contagem de pixels x area geodesica da celula DAQUELA
LINHA do raster (pyproj.Geod, ellps=WGS84), medida no raster original, antes de
qualquer vetorizacao. Essas sao as unicas areas publicadas pelo site.

Executa a matriz CONFERENCIAS (secao 2.6): divergencia acima de TOL_AVISO avisa,
acima de TOL_FATAL aborta — somente nas classes listadas, com a pegada
declarada. As quatro assercoes de MASCARADO sao informativas e NUNCA abortam.

Saida: pipeline/saida/areas_referencia.json
Uso:   python3 02_areas_referencia.py       (de qualquer diretorio)
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import rasterio
from pyproj import Transformer
from shapely.geometry import box
from shapely.ops import transform as transformar_geom

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as cfg
from config import PipelineError


def ler_raster(nome: str) -> tuple[np.ndarray, object]:
    meta = cfg.RASTERS[nome]
    if not meta["path"].exists():
        raise PipelineError("raster de entrada ausente: %s" % meta["path"])
    with rasterio.open(meta["path"], "r") as src:
        return src.read(1), src.transform


def ha_csv_uso(csv: str, coluna: str) -> dict:
    """Le um CSV de area por classe de uso. Chaves: int do codigo ou 'MASCARADO'."""
    registros = cfg.ler_csv_acervo(csv)
    if coluna not in registros[0]:
        raise PipelineError("%s não tem a coluna %r (colunas: %s)"
                            % (csv, coluna, ", ".join(registros[0])))
    valores = {}
    for reg in registros:
        chave = reg["uso_cod"].strip()
        try:
            chave = int(chave)
        except ValueError:
            chave = chave.upper()
        try:
            valores[chave] = float(reg[coluna])
        except (TypeError, ValueError):
            raise PipelineError("%s: valor não numérico em %s/%s"
                                % (csv, reg["uso_cod"], coluna))
    return valores


def ha_csv_transicao(csv: str, par: str) -> dict:
    """Le um CSV de area por transicao, filtrando o par. Chaves: int do codigo."""
    registros = cfg.ler_csv_acervo(csv)
    for obrigatoria in ("par", "codigo", "area_ha"):
        if obrigatoria not in registros[0]:
            raise PipelineError("%s não tem a coluna %r" % (csv, obrigatoria))
    valores = {}
    for reg in registros:
        if reg["par"].strip() != par:
            continue
        valores[int(reg["codigo"])] = float(reg["area_ha"])
    if not valores:
        raise PipelineError("%s não tem linhas do par %r" % (csv, par))
    return valores


def medir_camada(nome: str, arr: np.ndarray, areas_linha: np.ndarray) -> dict:
    meta = cfg.RASTERS[nome]
    nodata = meta["nodata"]
    pegada = arr != nodata
    total_ha = cfg.ha_de_mascara(pegada, areas_linha)
    classes = []
    for cod in meta["codigos_esperados"]:
        mascara = arr == cod
        px = int(mascara.sum())
        if px == 0:
            raise PipelineError("%s: classe %s esperada e ausente do raster"
                                % (nome, cod))
        ha = cfg.ha_de_mascara(mascara, areas_linha)
        classes.append({
            "cod": int(cod),
            "rotulo": cfg.rotulo_classe(meta["dominio"], cod),
            "rotuloCanonico": cfg.rotulo_classe(meta["dominio"], cod, canonico=True),
            "px": px,
            "ha": round(ha, 4),
            "pct": round(ha / total_ha * 100.0, 2),
        })
    return {
        "titulo": meta["titulo"],
        "dominio": meta["dominio"],
        "arquivo": meta["path"].name,
        "nodata": nodata,
        "pegadaPx": int(pegada.sum()),
        "totalHa": round(total_ha, 4),
        "classes": classes,
    }


def medir_pegada_1974(arr25: np.ndarray, arr74: np.ndarray,
                      areas_linha: np.ndarray, codigos: list[int]) -> dict:
    """uso_2025 restrito a pegada de 1974 (coluna 2025 de area_uso_1974_1985_2025)."""
    dentro = arr74 != 255
    saida = {}
    for cod in codigos:
        mascara = (arr25 == cod) & dentro
        saida[cod] = {"px": int(mascara.sum()),
                      "ha": round(cfg.ha_de_mascara(mascara, areas_linha), 4)}
    saida["_total"] = {"px": int(dentro.sum()),
                       "ha": round(cfg.ha_de_mascara(dentro, areas_linha), 4)}
    return saida


def conferir(medidas: dict, pegada_1974: dict, csvs: dict) -> tuple[list, list]:
    """Roda a matriz CONFERENCIAS. Devolve (resultados, avisos)."""
    resultados, avisos = [], []
    for raster, pegada, csv, coluna, classes, semantica in cfg.CONFERENCIAS:
        do_csv = csvs[(csv, coluna)]
        linhas = []
        for cod in classes:
            if pegada == "propria":
                item = next(c for c in medidas[raster]["classes"]
                            if c["cod"] == cod)
                ha_raster, px = item["ha"], item["px"]
            elif pegada == "pegada_1974":
                ha_raster = pegada_1974[cod]["ha"]
                px = pegada_1974[cod]["px"]
            else:
                raise PipelineError("pegada desconhecida em CONFERENCIAS: %r"
                                    % pegada)
            if cod not in do_csv:
                raise PipelineError("%s (%s) não tem a classe %s"
                                    % (csv, coluna, cod))
            ha_csv = do_csv[cod]
            dif = ha_raster - ha_csv
            frac = abs(dif) / ha_csv if ha_csv else (0.0 if dif == 0 else float("inf"))
            if frac > cfg.TOL_FATAL:
                raise PipelineError(
                    "conferência fatal: %s (pegada %s) classe %s = %s ha contra "
                    "%s ha em %s coluna %s (%.2f%%); indica raster ou coluna "
                    "trocados" % (raster, pegada, cod, cfg.num(ha_raster),
                                  cfg.num(ha_csv), csv, coluna, frac * 100))
            situacao = "ok"
            if frac > cfg.TOL_AVISO:
                situacao = "aviso"
                avisos.append(
                    "CONFERENCIAS: %s (pegada %s) classe %s divergiu %.3f%% "
                    "(%s ha no raster, %s ha em %s coluna %s)"
                    % (raster, pegada, cod, frac * 100, cfg.num(ha_raster),
                       cfg.num(ha_csv), csv, coluna))
            linhas.append({
                "cod": int(cod),
                "px": px,
                "haRaster": round(ha_raster, 4),
                "haCsv": round(ha_csv, 4),
                "difHa": round(dif, 4),
                "difPct": round(frac * 100, 4),
                "situacao": situacao,
            })
        resultados.append({
            "raster": raster,
            "pegada": pegada,
            "csv": csv,
            "coluna": coluna,
            "classes": linhas,
            "semanticaMascarado": semantica,
        })
    return resultados, avisos


def assercoes_mascarado(arr74: np.ndarray, arr25: np.ndarray,
                        arrt: np.ndarray, areas_linha: np.ndarray,
                        csvs: dict) -> tuple[list, list]:
    """As quatro assercoes informativas de MASCARADO. Nunca abortam."""
    mascaras = {
        "cod0": arr74 == 0,
        "nodata_total": arr25 == 255,
        "nodata_na_pegada_1974": (arr25 == 255) & (arr74 != 255),
        "cod0_transicao": ((arr74 == 0) | (arr25 == 255)) & (arr74 != 255),
    }
    origem_csv = {
        "cod0": ("area_uso_1974_1985_2025.csv", "1974", "MASCARADO"),
        "nodata_total": ("area_uso_por_ano.csv", "2025", "MASCARADO"),
        "nodata_na_pegada_1974": ("area_uso_1974_1985_2025.csv", "2025", "MASCARADO"),
        "cod0_transicao": ("transicoes_uso_1974_area.csv", "1974-2025", 0),
    }
    saida, avisos = [], []
    for chave, mascara in mascaras.items():
        px = int(mascara.sum())
        ha = cfg.ha_de_mascara(mascara, areas_linha)
        csv, coluna, linha = origem_csv[chave]
        ha_csv = csvs[(csv, coluna)][linha]
        dif = ha - ha_csv
        situacao = "ok" if abs(dif) <= 0.0001 else "aviso"
        if situacao == "aviso":
            avisos.append(
                "MASCARADO (%s): medido %s ha (%s px) contra %s ha em %s %s; "
                "assercao informativa, não aborta" %
                (chave, cfg.num(ha), cfg.num(px, 0), cfg.num(ha_csv), csv, coluna))
        saida.append({
            "chave": chave,
            "px": px,
            "ha": round(ha, 4),
            "haCsv": round(ha_csv, 4),
            "difHa": round(dif, 4),
            "esperadoDesign": cfg.MASCARADO_ESPERADO[chave],
            "semantica": cfg.MASCARADO_SEMANTICA[chave],
            "origem": "%s (%s)" % (csv, coluna),
            "situacao": situacao,
        })
    # O NoData 0 do raster de transicoes, que NAO entra em nenhuma comparacao
    # com a linha 0/SEM DADO do CSV (achado 5).
    nodata_transicao = arrt == 0
    saida.append({
        "chave": "nodata_transicao",
        "px": int(nodata_transicao.sum()),
        "ha": round(cfg.ha_de_mascara(nodata_transicao, areas_linha), 4),
        "haCsv": None,
        "difHa": None,
        "esperadoDesign": None,
        "semantica": "NoData 0 do raster de transições; grandeza não comparável à "
                     "linha 0/SEM DADO do CSV (470,7369 ha)",
        "origem": "raster",
        "situacao": "informativo",
    })
    return saida, avisos


def medir_abandonado(areas_linha: np.ndarray) -> dict:
    """Areas do raster de transicoes abandonado (secao 2.4), so para registro.

    Fora do caminho critico: nenhuma divergencia aqui aborta ou avisa, porque o
    produto nao e publicado. Serve a tabela comparativa do relatorio.
    """
    comp = cfg.RASTER_COMPARADO
    if not comp["path"].exists():
        return {"disponivel": False, "arquivo": comp["path"].name}
    with rasterio.open(comp["path"], "r") as src:
        arr = src.read(1)
    do_csv = ha_csv_transicao(cfg.CSV_HARMONIZADAS, "1974-2025")
    linhas = []
    for cod in cfg.CODIGOS_TRANSICAO:
        mascara = arr == cod
        ha = cfg.ha_de_mascara(mascara, areas_linha)
        ha_csv = do_csv.get(cod)
        linhas.append({
            "cod": int(cod),
            "px": int(mascara.sum()),
            "ha": round(ha, 4),
            "haCsv": round(ha_csv, 4) if ha_csv is not None else None,
            "difPct": round((ha - ha_csv) / ha_csv * 100.0, 4)
                      if ha_csv else None,
        })
    total_ha = cfg.ha_de_mascara(arr != comp["nodata"], areas_linha)
    destinos_pastagem = [c for c in cfg.CODIGOS_TRANSICAO if c % 10 == 3]
    return {
        "disponivel": True,
        "arquivo": comp["path"].name,
        "mtime": cfg.mtime_br(comp["path"]),
        "csv": cfg.CSV_HARMONIZADAS,
        "totalHa": round(total_ha, 4),
        "totalHaCsv": round(sum(v for v in do_csv.values()), 4),
        "pxDestinoPastagem": int(sum((arr == cod).sum()
                                     for cod in destinos_pastagem)),
        "classes": linhas,
    }


def checagem_cruzada(arr74: np.ndarray, transform, areas_linha: np.ndarray) -> dict:
    """Mesma contagem de pixels, celula medida em EPSG:32722 (secao 2.6)."""
    tr = Transformer.from_crs(cfg.GRADE["epsg"], cfg.EPSG_METRICO, always_xy=True)
    altura = arr74.shape[0]
    areas_utm = np.empty(altura, dtype="float64")
    for i in range(altura):
        x0, y0 = transform * (0, i)
        x1, y1 = transform * (1, i + 1)
        celula = box(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))
        areas_utm[i] = transformar_geom(lambda x, y: tr.transform(x, y),
                                        celula).area
    pegada = arr74 != 255
    contagem = pegada.sum(axis=1)
    ha_geod = float((contagem * areas_linha).sum() / 10000.0)
    ha_utm = float((contagem * areas_utm).sum() / 10000.0)
    return {
        "epsg": cfg.EPSG_METRICO,
        "camada": "uso_1974",
        "haGeodesico": round(ha_geod, 4),
        "haProjetado": round(ha_utm, 4),
        "difHa": round(ha_utm - ha_geod, 4),
        "difPct": round((ha_utm - ha_geod) / ha_geod * 100.0, 4),
    }


def main() -> int:
    cfg.garantir_diretorios()
    arr74, transform = ler_raster("uso_1974")
    arr25, _ = ler_raster("uso_2025")
    arrt, _ = ler_raster("transicao_1974_2025")
    areas_linha = cfg.areas_celula_por_linha(transform, cfg.GRADE["altura"])

    medidas = {
        "uso_1974": medir_camada("uso_1974", arr74, areas_linha),
        "uso_2025": medir_camada("uso_2025", arr25, areas_linha),
        "transicao_1974_2025": medir_camada("transicao_1974_2025", arrt, areas_linha),
    }
    pegada_1974 = medir_pegada_1974(arr25, arr74, areas_linha, [3, 4, 5])

    csvs = {
        ("area_uso_1974_1985_2025.csv", "1974"):
            ha_csv_uso("area_uso_1974_1985_2025.csv", "1974"),
        ("area_uso_1974_1985_2025.csv", "2025"):
            ha_csv_uso("area_uso_1974_1985_2025.csv", "2025"),
        ("area_uso_por_ano.csv", "2025"):
            ha_csv_uso("area_uso_por_ano.csv", "2025"),
        ("transicoes_uso_1974_area.csv", "1974-2025"):
            ha_csv_transicao("transicoes_uso_1974_area.csv", "1974-2025"),
    }

    conferencias, avisos = conferir(medidas, pegada_1974, csvs)
    mascarado, avisos_mascarado = assercoes_mascarado(
        arr74, arr25, arrt, areas_linha, csvs)
    avisos += avisos_mascarado
    cruzada = checagem_cruzada(arr74, transform, areas_linha)
    abandonado = medir_abandonado(areas_linha)

    relatorio = {
        "geradoEm": cfg.hoje(),
        "metodoArea": cfg.METODO_AREA,
        "celula": {
            "primeiraLinhaM2": round(cfg.area_celula_m2(transform, 0), 4),
            "centroM2": round(cfg.area_celula_m2(transform,
                                                 cfg.GRADE["altura"] // 2), 4),
            "ultimaLinhaM2": round(cfg.area_celula_m2(
                transform, cfg.GRADE["altura"] - 1), 4),
        },
        "camadas": medidas,
        "usoPegada1974": {str(k): v for k, v in pegada_1974.items()},
        "conferencias": conferencias,
        "mascarado": mascarado,
        "checagemCruzada": cruzada,
        "produtoAbandonado": abandonado,
        "avisos": avisos,
    }
    cfg.escrever_json(cfg.ARQ_AREAS, relatorio)

    for aviso in avisos:
        sys.stderr.write("AVISO: %s\n" % aviso)
    for nome, dados in medidas.items():
        print("02_areas_referencia: %-20s %s px, %s ha em %d classes"
              % (nome, cfg.num(dados["pegadaPx"], 0), cfg.num(dados["totalHa"]),
                 len(dados["classes"])))
    print("02_areas_referencia: checagem cruzada EPSG:%d = %s%% (%s ha)"
          % (cruzada["epsg"], cfg.num(cruzada["difPct"]),
             cfg.num(cruzada["difHa"], 2)))
    print("02_areas_referencia: %d conferências, %d avisos; %s"
          % (len(conferencias), len(avisos), cfg.ARQ_AREAS))
    return 0


if __name__ == "__main__":
    raise SystemExit(cfg.executar(main))
