# -*- coding: utf-8 -*-
"""Fixtures compartilhadas dos testes do pipeline."""

from __future__ import annotations

import subprocess
import sys

import pytest

import apoio


@pytest.fixture(scope="session")
def execucao_completa():
    """Roda executar.py com CWD=/tmp uma vez por sessão (achado 3).

    Prova, de quebra, que nenhum caminho do pipeline depende do diretório de
    trabalho: /tmp não tem relação alguma com o projeto.
    """
    processo = subprocess.run(
        [sys.executable, str(apoio.PIPELINE_DIR / "executar.py")],
        cwd="/tmp", capture_output=True, text=True)
    return processo


@pytest.fixture(scope="session")
def legenda(execucao_completa):
    assert execucao_completa.returncode == 0, execucao_completa.stderr
    return apoio.ler_legenda()


@pytest.fixture(scope="session")
def areas(execucao_completa):
    assert execucao_completa.returncode == 0, execucao_completa.stderr
    return apoio.cfg.ler_json(apoio.cfg.ARQ_AREAS, "02_areas_referencia.py")
