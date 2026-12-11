# -*- coding: utf-8 -*-
"""Constantes e utilidades do pipeline de dados do site do Objetivo D.

Toda a configuracao do pipeline vive aqui. Nenhum caminho e relativo ao
diretorio de trabalho: todos descendem de ``PIPELINE_DIR``, que e resolvido a
partir de ``__file__``. Isso permite rodar qualquer script de qualquer lugar
(inclusive com CWD em /tmp, como faz a verificacao).

Escrita permitida: somente dentro de ``BASE_SAIDA`` (OBJETIVOD_WEB/).
Leitura do acervo (``RESULTADOS``, ``DADOS``, ``EXPORT_ANTIGO``): somente leitura.
"""

from __future__ import annotations

import csv
import datetime as _dt
import json
import os
import re
import sys
from pathlib import Path

import numpy as np
from pyproj import Geod

# ---------------------------------------------------------------------------
# 1. Ancoras de caminho (achado 3: nenhuma string relativa ao CWD)
# ---------------------------------------------------------------------------

PIPELINE_DIR = Path(__file__).resolve().parent
BASE_SAIDA = PIPELINE_DIR.parent                      # OBJETIVOD_WEB/
RAIZ_ACERVO = BASE_SAIDA.parent                       # 06_DISSERTACAO-001/
RESULTADOS = RAIZ_ACERVO / "OBJETIVOA" / "classification" / "resultados"
DADOS = RAIZ_ACERVO / "dados"
EXPORT_ANTIGO = RAIZ_ACERVO / "OBJETIVOD"             # export qgis2web, so leitura

TABELAS = RESULTADOS / "tabelas"
DIR_USO = RESULTADOS / "uso"
DIR_TRANSICOES = RESULTADOS / "transicoes"

DIR_DADOS_SITE = BASE_SAIDA / "dados"                 # saida: dados/*.js
DIR_DOCS = BASE_SAIDA / "docs"                        # saida: docs/*.md
DIR_SAIDA = PIPELINE_DIR / "saida"                    # saida intermediaria do pipeline

# Diretorios de origem cujo inventario executar.py compara antes e depois
# (achado 15: as TRES origens lidas pelo projeto).
ORIGENS_SOMENTE_LEITURA = (RESULTADOS, DADOS, EXPORT_ANTIGO)

ARQ_AREAS = DIR_SAIDA / "areas_referencia.json"
ARQ_INSPECAO = DIR_SAIDA / "inspecao.json"
ARQ_VETORIZACAO = DIR_SAIDA / "vetorizacao.json"
ARQ_AUXILIARES = DIR_SAIDA / "auxiliares.json"
ARQ_PALETA = PIPELINE_DIR / "paleta.json"

DOC_INSPECAO = DIR_DOCS / "inspecao_rasters.md"
DOC_CONFERENCIA = DIR_DOCS / "conferencia_dados.md"

# ---------------------------------------------------------------------------
# 2. Grade comum dos rasters (secao 2.1 do design)
# ---------------------------------------------------------------------------

GRADE = {
    "largura": 909,
    "altura": 648,
    "origem_x": -50.305745742,
    "origem_y": -21.527227469,
    "pixel": 0.000269494585236,
    "epsg": 4326,
}
TOL_GRADE = 1e-9          # grau; a grade e conferida com igualdade quase exata
PIXELS_TOTAIS = GRADE["largura"] * GRADE["altura"]

EXTENSAO_4326 = (
    GRADE["origem_x"],
    GRADE["origem_y"] - GRADE["altura"] * GRADE["pixel"],
    GRADE["origem_x"] + GRADE["largura"] * GRADE["pixel"],
    GRADE["origem_y"],
)

EPSG_METRICO = 32722      # UTM 22S, usado apenas na checagem cruzada e em km

# ---------------------------------------------------------------------------
# 3. Rasters tematicos e fonte das transicoes
# ---------------------------------------------------------------------------

# Guarda-corpo de reprodutibilidade (secao 2.4 / DECISAO 1 do adendo): o raster
# publicado e o de 24/11, que fecha pixel a pixel com a tabulacao cruzada.
FONTE_TRANSICOES = "uso_1974_2025"

# Codigos de transicao efetivamente publicados (achado 5: o termo "todos" nao
# existe no codigo; a linha 0/SEM DADO do CSV nao e comparavel ao NoData do raster).
CODIGOS_TRANSICAO = [13, 14, 15, 23, 24, 25, 33, 34, 35, 43, 44, 45]

CAMADAS_TEMATICAS = ("uso_1974", "uso_2025", "transicao_1974_2025")

