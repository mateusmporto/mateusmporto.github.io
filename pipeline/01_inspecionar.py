#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Etapa 01 — inspecao dos rasters de entrada.

Confere grade, CRS e NoData dos quatro rasters (os tres publicados mais o
candidato abandonado), conta pixels por valor, cruza os codigos observados com
os CSVs de legenda candidatos e aplica a assercao de coerencia da transicao
(tabulacao cruzada uso_1974 x uso_2025).

Abre tudo em modo leitura. Nunca chama 'gdalinfo -stats' (criaria .aux.xml).

Saidas: docs/inspecao_rasters.md e pipeline/saida/inspecao.json
Uso:    python3 01_inspecionar.py        (de qualquer diretorio)
"""

from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

import numpy as np
import rasterio

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as cfg
from config import PipelineError


def abrir(nome: str, caminho: Path, nodata_esperado: int) -> dict:
    """Le um raster conferindo grade, CRS e NoData contra config.GRADE."""
    if not caminho.exists():
        raise PipelineError("raster de entrada ausente: %s" % caminho)
    try:
        src = rasterio.open(caminho, "r")
    except Exception as erro:               # noqa: BLE001 - qualquer falha e fatal
        raise PipelineError("raster de entrada ilegível: %s (%s)" % (caminho, erro))
    with src:
        g = cfg.GRADE
        achados = {
            "largura": src.width,
            "altura": src.height,
            "origem_x": src.transform.c,
            "origem_y": src.transform.f,
            "pixel": src.transform.a,
            "epsg": src.crs.to_epsg() if src.crs else None,
        }
        for chave in ("largura", "altura", "epsg"):
            if achados[chave] != g[chave]:
                raise PipelineError(
                    "%s: %s esperado %r, encontrado %r" %
                    (nome, chave, g[chave], achados[chave]))
        for chave in ("origem_x", "origem_y", "pixel"):
            if abs(achados[chave] - g[chave]) > cfg.TOL_GRADE:
                raise PipelineError(
                    "%s: %s esperado %.12f, encontrado %.12f" %
                    (nome, chave, g[chave], achados[chave]))
        if abs(src.transform.e + g["pixel"]) > cfg.TOL_GRADE:
            raise PipelineError("%s: pixel em Y esperado %.12f, encontrado %.12f"
                                % (nome, -g["pixel"], src.transform.e))
        if src.nodata is None:
            raise PipelineError("%s: NoData não declarado no arquivo; adivinhar "
                                "máscara inventaria classe" % nome)
        if int(src.nodata) != int(nodata_esperado):
            raise PipelineError("%s: NoData esperado %d, encontrado %d"
                                % (nome, nodata_esperado, int(src.nodata)))
        if src.dtypes[0] != "uint8":
            raise PipelineError("%s: tipo esperado Byte, encontrado %s"
                                % (nome, src.dtypes[0]))
        arr = src.read(1)
        transform = src.transform
    contagem = {int(v): int(c) for v, c in
                sorted(Counter(arr.ravel().tolist()).items())}
    return {
        "nome": nome,
        "caminho": str(caminho),
        "mtime": cfg.mtime_br(caminho),
        "bytes": caminho.stat().st_size,
        "grade": achados,
        "nodata": int(nodata_esperado),
        "contagem": contagem,
        "validos": int((arr != nodata_esperado).sum()),
        "arr": arr,
        "transform": transform,
    }


def cobertura_legendas(codigos: list[int]) -> list[dict]:
    """Testa, por CSV candidato, se os codigos observados estao cobertos."""
    linhas = []
    for nome in cfg.LEGENDAS_CANDIDATAS:
        registros = cfg.ler_csv_acervo(nome)
        col_cod = "codigo"
        if col_cod not in registros[0]:
            raise PipelineError("%s sem coluna 'codigo'" % nome)
        presentes = set()
        for reg in registros:
            try:
                presentes.add(int(reg[col_cod]))
            except (TypeError, ValueError):
                continue
        faltando = sorted(c for c in codigos if c not in presentes)
        colunas = [c for c in registros[0] if c != col_cod]
        linhas.append({
            "csv": nome,
            "codigos": "%d..%d (%d linhas)" % (min(presentes), max(presentes),
                                               len(registros)),
            "cobre": not faltando,
            "faltando": faltando,
            "colunas": colunas,
        })
    return linhas


def tabulacao_cruzada(u74: np.ndarray, u25: np.ndarray) -> np.ndarray:
    """Codigo origem*10 + destino na intersecao das pegadas; 0 fora dela."""
    valido = (u74 != 255) & (u25 != 255) & (u74 != 0)
    cruz = np.where(valido,
                    u74.astype(np.int16) * 10 + u25.astype(np.int16),
                    0)
    return cruz.astype(np.uint8)


def comparar_transicao(cruz: np.ndarray, raster: dict) -> dict:
    """Divergencia entre a tabulacao cruzada e um raster de transicoes."""
    arr = raster["arr"]
    divergentes = int((cruz != arr).sum())
    validos = int((cruz != 0).sum())
    por_codigo = []
    for cod in sorted(set(np.unique(cruz).tolist()) | set(np.unique(arr).tolist())):
        if cod == 0:
            continue
        por_codigo.append({
            "cod": int(cod),
            "px_tabulacao": int((cruz == cod).sum()),
            "px_raster": int((arr == cod).sum()),
        })
    return {
        "nome": raster["nome"],
        "arquivo": Path(raster["caminho"]).name,
        "px_divergentes": divergentes,
        "px_validos_tabulacao": validos,
        "fracao": (divergentes / validos) if validos else 0.0,
        "por_codigo": por_codigo,
    }


def tabela_md(cabecalho: list[str], linhas: list[list[str]]) -> str:
    saida = ["| " + " | ".join(cabecalho) + " |",
             "|" + "|".join(["---"] * len(cabecalho)) + "|"]
    for linha in linhas:
        saida.append("| " + " | ".join(str(c) for c in linha) + " |")
    return "\n".join(saida)


def main() -> int:
    cfg.garantir_diretorios()
    rasters = {}
    for nome, meta in cfg.RASTERS.items():
        rasters[nome] = abrir(nome, meta["path"], meta["nodata"])
    comp = cfg.RASTER_COMPARADO
    rasters[comp["nome"]] = abrir(comp["nome"], comp["path"], comp["nodata"])

    # Codigos orfaos: todo valor != NoData precisa de rotulo.
    for nome, meta in cfg.RASTERS.items():
        dominio = meta["dominio"]
        orfaos = []
        for cod in rasters[nome]["contagem"]:
            if cod == meta["nodata"]:
                continue
            try:
                cfg.rotulo_classe(dominio, cod)
            except PipelineError:
                orfaos.append(cod)
        if orfaos:
            raise PipelineError("%s: códigos sem entrada na legenda: %s"
                                % (nome, sorted(orfaos)))
        esperados = set(meta["codigos_esperados"])
        observados = {c for c in rasters[nome]["contagem"] if c != meta["nodata"]}
        if observados != esperados:
            raise PipelineError(
                "%s: códigos observados %s divergem dos esperados %s"
                % (nome, sorted(observados), sorted(esperados)))

    codigos_transicao = sorted(
        c for c in rasters["transicao_1974_2025"]["contagem"] if c != 0)
    legendas = cobertura_legendas(codigos_transicao)
    escolhida = [l for l in legendas if l["csv"] == cfg.LEGENDA_TRANSICOES][0]
    if not escolhida["cobre"]:
        raise PipelineError("%s não cobre os códigos %s do raster publicado"
                            % (cfg.LEGENDA_TRANSICOES, escolhida["faltando"]))

    cruz = tabulacao_cruzada(rasters["uso_1974"]["arr"], rasters["uso_2025"]["arr"])
    coerencia = [comparar_transicao(cruz, rasters["transicao_1974_2025"]),
                 comparar_transicao(cruz, rasters[comp["nome"]])]
    publicada = coerencia[0]

    # Celula geodesica, para registro (secao 2.1).
    t = rasters["uso_1974"]["transform"]
    altura = cfg.GRADE["altura"]
    celula = {
        "primeira_linha_m2": cfg.area_celula_m2(t, 0),
        "centro_m2": cfg.area_celula_m2(t, altura // 2),
        "ultima_linha_m2": cfg.area_celula_m2(t, altura - 1),
    }
    celula["variacao_pct"] = (celula["primeira_linha_m2"] /
                              celula["ultima_linha_m2"] - 1.0) * 100.0

    relatorio = {
        "geradoEm": cfg.hoje(),
        "grade": cfg.GRADE,
        "extensao_4326": list(cfg.EXTENSAO_4326),
        "celula_geodesica": celula,
        "rasters": {nome: {k: v for k, v in r.items()
                           if k not in ("arr", "transform")}
                    for nome, r in rasters.items()},
        "legendas_candidatas": legendas,
        "legenda_escolhida": cfg.LEGENDA_TRANSICOES,
        "coerencia_transicao": coerencia,
        "fonte_transicoes": cfg.FONTE_TRANSICOES,
    }

    # Assercao de coerencia: guarda-corpo da DECISAO 1 do adendo.
    if publicada["fracao"] > cfg.TOL_COERENCIA_TRANSICAO:
        detalhe = "\n".join(
            "  cod %2d: tabulação %7d px, raster %7d px"
            % (d["cod"], d["px_tabulacao"], d["px_raster"])
            for d in publicada["por_codigo"])
        cfg.escrever_json(cfg.ARQ_INSPECAO, relatorio)
        raise PipelineError(
            "raster de transições configurado (%s) divergiu da tabulação cruzada "
            "em %d px (%.2f%% dos %d px válidos), acima do limite de %.0f%%:\n%s"
            % (cfg.FONTE_TRANSICOES, publicada["px_divergentes"],
               publicada["fracao"] * 100, publicada["px_validos_tabulacao"],
               cfg.TOL_COERENCIA_TRANSICAO * 100, detalhe))

    escrever_documento(relatorio)
    cfg.escrever_json(cfg.ARQ_INSPECAO, relatorio)
    print("01_inspecionar: %d rasters conferidos; divergência da tabulação "
          "cruzada = %d px (%s) e %d px (%s)."
          % (len(rasters), publicada["px_divergentes"], "transicao_uso_1974_2025",
             coerencia[1]["px_divergentes"], comp["nome"]))
    print("01_inspecionar: %s" % cfg.DOC_INSPECAO)
    return 0


def escrever_documento(rel: dict) -> None:
    r = rel["rasters"]
    linhas = []
    for nome in list(cfg.RASTERS) + [cfg.RASTER_COMPARADO["nome"]]:
        info = r[nome]
        g = info["grade"]
        linhas.append([
            "`%s`" % Path(info["caminho"]).name,
            "%d×%d" % (g["largura"], g["altura"]),
            "EPSG:%d" % g["epsg"],
            "%.9f / %.9f" % (g["origem_x"], g["origem_y"]),
            repr(g["pixel"]),
            str(info["nodata"]),
            info["mtime"],
        ])
    tab_grade = tabela_md(
        ["arquivo", "tamanho", "CRS", "origem (UL)", "pixel", "NoData", "modificado"],
        linhas)

    blocos = []
    for nome in list(cfg.RASTERS) + [cfg.RASTER_COMPARADO["nome"]]:
        info = r[nome]
        nodata = info["nodata"]
        total_validos = info["validos"]
        corpo = []
        for cod, px in info["contagem"].items():
            rotulo = ("NoData" if cod == nodata else
                      cfg.rotulo_classe(
                          cfg.RASTERS[nome]["dominio"] if nome in cfg.RASTERS
                          else "transicao", cod))
            pct = (px / total_validos * 100.0) if cod != nodata else float("nan")
            corpo.append([cod, rotulo, cfg.num(px, 0),
                          "—" if cod == nodata else cfg.num(pct, 2)])
        blocos.append(
            "### `%s`\n\n%s px válidos (≠ %d) em %s px da grade\n\n%s\n"
            % (Path(info["caminho"]).name, cfg.num(total_validos, 0), nodata,
               cfg.num(cfg.PIXELS_TOTAIS, 0),
               tabela_md(["valor", "classe", "pixels", "% dos px válidos"],
                         corpo)))

    tab_legendas = tabela_md(
        ["CSV candidato", "códigos", "cobre os 12 observados?", "colunas"],
        [["`%s`" % l["csv"], l["codigos"],
          "sim" if l["cobre"] else "não (falta %s)" % l["faltando"],
          ", ".join("`%s`" % c for c in l["colunas"])]
         for l in rel["legendas_candidatas"]])

    coer = rel["coerencia_transicao"]
    tab_coer = tabela_md(
        ["raster", "px divergentes da tabulação cruzada", "% da pegada"],
        [["`%s`" % c["arquivo"], cfg.num(c["px_divergentes"], 0),
          cfg.num(c["fracao"] * 100, 2)] for c in coer])

    tab_codigos = tabela_md(
        ["código", "px na tabulação cruzada", "px em `transicao_uso_1974_2025`",
         "px em `transicao_harm_1974_2025`"],
        [[d["cod"], cfg.num(d["px_tabulacao"], 0), cfg.num(d["px_raster"], 0),
          cfg.num(next(x["px_raster"] for x in coer[1]["por_codigo"]
                       if x["cod"] == d["cod"]), 0)]
         for d in coer[0]["por_codigo"]])

    cel = rel["celula_geodesica"]
    texto = """# Inspeção dos rasters de entrada

