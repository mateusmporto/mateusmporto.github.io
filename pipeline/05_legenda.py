#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Etapa 05 — legenda do site (dados/legenda.js).

Junta pipeline/saida/areas_referencia.json + pipeline/paleta.json + o dicionario
de rotulos de config.py e grava window.AA_LEGENDA no contrato camelCase da
secao 7.3, estendido com os subtotais de grupo das transicoes (achado 9 /
PROBLEMA 1 do plano): quem publica numero e o Python, nunca o JavaScript.

ordem = posicao por areaHa decrescente dentro da camada (uso) ou dentro do
grupo (transicoes), empate por cod crescente. Os grupos saem na sequencia de
GRUPOS_ORDEM (achado 8).

Saida: dados/legenda.js (UTF-8 sem BOM)
Uso:   python3 05_legenda.py        (de qualquer diretorio)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as cfg
from config import PipelineError

CHAVES_RAIZ = {"geradoEm", "metodoArea", "camadas"}
CHAVES_CAMADA = {"titulo", "totalHa", "pegadaPx", "classes"}
CHAVES_CLASSE = {"cod", "rotulo", "cor", "areaHa", "pct", "grupo", "ordem"}
CHAVES_CLASSE_TRANSICAO = CHAVES_CLASSE | {"origem", "destino"}
CHAVES_GRUPO = {"nome", "subtotalHa", "pct", "ordem"}


def ordenar(classes: list[dict]) -> list[dict]:
    """areaHa decrescente, empate por cod crescente."""
    return sorted(classes, key=lambda c: (-c["areaHa"], c["cod"]))


def montar_camada(nome: str, medida: dict, paleta: dict) -> dict:
    dominio = medida["dominio"]
    classes = []
    for item in medida["classes"]:
        cod = int(item["cod"])
        classe = {
            "cod": cod,
            "rotulo": cfg.rotulo_classe(dominio, cod),
            "cor": paleta[cod],
            "areaHa": round(float(item["ha"]), 4),
            "pct": round(float(item["pct"]), 2),
            "grupo": cfg.GRUPO_POR_CODIGO.get(cod) if dominio == "transicao" else None,
            "ordem": 0,
        }
        if dominio == "transicao":
            origem, destino = cfg.decompor_transicao(cod)
            classe["origem"] = origem
            classe["destino"] = destino
            if classe["grupo"] is None:
                raise PipelineError("código de transição %s sem grupo em "
                                    "GRUPO_POR_CODIGO" % cod)
        classes.append(classe)

    camada = {
        "titulo": medida["titulo"],
        "totalHa": round(float(medida["totalHa"]), 4),
        "pegadaPx": int(medida["pegadaPx"]),
        "classes": [],
    }

    if dominio != "transicao":
        for posicao, classe in enumerate(ordenar(classes), start=1):
            classe["ordem"] = posicao
            camada["classes"].append(classe)
        return camada

    # Transicoes: ordem dentro do grupo e subtotais emitidos aqui (achado 9).
    grupos = []
    for posicao_grupo, nome_grupo in enumerate(cfg.GRUPOS_ORDEM, start=1):
        do_grupo = ordenar([c for c in classes if c["grupo"] == nome_grupo])
        if not do_grupo:
            raise PipelineError("grupo sem classes: %s" % nome_grupo)
        for posicao, classe in enumerate(do_grupo, start=1):
            classe["ordem"] = posicao
            camada["classes"].append(classe)
        subtotal = round(sum(c["areaHa"] for c in do_grupo), 4)
        grupos.append({
            "nome": nome_grupo,
            "subtotalHa": subtotal,
            "pct": round(subtotal / camada["totalHa"] * 100.0, 2),
            "ordem": posicao_grupo,
        })
    sobrando = [c["cod"] for c in classes
                if c["grupo"] not in cfg.GRUPOS_ORDEM]
    if sobrando:
        raise PipelineError("classes fora de GRUPOS_ORDEM: %s" % sobrando)
    soma = round(sum(g["subtotalHa"] for g in grupos), 4)
    if abs(soma - camada["totalHa"]) > 0.0001:
        raise PipelineError("soma dos subtotais (%s ha) difere do total da "
                            "camada (%s ha)" % (cfg.num(soma),
                                                cfg.num(camada["totalHa"])))
    camada["grupos"] = grupos
    return camada