RASTERS = {
    "uso_1974": {
        "path": DIR_USO / "uso_1974.tif",
        "nodata": 255,
        "dominio": "uso",
        "titulo": "Uso e ocupação — 1974",
        "codigos_esperados": [0, 1, 2, 3, 4],
    },
    "uso_2025": {
        "path": DIR_USO / "uso_2025.tif",
        "nodata": 255,
        "dominio": "uso",
        "titulo": "Uso e ocupação — 2025",
        "codigos_esperados": [3, 4, 5],
    },
    "transicao_1974_2025": {
        "path": DIR_TRANSICOES / ("transicao_%s.tif" % FONTE_TRANSICOES),
        "nodata": 0,
        "dominio": "transicao",
        "titulo": "Transição compatibilizada — 1974 → 2025",
        "codigos_esperados": list(CODIGOS_TRANSICAO),
    },
}

# Raster abandonado (secao 2.4). Inspecionado e comparado, nunca publicado.
RASTER_COMPARADO = {
    "nome": "transicao_harm_1974_2025",
    "path": DIR_TRANSICOES / "transicao_harm_1974_2025.tif",
    "nodata": 0,
    "dominio": "transicao",
}

# Arquivos auxiliares preexistentes na origem: existem desde 12/09 e NAO podem
# ser apagados por este pipeline.
AUXILIARES_PREEXISTENTES = (
    DIR_TRANSICOES / "transicao_harm_1974_2025.tif.aux.xml",
    DIR_TRANSICOES / "transicao_harm_1974_2025.tif.ovr",
)

# Divergencia maxima tolerada entre o raster de transicoes publicado e a
# tabulacao cruzada uso_1974 x uso_2025 (fracao dos pixels validos).
TOL_COERENCIA_TRANSICAO = 0.01

# ---------------------------------------------------------------------------
# 4. Nomenclatura (secao 2.5)
# ---------------------------------------------------------------------------

# Rotulo canonico: o das tabelas de area do acervo (fonte dos hectares).
ROTULO_CANONICO = {
    0: "MASCARADO (urbano, água, área úmida e sem dado)",
    1: "CAFÉ",
    2: "CULTIVOS TEMPORÁRIOS",
    3: "PASTAGEM",
    4: "VEGETAÇÃO",
    5: "CICLO SUCROALCOOLEIRO",
}

# Rotulo de exibicao: o que vai a legenda e ao popup do site.
ROTULO_EXIBICAO = {
    0: "Mascarado (urbano, água, área úmida)",
    1: "Café",
    2: "Cultivos temporários",
    3: "Pastagem",
    4: "Vegetação",
    5: "Ciclo sucroalcooleiro",
}

# Divergencias de nomenclatura do codigo 0, registradas no relatorio.
DIVERGENCIAS_COD0 = [
    ("OBJETIVOA/scripts/classification_objetiva/config.py (USO_1974_DICT[0])",
     "URBANO DA CARTA"),
    ("OBJETIVOA/scripts_backup_pre_importancia/classification_objetiva/05_harmonize_1974.py (cabeçalho)",
     "MASCARADO (urbano - Mapbiomas_urban_2024)"),
    ("tabelas/area_uso_1974_1985_2025.csv (linha MASCARADO)",
     "MASCARADO (urbano, água, área úmida e sem dado)"),
]

# ---------------------------------------------------------------------------
# 5. Politica de vetorizacao (secao 5.1)
# ---------------------------------------------------------------------------

DISSOLVER_POR_CLASSE = True
TOLERANCIA_SIMPLIFICACAO = 0.0     # grau; 0 = nenhuma simplificacao
SIEVE_PIXELS = 0                   # 0 = nenhum sieve
CONECTIVIDADE = 4
CASAS_COORD = 6                    # ~0,11 m, contra pixel de ~28 m

ERRO_VETORIZACAO_FATAL = 0.02      # fracao: > 2% antes do arredondamento = fatal
TOL_HA_ABS = 0.1                   # ha  (pior caso medido: 0,0638 ha na classe 35)
TOL_HA_REL = 1e-5                  # 0,001% da area da classe

# ---------------------------------------------------------------------------
# 6. Matriz de conferencia contra as tabelas do acervo (secao 2.6)
# ---------------------------------------------------------------------------

LEGENDA_TRANSICOES = "legenda_transicoes_uso_1974.csv"
LEGENDAS_CANDIDATAS = [
    "legenda_transicoes.csv",
    "legenda_transicoes_uso.csv",
    "legenda_transicoes_harmonizadas.csv",
    "legenda_transicoes_uso_1974.csv",
]