Gerado por `pipeline/01_inspecionar.py` em {data}. Todos os arquivos foram
abertos **em modo leitura**; `gdalinfo -stats` não foi executado em momento
algum (criaria `.aux.xml` ao lado dos rasters do acervo).

## 1. Grade comum

{tab_grade}

Extensão em EPSG:4326: `{ext0:.6f} / {ext1:.6f} / {ext2:.6f} / {ext3:.6f}`.
Os quatro arquivos compartilham exatamente a mesma grade, o que permite
comparação pixel a pixel.

Atenção: **o NoData das transições é 0, não 255**. Mascarar por 255 manteria os
{px0} px de valor 0 do raster de transições como se fossem uma classe.

Célula geodésica (WGS84), medida linha por linha: **{c0:.4f} m²** na primeira
linha, **{cc:.4f} m²** no centro, **{cu:.4f} m²** na última
(variação {var:.2f}%).

Arquivos auxiliares preexistentes na origem (de 12/09, não criados por este
pipeline e **não** apagados): `transicao_harm_1974_2025.tif.aux.xml` e
`transicao_harm_1974_2025.tif.ovr`.

## 2. Valores presentes (contagem exata de pixels)

{blocos}

## 3. Qual CSV de legenda corresponde ao raster de transições

Códigos observados no raster publicado: {codigos}.

