#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Executa o pipeline completo (etapas 01 a 06) na ordem, com inventario.

Antes e depois da execucao, captura o inventario recursivo (caminho relativo,
tamanho e mtime) dos TRES diretorios de origem lidos pelo projeto (achado 15):

  OBJETIVOA/classification/resultados/   (rasters e tabelas)
  dados/                                 (fontes auxiliares)
  OBJETIVOD/                             (export antigo, servido na verificacao)

Se algo mudou — inclusive um `.aux.xml` novo —, aborta imprimindo a lista de
diferencas. Os auxiliares preexistentes de 12/09
(`transicao_harm_1974_2025.tif.aux.xml` e `.tif.ovr`) devem continuar lá.

Aborta no primeiro erro fatal de etapa e imprime um resumo final.

Uso: cd /tmp && python3 <OBJETIVOD_WEB>/pipeline/executar.py
     (o CWD fora do projeto e deliberado: prova que os caminhos sao ancorados
      em Path(__file__).resolve().parent)
"""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as cfg
from config import PipelineError

ETAPAS = [
    "01_inspecionar.py",
    "02_areas_referencia.py",
    "03_vetorizar.py",
    "04_auxiliares.py",
    "05_legenda.py",
    "06_relatorio.py",
]


def inventariar(raiz: Path) -> dict:
    """Inventario recursivo: {caminho relativo: (bytes, mtime_ns)}."""
    if not raiz.is_dir():
        raise PipelineError("diretório de origem ausente: %s" % raiz)
    inventario = {}
    for caminho in sorted(raiz.rglob("*")):
        if caminho.is_dir():
            continue
        try:
            dados = caminho.stat()
        except OSError as erro:
            raise PipelineError("não foi possível inspecionar %s (%s)"
                                % (caminho, erro))
        inventario[str(caminho.relative_to(raiz))] = (dados.st_size,
                                                      dados.st_mtime_ns)
    return inventario


def diferencas(antes: dict, depois: dict) -> list[str]:
    saida = []
    for chave in sorted(set(depois) - set(antes)):
        saida.append("NOVO     %s (%d B)" % (chave, depois[chave][0]))
    for chave in sorted(set(antes) - set(depois)):
        saida.append("REMOVIDO %s" % chave)
    for chave in sorted(set(antes) & set(depois)):
        if antes[chave] != depois[chave]:
            saida.append("ALTERADO %s (%d B -> %d B)"
                         % (chave, antes[chave][0], depois[chave][0]))
    return saida


def conferir_preexistentes() -> None:
    for caminho in cfg.AUXILIARES_PREEXISTENTES:
        if not caminho.exists():
            raise PipelineError(
                "arquivo preexistente da origem desapareceu: %s (ele é de 12/09 "
                "e não deve ser apagado por este pipeline)" % caminho)


def rodar_etapa(nome: str) -> float:
    script = cfg.PIPELINE_DIR / nome
    if not script.exists():
        raise PipelineError("etapa ausente: %s" % script)
    inicio = time.monotonic()
    print("\n=== %s ===" % nome, flush=True)
    processo = subprocess.run([sys.executable, str(script)], check=False)
    duracao = time.monotonic() - inicio
    if processo.returncode != 0:
        raise PipelineError("etapa %s falhou com código %d; pipeline abortado"
                            % (nome, processo.returncode))
    return duracao


def main() -> int:
    cfg.garantir_diretorios()
    conferir_preexistentes()
    antes = {raiz: inventariar(raiz) for raiz in cfg.ORIGENS_SOMENTE_LEITURA}
    print("pipeline OBJETIVOD_WEB — destino de escrita: %s" % cfg.BASE_SAIDA)
    print("CWD: %s (irrelevante: todos os caminhos saem de %s)"
          % (Path.cwd(), cfg.PIPELINE_DIR))
    for raiz, inventario in antes.items():
        print("origem inventariada: %s (%d arquivos)" % (raiz, len(inventario)))

    duracoes = []
    for nome in ETAPAS:
        duracoes.append((nome, rodar_etapa(nome)))

    print("\n=== inventário da origem ===")
    problemas = []
    for raiz in cfg.ORIGENS_SOMENTE_LEITURA:
        depois = inventariar(raiz)
        mudancas = diferencas(antes[raiz], depois)
        if mudancas:
            problemas.append((raiz, mudancas))
        else:
            print("inventário da origem inalterado: %s (%d arquivos)"
                  % (raiz, len(depois)))
    conferir_preexistentes()
    if problemas:
        detalhe = "\n".join("%s:\n  %s" % (raiz, "\n  ".join(mudancas))
                            for raiz, mudancas in problemas)
        raise PipelineError("a origem mudou durante a execução (somente "
                            "leitura):\n%s" % detalhe)

    print("\n=== resumo ===")
    for nome, duracao in duracoes:
        print("  %-24s %6.1f s" % (nome, duracao))
    print("  %-24s %6.1f s" % ("total", sum(d for _, d in duracoes)))
    gerados = sorted(cfg.DIR_DADOS_SITE.glob("*.js"))
    for caminho in gerados:
        print("  dados/%-26s %9.1f KB"
              % (caminho.name, caminho.stat().st_size / 1024.0))
    for caminho in (cfg.DOC_INSPECAO, cfg.DOC_CONFERENCIA, cfg.ARQ_AREAS):
        print("  %-32s %9.1f KB"
              % (caminho.relative_to(cfg.BASE_SAIDA),
                 caminho.stat().st_size / 1024.0))
    esperados = {"legenda.js"} | {"%s.js" % nome for nome in cfg.GLOBAL_POR_CAMADA}
    faltando = esperados - {c.name for c in gerados}
    if faltando:
        raise PipelineError("arquivos de dados não gerados: %s"
                            % sorted(faltando))
    print("\npipeline concluído: %d arquivos em dados/, %d etapas, nenhuma "
          "alteração na origem." % (len(gerados), len(ETAPAS)))
    return 0


if __name__ == "__main__":
    raise SystemExit(cfg.executar(main))