# (raster, pegada, csv, coluna/par, classes, semantica_mascarado)
CONFERENCIAS = [
    ("uso_1974", "propria", "area_uso_1974_1985_2025.csv", "1974", [1, 2, 3, 4], "cod0"),
    ("uso_2025", "propria", "area_uso_por_ano.csv", "2025", [3, 4, 5], "nodata_total"),
    ("uso_2025", "pegada_1974", "area_uso_1974_1985_2025.csv", "2025", [3, 4, 5],
     "nodata_na_pegada_1974"),
    ("transicao_1974_2025", "propria", "transicoes_uso_1974_area.csv", "1974-2025",
     CODIGOS_TRANSICAO, "cod0_transicao"),
]
TOL_AVISO, TOL_FATAL = 0.005, 0.05   # fracao, aplicada so as classes listadas

# Asseroes informativas de MASCARADO: medidas, registradas, nunca fatais.
MASCARADO_ESPERADO = {
    "cod0": 117.5000,
    "nodata_total": 17495.8262,
    "nodata_na_pegada_1974": 465.4074,
    "cod0_transicao": 470.7369,
}
MASCARADO_SEMANTICA = {
    "cod0": "código 0 do raster uso_1974 (classe mascarada, 1.411 px)",
    "nodata_total": "todo o NoData 255 de uso_2025 (210.134 px)",
    "nodata_na_pegada_1974": "NoData 255 de uso_2025 dentro da pegada de 1974 (5.590 px)",
    "cod0_transicao": "união de uso_1974 == 0 com uso_2025 == 255 dentro da pegada de 1974 "
                      "(5.654 px); NÃO é o NoData 0 do raster de transições "
                      "(212.534 px = 17.695,6525 ha)",
}

# Tabela do produto abandonado, usada apenas na secao comparativa do relatorio.
CSV_HARMONIZADAS = "transicoes_harmonizadas_area.csv"

# ---------------------------------------------------------------------------
# 7. Legenda: grupos e cores (secao 7.3)
# ---------------------------------------------------------------------------

GRUPOS_ORDEM = [
    "Expansão do ciclo sucroalcooleiro",
    "Permanência",
    "Ganho de vegetação",
    "Conversão para pastagem",
]

GRUPO_POR_CODIGO = {
    35: "Expansão do ciclo sucroalcooleiro",
    15: "Expansão do ciclo sucroalcooleiro",
    25: "Expansão do ciclo sucroalcooleiro",
    45: "Expansão do ciclo sucroalcooleiro",
    33: "Permanência",
    44: "Permanência",
    34: "Ganho de vegetação",
    14: "Ganho de vegetação",
    24: "Ganho de vegetação",
    13: "Conversão para pastagem",
    23: "Conversão para pastagem",
    43: "Conversão para pastagem",
}

METODO_AREA = "contagem de pixels x área geodésica da célula (WGS84)"
NOTA_METODO_LEGENDA = ("Áreas medidas no raster original (grade ~30 m), "
                       "cálculo geodésico WGS84.")

DELTA_E_MINIMO = 25.0            # abaixo disso o par e RELATADO, nunca alterado
COR_BEGE_CARTA = "#F8F8D2"       # bege da carta topografica, referencia de contraste
COR_CICLO_DISSERTACAO = "#8B1E3F"   # cor das figuras impressas (divergencia deliberada)
RE_COR = re.compile(r"^#[0-9A-Fa-f]{6}$")

# ---------------------------------------------------------------------------
# 8. Camadas auxiliares (secao 6.0) — achado 4: identificador limite_municipal
# ---------------------------------------------------------------------------

FONTES_AUX = {
    "drenagem": dict(
        path=DADOS / "caracterizacao" / "geoft_bho_2017_trecho_drenagem.gpkg",
        layer="geoft_bho_2017_trecho_drenagem",
        crs_origem=4674,
        geometria=("LineString", "MultiLineString"),
        titulo="Drenagem (BHO/ANA, 2017)",
    ),
    "rodovias": dict(
        path=DADOS / "caracterizacao" / "gdsp_lito" / "Planimetria" / "rodovias.shp",
        layer=None,
        crs_origem=4326,
        geometria=("LineString", "MultiLineString"),
        titulo="Rodovias (IGC/SP, 2007)",
    ),
    "limite_municipal": dict(
        path=DADOS / "AltoAlegre_aoi.shp",
        layer=None,
        crs_origem=4674,
        geometria=("Polygon", "MultiPolygon"),
        titulo="Limite municipal (IBGE)",
    ),
}