{tab_legendas}

Legenda adotada: **`{legenda}`** (acentuada, com `CULTIVOS TEMPORÁRIOS`), par
de `transicoes_uso_1974_area.csv`. A correspondência é verificada por área na
etapa 02, não assumida pelo nome do arquivo.

## 4. Coerência da transição (guarda-corpo de reprodutibilidade)

Tabulação cruzada derivada aqui: `código = uso_1974 × 10 + uso_2025`, calculada
na interseção das pegadas (excluindo `uso_1974 == 0`, mascarado, e os NoData dos
dois anos). `FONTE_TRANSICOES = "{fonte}"`; divergência acima de
{tol:.0f}% dos pixels válidos aborta o pipeline.

{tab_coer}

{tab_codigos}

O raster publicado reproduz a tabulação cruzada **sem um único pixel de
divergência**. O `harm` (07/09) divergiu em {div_harm} px, motivo pelo qual foi
abandonado (ver `docs/conferencia_dados.md`, seção de comparação).
""".format(
        data=rel["geradoEm"],
        tab_grade=tab_grade,
        ext0=cfg.EXTENSAO_4326[0], ext1=cfg.EXTENSAO_4326[1],
        ext2=cfg.EXTENSAO_4326[2], ext3=cfg.EXTENSAO_4326[3],
        px0=cfg.num(r["transicao_1974_2025"]["contagem"][0], 0),
        c0=cel["primeira_linha_m2"], cc=cel["centro_m2"],
        cu=cel["ultima_linha_m2"], var=cel["variacao_pct"],
        blocos="\n".join(blocos),
        codigos=", ".join(str(d["cod"]) for d in coer[0]["por_codigo"]),
        tab_legendas=tab_legendas,
        legenda=cfg.LEGENDA_TRANSICOES,
        fonte=cfg.FONTE_TRANSICOES,
        tol=cfg.TOL_COERENCIA_TRANSICAO * 100,
        tab_coer=tab_coer,
        tab_codigos=tab_codigos,
        div_harm=cfg.num(coer[1]["px_divergentes"], 0),
    )
    cfg.escrever_texto(cfg.DOC_INSPECAO, texto)


if __name__ == "__main__":
    raise SystemExit(cfg.executar(main))
