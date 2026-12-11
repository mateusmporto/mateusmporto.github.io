# -*- coding: utf-8 -*-
"""Paleta e separacao de cores (ΔE CIE76)."""

from __future__ import annotations

import itertools
import json

import pytest

import apoio
from apoio import cfg

modulo06 = apoio.carregar_script("06_relatorio.py")

PARES_ESPERADOS = [(25, 35, 15.0), (23, 43, 19.3), (35, 45, 22.4),
                   (33, 44, 22.8), (15, 25, 24.6)]


def test_delta_e_dos_pares_do_design():
    assert modulo06.delta_e("#550000", "#8B1E3F") == pytest.approx(24.9, abs=0.1)
    assert modulo06.delta_e("#550000", "#B5295A") == pytest.approx(38.4, abs=0.1)
    assert modulo06.delta_e("#4C956C", "#2E5339") == pytest.approx(27.7, abs=0.1)


def test_delta_e_e_simetrico_e_nulo_na_diagonal():
    assert modulo06.delta_e("#B5295A", "#B5295A") == pytest.approx(0.0)
    assert modulo06.delta_e("#550000", "#B5295A") == \
        pytest.approx(modulo06.delta_e("#B5295A", "#550000"))


def test_delta_e_rejeita_cor_fora_do_formato():
    with pytest.raises(cfg.PipelineError):
        modulo06.delta_e("#B5295A", "B5295A")
    with pytest.raises(cfg.PipelineError):
        modulo06.delta_e("#B5295A", "#GGGGGG")


def test_lab_do_branco_e_do_preto():
    claro, a_claro, b_claro = modulo06.para_lab("#FFFFFF")
    escuro, a_escuro, b_escuro = modulo06.para_lab("#000000")
    assert claro == pytest.approx(100.0, abs=0.01)
    assert (a_claro, b_claro) == pytest.approx((0.0, 0.0), abs=0.01)
    assert escuro == pytest.approx(0.0, abs=0.01)
    assert (a_escuro, b_escuro) == pytest.approx((0.0, 0.0), abs=0.01)


def test_paleta_tem_a_cor_decidida_pelo_autor():
    with open(cfg.ARQ_PALETA, encoding="utf-8") as fh:
        bruta = json.load(fh)
    assert bruta["5"] == "#B5295A"
    paleta = cfg.carregar_paleta()
    assert paleta[5] == "#B5295A"
    assert paleta[1] == "#550000"
    assert set(paleta) == set(cfg.ROTULO_EXIBICAO) | set(cfg.CODIGOS_TRANSICAO)
    assert all(cfg.RE_COR.match(cor) for cor in paleta.values())


def test_paleta_de_uso_nao_tem_par_abaixo_de_25():
    paleta = cfg.carregar_paleta()
    uso = {c: paleta[c] for c in cfg.ROTULO_EXIBICAO}
    assert modulo06.pares_abaixo(uso) == []
    minimo = min(modulo06.delta_e(uso[a], uso[b])
                 for a, b in itertools.combinations(sorted(uso), 2))
    assert minimo == pytest.approx(27.7, abs=0.1)


def test_paleta_de_transicoes_tem_exatamente_os_cinco_pares_relatados():
    paleta = cfg.carregar_paleta()
    transicoes = {c: paleta[c] for c in cfg.CODIGOS_TRANSICAO}
    achados = modulo06.pares_abaixo(transicoes)
    assert len(achados) == 5
    for (ea, eb, evalor), (a, b, valor) in zip(PARES_ESPERADOS, achados):
        assert (ea, eb) == (a, b)
        assert valor == pytest.approx(evalor, abs=0.1)


def test_matriz_cobre_todos_os_pares():
    paleta = cfg.carregar_paleta()
    uso = {c: paleta[c] for c in cfg.ROTULO_EXIBICAO}
    transicoes = {c: paleta[c] for c in cfg.CODIGOS_TRANSICAO}
    assert len(list(itertools.combinations(uso, 2))) == 15
    assert len(list(itertools.combinations(transicoes, 2))) == 66


def test_contraste_contra_o_bege_da_carta():
    paleta = cfg.carregar_paleta()
    assert modulo06.delta_e(paleta[13], cfg.COR_BEGE_CARTA) == \
        pytest.approx(20.7, abs=0.1)
    assert modulo06.delta_e(paleta[33], cfg.COR_BEGE_CARTA) == \
        pytest.approx(24.2, abs=0.1)