FOLGA_BBOX_GRAUS = 0.01       # CRS geografico
FOLGA_BBOX_METROS = 1200.0    # CRS projetado
ORDEM_STRAHLER_MIN, ORDEM_STRAHLER_MAX = 1, 6
RODOVIA_SEM_TOPONIMIA = "Sem Toponímia na Carta Impressa"

# Mapeamento arquivo -> global do site (secao 4). Precisa casar com
# AA.dados.REGISTRO em js/dados.js.
GLOBAL_POR_CAMADA = {
    "uso_1974": "AA_DADOS_USO_1974",
    "uso_2025": "AA_DADOS_USO_2025",
    "transicao_1974_2025": "AA_DADOS_TRANSICAO",
    "drenagem": "AA_DADOS_DRENAGEM",
    "rodovias": "AA_DADOS_RODOVIAS",
    "limite_municipal": "AA_DADOS_LIMITE",
}
GLOBAL_LEGENDA = "AA_LEGENDA"

# Tamanhos medidos no design (secao 4), em KB, usados pelo teste de +-25%.
TAMANHOS_ESPERADOS_KB = {
    "uso_1974": 416.1,
    "uso_2025": 3401.5,
    "transicao_1974_2025": 3685.9,
    "drenagem": 94.5,
    "rodovias": 3.2,
    "limite_municipal": 31.3,
}
TOL_TAMANHO = 0.25

# ---------------------------------------------------------------------------
# 9. Erros
# ---------------------------------------------------------------------------


class PipelineError(Exception):
    """Falha fatal do pipeline: aborta a etapa sem escrever saida parcial."""


def executar(main):
    """Roda ``main`` convertendo PipelineError em saida 2 com mensagem no stderr."""
    try:
        return main() or 0
    except PipelineError as erro:
        sys.stderr.write("ERRO: %s\n" % erro)
        return 2


# ---------------------------------------------------------------------------
# 10. Utilidades compartilhadas
# ---------------------------------------------------------------------------

GEOD = Geod(ellps="WGS84")


def hoje() -> str:
    return _dt.date.today().isoformat()


def mtime_br(caminho: Path) -> str:
    """Data de modificacao de um arquivo, no formato dd/mm/aaaa."""
    return _dt.datetime.fromtimestamp(Path(caminho).stat().st_mtime).strftime(
        "%d/%m/%Y")


def checar_origens() -> None:
    """Checagem fatal na partida: os diretorios de origem existem (achado 3)."""
    for rotulo, caminho in (("RESULTADOS", RESULTADOS), ("DADOS", DADOS)):
        if not caminho.is_dir():
            raise PipelineError(
                "diretório de origem ausente: %s = %s (esperado a partir de "
                "PIPELINE_DIR = %s)" % (rotulo, caminho, PIPELINE_DIR))


def garantir_diretorios() -> None:
    for d in (DIR_DADOS_SITE, DIR_DOCS, DIR_SAIDA):
        d.mkdir(parents=True, exist_ok=True)