def conferir_contrato(legenda: dict) -> None:
    if set(legenda) != CHAVES_RAIZ:
        raise PipelineError("chaves da raiz de AA_LEGENDA fora do contrato: %s"
                            % sorted(set(legenda) ^ CHAVES_RAIZ))
    for nome, camada in legenda["camadas"].items():
        esperadas = set(CHAVES_CAMADA)
        if nome == "transicao_1974_2025":
            esperadas = esperadas | {"grupos"}
        if set(camada) != esperadas:
            raise PipelineError("chaves da camada %s fora do contrato: %s"
                                % (nome, sorted(set(camada) ^ esperadas)))
        for classe in camada["classes"]:
            esperadas_classe = (CHAVES_CLASSE_TRANSICAO
                                if nome == "transicao_1974_2025"
                                else CHAVES_CLASSE)
            if set(classe) != esperadas_classe:
                raise PipelineError(
                    "chaves da classe %s de %s fora do contrato: %s"
                    % (classe.get("cod"), nome,
                       sorted(set(classe) ^ esperadas_classe)))
            if not cfg.RE_COR.match(classe["cor"]):
                raise PipelineError("cor inválida na classe %s de %s: %r"
                                    % (classe["cod"], nome, classe["cor"]))
            if not 0.0 <= classe["pct"] <= 100.0:
                raise PipelineError("pct fora de [0, 100] na classe %s de %s"
                                    % (classe["cod"], nome))
        for grupo in camada.get("grupos", []):
            if set(grupo) != CHAVES_GRUPO:
                raise PipelineError("chaves do grupo %r fora do contrato: %s"
                                    % (grupo.get("nome"),
                                       sorted(set(grupo) ^ CHAVES_GRUPO)))


def montar(areas: dict, paleta: dict) -> dict:
    legenda = {
        "geradoEm": cfg.hoje(),
        "metodoArea": cfg.METODO_AREA,
        "camadas": {},
    }
    for nome in cfg.CAMADAS_TEMATICAS:
        if nome not in areas["camadas"]:
            raise PipelineError("areas_referencia.json sem a camada %s" % nome)
        legenda["camadas"][nome] = montar_camada(nome, areas["camadas"][nome],
                                                 paleta)
    conferir_contrato(legenda)
    return legenda


def main() -> int:
    cfg.garantir_diretorios()
    areas = cfg.ler_json(cfg.ARQ_AREAS, "02_areas_referencia.py")
    paleta = cfg.carregar_paleta()
    legenda = montar(areas, paleta)

    corpo = json.dumps(legenda, ensure_ascii=False, indent=2, allow_nan=False)
    texto = ("/* dados/legenda.js — gerado por pipeline/05_legenda.py em %s; "
             "não editar à mão.\n"
             "   Fonte única de cor, rótulo, hectare e subtotal do site. */\n"
             "window.%s = %s;\n" % (cfg.hoje(), cfg.GLOBAL_LEGENDA, corpo))
    destino = cfg.DIR_DADOS_SITE / "legenda.js"
    cfg.escrever_texto(destino, texto)

    for nome, camada in legenda["camadas"].items():
        grupos = camada.get("grupos")
        print("05_legenda: %-20s %2d classes, total %s ha%s"
              % (nome, len(camada["classes"]), cfg.num(camada["totalHa"]),
                 (", %d grupos" % len(grupos)) if grupos else ""))
    print("05_legenda: %s (%.1f KB)" % (destino, destino.stat().st_size / 1024.0))
    return 0


if __name__ == "__main__":
    raise SystemExit(cfg.executar(main))
