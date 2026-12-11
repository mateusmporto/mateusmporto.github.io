# -*- coding: utf-8 -*-
"""Apoio aos testes do pipeline.

Os scripts numerados (01_..06_) nao podem ser importados com `import` porque o
nome comeca por digito; sao carregados por importlib
(`spec_from_file_location`) — PROBLEMA 2 do plano de implementacao.

Aqui tambem fica o validador Python que espelha o `AA.dados.ESQUEMA` do site
(achado 1: a validacao e POR CAMADA; as auxiliares nao tem `cod`).
"""

from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

PIPELINE_DIR = Path(__file__).resolve().parent.parent
BASE_SAIDA = PIPELINE_DIR.parent
DIR_DADOS = BASE_SAIDA / "dados"
DIR_JS = BASE_SAIDA / "js"
INDEX_HTML = BASE_SAIDA / "index.html"

if str(PIPELINE_DIR) not in sys.path:
    sys.path.insert(0, str(PIPELINE_DIR))

import config as cfg  # noqa: E402  (depende do sys.path acima)

_CARREGADOS: dict[str, object] = {}


def carregar_script(nome: str):
    """Carrega um script numerado do pipeline como modulo (cacheado)."""
    if nome in _CARREGADOS:
        return _CARREGADOS[nome]
    caminho = PIPELINE_DIR / nome
    assert caminho.exists(), "script ausente: %s" % caminho
    apelido = "pipeline_" + re.sub(r"\W", "_", nome)
    spec = importlib.util.spec_from_file_location(apelido, caminho)
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[apelido] = modulo
    spec.loader.exec_module(modulo)
    _CARREGADOS[nome] = modulo
    return modulo


# --- leitura dos .js gerados ------------------------------------------------

_ATRIBUICAO = re.compile(r"window\.(AA_[A-Z0-9_]+)\s*=\s*", re.S)


def ler_js(caminho: Path) -> tuple[str, dict]:
    """Devolve (nome da global, objeto) de um dados/*.js gerado."""
    texto = Path(caminho).read_text(encoding="utf-8")
    assert not texto.startswith("\ufeff"), "%s começa com BOM" % caminho
    achado = _ATRIBUICAO.search(texto)
    assert achado, "%s não atribui a uma global AA_*" % caminho
    corpo = texto[achado.end():].strip()
    assert corpo.endswith(";"), "%s não termina com ';'" % caminho
    return achado.group(1), json.loads(corpo[:-1])


def ler_legenda() -> dict:
    nome, objeto = ler_js(DIR_DADOS / "legenda.js")
    assert nome == cfg.GLOBAL_LEGENDA
    return objeto


# --- validador espelhando AA.dados.ESQUEMA (achado 1) ----------------------

ESQUEMA = {
    "uso_1974": {"obrig": {"cod": "int"}, "opc": {}},
    "uso_2025": {"obrig": {"cod": "int"}, "opc": {}},
    "transicao_1974_2025": {"obrig": {"cod": "int"}, "opc": {}},
    "drenagem": {"obrig": {}, "opc": {"nome": "str", "ordem": "int"}},
    "rodovias": {"obrig": {},
                 "opc": {"sigla": "str", "classe": "str", "pav": "str"}},
    "limite_municipal": {"obrig": {}, "opc": {}},
}

_TIPOS = {"int": int, "str": str}


def validar_colecao(nome: str, colecao, codigos_legenda=None) -> list[str]:
    """Devolve a lista de problemas; vazia significa coleção válida.

    Regra comum: objeto, type == 'FeatureCollection', features array nao vazio,
    geometria nao nula. Regra por camada: ESQUEMA[nome].
    """
    problemas = []
    if nome not in ESQUEMA:
        return ["camada desconhecida: %s" % nome]
    if not isinstance(colecao, dict):
        return ["coleção não é objeto"]
    if colecao.get("type") != "FeatureCollection":
        problemas.append("type != FeatureCollection")
    feicoes = colecao.get("features")
    if not isinstance(feicoes, list) or not feicoes:
        problemas.append("features ausente, não-array ou vazio")
        return problemas
    esquema = ESQUEMA[nome]
    for indice, feicao in enumerate(feicoes):
        if not isinstance(feicao, dict):
            problemas.append("feição %d não é objeto" % indice)
            continue
        if feicao.get("geometry") is None:
            problemas.append("feição %d sem geometria" % indice)
        props = feicao.get("properties") or {}
        for chave, tipo in esquema["obrig"].items():
            if chave not in props:
                problemas.append("feição %d sem %s" % (indice, chave))
            elif not isinstance(props[chave], _TIPOS[tipo]) or \
                    isinstance(props[chave], bool):
                problemas.append("feição %d: %s não é %s" % (indice, chave, tipo))
        for chave, tipo in esquema["opc"].items():
            if chave in props and not isinstance(props[chave], _TIPOS[tipo]):
                problemas.append("feição %d: %s não é %s" % (indice, chave, tipo))
        if nome == "drenagem" and "ordem" in props:
            ordem = props["ordem"]
            if not isinstance(ordem, int) or not (
                    cfg.ORDEM_STRAHLER_MIN <= ordem <= cfg.ORDEM_STRAHLER_MAX):
                problemas.append("feição %d: ordem %r fora de %d..%d"
                                 % (indice, ordem, cfg.ORDEM_STRAHLER_MIN,
                                    cfg.ORDEM_STRAHLER_MAX))
        if codigos_legenda is not None and "cod" in esquema["obrig"]:
            if props.get("cod") not in codigos_legenda:
                problemas.append("feição %d: cod %r sem entrada na legenda"
                                 % (indice, props.get("cod")))
    return problemas