def escrever_texto(caminho: Path, texto: str) -> None:
    """Escrita atomica em UTF-8 sem BOM: grava .tmp e faz os.replace."""
    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    tmp = caminho.with_suffix(caminho.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(texto)
    os.replace(tmp, caminho)


def escrever_json(caminho: Path, objeto, indent: int = 2) -> None:
    escrever_texto(caminho, json.dumps(objeto, ensure_ascii=False,
                                       indent=indent, sort_keys=False) + "\n")


def ler_json(caminho: Path, etapa: str):
    caminho = Path(caminho)
    if not caminho.exists():
        raise PipelineError("%s ausente; rode %s antes." % (caminho, etapa))
    with open(caminho, encoding="utf-8") as fh:
        return json.load(fh)


def escrever_js_dados(nome_camada: str, colecao_json: str, script_origem: str) -> Path:
    """Grava dados/<nome>.js com a global do REGISTRO, UTF-8 sem BOM, atomico."""
    if nome_camada not in GLOBAL_POR_CAMADA:
        raise PipelineError("camada sem global declarada em GLOBAL_POR_CAMADA: %s"
                            % nome_camada)
    destino = DIR_DADOS_SITE / ("%s.js" % nome_camada)
    cabecalho = ("/* dados/%s.js — gerado por pipeline/%s em %s; não editar à mão. */\n"
                 % (nome_camada, script_origem, hoje()))
    corpo = "window.%s = %s;\n" % (GLOBAL_POR_CAMADA[nome_camada], colecao_json)
    escrever_texto(destino, cabecalho + corpo)
    return destino


def ler_csv_acervo(nome: str) -> list[dict]:
    """Le um CSV de tabelas/ (todos tem BOM) como lista de dicionarios."""
    caminho = TABELAS / nome
    if not caminho.exists():
        raise PipelineError("tabela do acervo ausente: %s" % caminho)
    with open(caminho, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def decompor_transicao(cod: int) -> tuple[int, int]:
    """Devolve (origem, destino) de um codigo origem*10 + destino."""
    cod = int(cod)
    origem, destino = divmod(cod, 10)
    if origem not in ROTULO_EXIBICAO or destino not in ROTULO_EXIBICAO:
        raise PipelineError("código de transição inválido: %s" % cod)
    if origem == 0 or destino == 0:
        raise PipelineError("código de transição inválido: %s" % cod)
    return origem, destino


def rotulo_transicao(cod: int, canonico: bool = False) -> str:
    origem, destino = decompor_transicao(cod)
    tabela = ROTULO_CANONICO if canonico else ROTULO_EXIBICAO
    seta = " -> " if canonico else " → "
    return "%s%s%s" % (tabela[origem], seta, tabela[destino])


def rotulo_classe(dominio: str, cod: int, canonico: bool = False) -> str:
    if dominio == "transicao":
        return rotulo_transicao(cod, canonico=canonico)
    tabela = ROTULO_CANONICO if canonico else ROTULO_EXIBICAO
    if int(cod) not in tabela:
        raise PipelineError("código de uso sem rótulo: %s" % cod)
    return tabela[int(cod)]


def carregar_paleta() -> dict:
    """Le paleta.json e valida formato e cobertura das classes publicadas."""
    if not ARQ_PALETA.exists():
        raise PipelineError("paleta ausente: %s" % ARQ_PALETA)
    with open(ARQ_PALETA, encoding="utf-8") as fh:
        bruta = json.load(fh)
    paleta = {}
    for chave, cor in bruta.items():
        if not isinstance(cor, str) or not RE_COR.match(cor):
            raise PipelineError("cor inválida em paleta.json: %s = %r" % (chave, cor))
        paleta[int(chave)] = cor.upper()
    faltando = [c for c in list(ROTULO_EXIBICAO) + CODIGOS_TRANSICAO
                if c not in paleta]
    if faltando:
        raise PipelineError("paleta.json sem cor para os códigos %s" % faltando)
    return paleta


# --- area geodesica -------------------------------------------------------


def area_celula_m2(transform, linha: int) -> float:
    """Area geodesica (m2) de uma celula da linha informada, em WGS84."""
    x0, y0 = transform * (0, linha)
    x1, y1 = transform * (1, linha + 1)
    area, _ = GEOD.polygon_area_perimeter([x0, x1, x1, x0], [y0, y0, y1, y1])
    return abs(area)


def areas_celula_por_linha(transform, altura: int) -> np.ndarray:
    """Vetor com a area geodesica (m2) da celula de cada linha do raster."""
    return np.array([area_celula_m2(transform, i) for i in range(int(altura))],
                    dtype="float64")


def ha_de_mascara(mascara: np.ndarray, areas_linha: np.ndarray) -> float:
    """Hectares de uma mascara booleana: pixels por linha x area da celula da linha."""
    return float((mascara.sum(axis=1) * areas_linha).sum() / 10000.0)


def arredondar_coords(geometria, casas: int = CASAS_COORD):
    """Arredonda todas as coordenadas de uma geometria para 'casas' decimais."""
    import shapely  # import local: config nao depende de shapely em tempo de carga

    return shapely.transform(geometria, lambda coords: np.round(coords, casas))


def area_geodesica_ha(geometria) -> float:
    """Area geodesica (ha) de uma geometria em EPSG:4326."""
    area, _ = GEOD.geometry_area_perimeter(geometria)
    return abs(area) / 10000.0


def num(valor: float, casas: int = 4) -> str:
    """Formata numero em pt-BR (milhar '.', decimal ',')."""
    texto = ("{:,.%df}" % casas).format(float(valor))
    return texto.replace(",", "\x00").replace(".", ",").replace("\x00", ".")


# A checagem de origem roda na importacao: nenhuma etapa deve comecar a
# escrever se o acervo nao esta onde config.py diz que esta (achado 3).
try:
    checar_origens()
except PipelineError as _erro:   # pragma: no cover - ambiente quebrado
    sys.stderr.write("ERRO: %s\n" % _erro)
    raise SystemExit(2)
