# -*- coding: utf-8 -*-
"""Integracao: uma execucao completa do pipeline e o que ela produziu."""

from __future__ import annotations

import hashlib
import re

import pytest
from shapely.geometry import shape

import apoio
from apoio import cfg

TOL_HA_ABS = cfg.TOL_HA_ABS      # 0,1 ha  (pior caso medido: 0,0638 ha na classe 35)
TOL_HA_REL = cfg.TOL_HA_REL      # 0,001% da area da classe

ARQUIVOS_JS = ["legenda.js"] + ["%s.js" % nome for nome in cfg.GLOBAL_POR_CAMADA]

# Chaves de AA_LEGENDA que cada script do site lê (contrato da secao 7.3 visto
# do lado do consumidor).
CHAVES_LIDAS_NO_JS = {
    "legenda.js": ["camadas", "titulo", "totalHa", "classes", "grupos",
                   "cod", "rotulo", "cor", "areaHa", "pct", "grupo", "ordem",
                   "nome", "subtotalHa"],
    "popup.js": ["camadas", "titulo", "rotulo", "areaHa", "pct",
                 "origem", "destino"],
    "sobre.js": ["camadas", "titulo", "totalHa", "pegadaPx",
                 "metodoArea", "geradoEm"],
    "comparador.js": ["camadas", "totalHa"],
    "app.js": ["camadas", "titulo", "totalHa", "classes"],
}


# --- execucao ---------------------------------------------------------------


def test_executar_com_cwd_fora_do_projeto(execucao_completa):
    """Achado 3: nenhum caminho é relativo ao diretório de trabalho."""
    assert execucao_completa.returncode == 0, execucao_completa.stderr
    saida = execucao_completa.stdout
    assert saida.count("inventário da origem inalterado") == 3
    for raiz in cfg.ORIGENS_SOMENTE_LEITURA:
        assert str(raiz) in saida
    assert "pipeline concluído" in saida


def test_origem_sem_arquivo_novo(execucao_completa):
    assert execucao_completa.returncode == 0
    assert not list(cfg.DIR_USO.glob("*.aux.xml"))
    auxiliares = sorted(p.name for p in cfg.DIR_TRANSICOES.glob("*.aux.xml"))
    assert auxiliares == ["transicao_harm_1974_2025.tif.aux.xml"]
    for caminho in cfg.AUXILIARES_PREEXISTENTES:
        assert caminho.exists(), caminho


def test_projeto_sem_git():
    assert not (cfg.BASE_SAIDA / ".git").exists()
    assert not (cfg.BASE_SAIDA / ".gitignore").exists()


# --- arquivos gerados -------------------------------------------------------


def test_os_sete_arquivos_de_dados(execucao_completa):
    assert execucao_completa.returncode == 0
    presentes = sorted(p.name for p in apoio.DIR_DADOS.glob("*.js"))
    assert presentes == sorted(ARQUIVOS_JS)
    assert (apoio.DIR_DADOS / "limite_municipal.js").exists()
    assert not (apoio.DIR_DADOS / "limite.js").exists()
    assert not (apoio.DIR_DADOS / "geojson").exists()


def test_nenhum_js_comeca_com_bom(execucao_completa):
    assert execucao_completa.returncode == 0
    for nome in ARQUIVOS_JS:
        bruto = (apoio.DIR_DADOS / nome).read_bytes()
        assert not bruto.startswith(b"\xef\xbb\xbf"), nome
        assert bruto.decode("utf-8")


def test_arquivos_de_dados_sao_a_chave_do_registro(execucao_completa):
    """Achado 11: comparação de conjuntos com exclusão explícita da legenda."""
    assert execucao_completa.returncode == 0
    gerados = {p.name for p in apoio.DIR_DADOS.glob("*.js")}
    assert gerados - {"legenda.js"} == \
        {"%s.js" % nome for nome in cfg.GLOBAL_POR_CAMADA}


def test_cada_js_atribui_a_global_declarada(execucao_completa):
    assert execucao_completa.returncode == 0
    for nome, glob in cfg.GLOBAL_POR_CAMADA.items():
        lido, colecao = apoio.ler_js(apoio.DIR_DADOS / ("%s.js" % nome))
        assert lido == glob, nome
        assert colecao["type"] == "FeatureCollection"
        assert colecao["features"]


@pytest.mark.parametrize("nome", sorted(cfg.TAMANHOS_ESPERADOS_KB))
def test_tamanho_dentro_de_25_porcento(nome, execucao_completa):
    assert execucao_completa.returncode == 0
    esperado = cfg.TAMANHOS_ESPERADOS_KB[nome]
    medido = (apoio.DIR_DADOS / ("%s.js" % nome)).stat().st_size / 1024.0
    assert abs(medido - esperado) <= cfg.TOL_TAMANHO * esperado, \
        "%s: %.1f KB contra %.1f KB esperados" % (nome, medido, esperado)


def test_identificador_limite_municipal_e_unico():
    """Achado 4: a mesma chave em FONTES_AUX, no arquivo e no registro."""
    assert "limite_municipal" in cfg.FONTES_AUX
    assert "limite_municipal" in cfg.GLOBAL_POR_CAMADA
    assert set(cfg.FONTES_AUX) == set(cfg.GLOBAL_POR_CAMADA) - \
        set(cfg.CAMADAS_TEMATICAS)


# --- coerencia entre dados e legenda ---------------------------------------


def test_codigos_dos_dados_e_da_legenda_coincidem(legenda):
    for nome in cfg.CAMADAS_TEMATICAS:
        _, colecao = apoio.ler_js(apoio.DIR_DADOS / ("%s.js" % nome))
        dos_dados = {f["properties"]["cod"] for f in colecao["features"]}
        da_legenda = {c["cod"] for c in legenda["camadas"][nome]["classes"]}
        assert dos_dados == da_legenda, nome


def test_area_da_geometria_bate_com_a_legenda(legenda):
    """Tolerância composta: a geometria publicada é a arredondada (seção 5.1)."""
    piores = {}
    for nome in cfg.CAMADAS_TEMATICAS:
        _, colecao = apoio.ler_js(apoio.DIR_DADOS / ("%s.js" % nome))
        da_legenda = {c["cod"]: c["areaHa"]
                      for c in legenda["camadas"][nome]["classes"]}
        for feicao in colecao["features"]:
            cod = feicao["properties"]["cod"]
            area_js = cfg.area_geodesica_ha(shape(feicao["geometry"]))
            area_legenda = da_legenda[cod]
            limite = max(TOL_HA_ABS, TOL_HA_REL * area_legenda)
            diferenca = abs(area_js - area_legenda)
            piores[(nome, cod)] = diferenca
            assert diferenca <= limite, \
                "%s cod %s: %.4f ha de diferença (limite %.4f)" % (
                    nome, cod, diferenca, limite)
    assert max(piores.values()) <= 0.0638 + 1e-4


def test_validador_por_camada_aceita_os_arquivos_publicados(legenda):
    codigos = {nome: {c["cod"] for c in camada["classes"]}
               for nome, camada in legenda["camadas"].items()}
    for nome in cfg.GLOBAL_POR_CAMADA:
        _, colecao = apoio.ler_js(apoio.DIR_DADOS / ("%s.js" % nome))
        problemas = apoio.validar_colecao(nome, colecao,
                                          codigos_legenda=codigos.get(nome))
        assert problemas == [], (nome, problemas[:5])


def test_coordenadas_dentro_da_extensao_com_folga(execucao_completa):
    assert execucao_completa.returncode == 0
    x0, y0, x1, y1 = cfg.EXTENSAO_4326
    folga = 0.01
    for nome in cfg.GLOBAL_POR_CAMADA:
        _, colecao = apoio.ler_js(apoio.DIR_DADOS / ("%s.js" % nome))
        limites = shape(colecao["features"][0]["geometry"]).bounds
        assert limites[0] >= x0 - folga and limites[1] >= y0 - folga, nome
        assert limites[2] <= x1 + folga and limites[3] <= y1 + folga, nome


def test_relatorios_gerados(execucao_completa):
    assert execucao_completa.returncode == 0
    inspecao = cfg.DOC_INSPECAO.read_text(encoding="utf-8")
    assert "83.125" in inspecao
    assert "| `transicao_uso_1974_2025.tif` | 0 |" in inspecao
    conferencia = cfg.DOC_CONFERENCIA.read_text(encoding="utf-8")
    for trecho in ("Método de cálculo de área", "31.348,6280",
                   "Separação de cores", "nenhuma cor foi alterada",
                   "sem sieve e sem simplificação", "-0,0672",
                   "não são comparáveis entre si", "249,6 km",
                   "não existe saída `--geojson`", "38,4", "27,7", "24,9"):
        assert trecho in conferencia, trecho


# --- pontos da aplicação (obrigatórios desde a FEAT-002) -------------------


def test_registro_do_js_bate_com_os_arquivos_gerados():
    texto = (apoio.DIR_JS / "dados.js").read_text(encoding="utf-8")
    bloco = re.search(r"REGISTRO\s*=\s*\{(.*?)\}", texto, re.S)
    assert bloco, "AA.dados.REGISTRO não encontrado em js/dados.js"
    pares = dict(re.findall(r"(\w+)\s*:\s*[\"'](AA_DADOS_\w+)[\"']",
                            bloco.group(1)))
    assert pares == cfg.GLOBAL_POR_CAMADA


def test_referencias_do_estado_usam_as_chaves_de_fontes_aux():
    texto = (apoio.DIR_JS / "app.js").read_text(encoding="utf-8")
    bloco = re.search(r"referencias\s*:\s*\{(.*?)\}", texto, re.S)
    assert bloco, "AA.estado.referencias não encontrado em js/app.js"
    chaves = set(re.findall(r"(\w+)\s*:", bloco.group(1)))
    assert chaves == set(cfg.FONTES_AUX)


def test_index_declara_utf8_e_portugues():
    texto = apoio.INDEX_HTML.read_text(encoding="utf-8")
    assert re.search(r'<meta\s+charset="utf-8"', texto, re.I)
    assert 'lang="pt-BR"' in texto


def test_index_carrega_os_scripts_na_ordem_fixa():
    """Ordem da seção 8: vendor → legenda → formato → … → app."""
    texto = apoio.INDEX_HTML.read_text(encoding="utf-8")
    encontrados = re.findall(r'<script src="\./([^"]+)"></script>', texto)
    assert encontrados == [
        "vendor/ol-10.11.0/ol.js",
        "dados/legenda.js",
        "js/formato.js",
        "js/dados.js",
        "js/mapa.js",
        "js/camadas.js",
        "js/legenda.js",
        "js/comparador.js",
        "js/popup.js",
        "js/sobre.js",
        "js/app.js",
    ]


def test_esquema_do_js_espelha_o_validador_python():
    """Achado 1: a validação é por camada, e as auxiliares não têm cod."""
    texto = (apoio.DIR_JS / "dados.js").read_text(encoding="utf-8")
    bloco = re.search(r"ESQUEMA\s*=\s*\{(.*?)\n  \};", texto, re.S)
    assert bloco, "AA.dados.ESQUEMA não encontrado em js/dados.js"

    linhas = {}
    for linha in bloco.group(1).splitlines():
        achado = re.match(r"\s*(\w+)\s*:\s*\{(.*)", linha)
        if achado:
            linhas[achado.group(1)] = achado.group(2)
    assert set(linhas) == set(apoio.ESQUEMA), sorted(linhas)

    for nome in cfg.CAMADAS_TEMATICAS:
        assert "cod" in linhas[nome], nome
    assert "nome" in linhas["drenagem"] and "ordem" in linhas["drenagem"]
    assert "sigla" in linhas["rodovias"] and "pav" in linhas["rodovias"]
    assert "cod" not in linhas["drenagem"]
    assert "cod" not in linhas["rodovias"]
    assert "cod" not in linhas["limite_municipal"]


def test_vendor_conferido_por_sha256():
    vendor = cfg.BASE_SAIDA / "vendor" / "ol-10.11.0"
    somas = (vendor / "SHA256SUMS").read_text(encoding="utf-8").split()
    esperado = dict(zip(somas[1::2], somas[0::2]))
    assert set(esperado) == {"ol.js", "ol.css", "LICENSE.md"}
    for nome, soma in esperado.items():
        medido = hashlib.sha256((vendor / nome).read_bytes()).hexdigest()
        assert medido == soma, nome
    origem = (vendor / "ORIGEM.md").read_text(encoding="utf-8")
    for soma in esperado.values():
        assert soma in origem


def test_css_sem_cor_de_classe(legenda):
    """A cor de cada classe tem origem única: AA_LEGENDA."""
    css = (cfg.BASE_SAIDA / "css" / "app.css").read_text(encoding="utf-8")
    for camada in legenda["camadas"].values():
        for classe in camada["classes"]:
            assert classe["cor"].upper() not in css.upper(), classe["cor"]


def test_nenhum_caminho_de_recurso_absoluto():
    alvos = [apoio.INDEX_HTML]
    alvos += sorted((cfg.BASE_SAIDA / "css").glob("*.css"))
    alvos += sorted(apoio.DIR_JS.glob("*.js"))
    padrao = re.compile(r'(?:src|href)="/|url\(/|fetch\(["\']/')
    for caminho in alvos:
        assert not padrao.search(caminho.read_text(encoding="utf-8")), caminho


def test_contrato_da_legenda_cobre_as_chaves_lidas_pelo_js(legenda):
    """Contrato de AA_LEGENDA nas duas direções: 05_legenda.py × js/*.js.

    O Python já fixa as chaves emitidas (test_legenda.py). O que faltava era
    amarrar o consumidor: toda chave que um script do site lê precisa existir
    no arquivo gerado, e toda chave emitida precisa ter leitor.
    """
    emitidas = set(legenda)
    for camada in legenda["camadas"].values():
        emitidas |= set(camada)
        for classe in camada["classes"]:
            emitidas |= set(classe)
        for grupo in camada.get("grupos", []):
            emitidas |= set(grupo)

    lidas = set()
    for arquivo, chaves in CHAVES_LIDAS_NO_JS.items():
        texto = (apoio.DIR_JS / arquivo).read_text(encoding="utf-8")
        for chave in chaves:
            assert chave in emitidas, \
                "js/%s lê AA_LEGENDA.%s, que o pipeline não emite" % (arquivo,
                                                                      chave)
            assert re.search(r"\b%s\b" % chave, texto), (arquivo, chave)
        lidas |= set(chaves)
    assert emitidas == lidas, \
        "chaves emitidas sem leitor no site: %s" % sorted(emitidas - lidas)


def test_nota_de_metodo_da_legenda_e_a_mesma_do_pipeline():
    """A frase do rodapé da legenda não cabe no contrato (raiz de 3 chaves),
    então existe nos dois lados; aqui elas são amarradas uma à outra."""
    texto = (apoio.DIR_JS / "legenda.js").read_text(encoding="utf-8")
    bloco = re.search(r"FRASE_METODO\s*=\s*(.*?);\s*\n", texto, re.S)
    assert bloco, "FRASE_METODO não encontrada em js/legenda.js"
    frase = "".join(re.findall(r'"([^"]*)"', bloco.group(1)))
    assert frase == cfg.NOTA_METODO_LEGENDA


def test_atributos_gravados_sao_exatamente_os_do_esquema(execucao_completa):
    """ESQUEMA × o que 04_auxiliares.py (e 03_vetorizar.py) gravam de fato.

    `opc` só é conferido quando a chave está presente, então renomear um
    atributo na origem passaria calado pelo validador: o estilo da drenagem
    ficaria sem `ordem` e o das rodovias sem `pav`, sem erro algum no console.
    """
    assert execucao_completa.returncode == 0
    for nome, esquema in apoio.ESQUEMA.items():
        esperadas = set(esquema["obrig"]) | set(esquema["opc"])
        _, colecao = apoio.ler_js(apoio.DIR_DADOS / ("%s.js" % nome))
        for indice, feicao in enumerate(colecao["features"]):
            presentes = set(feicao.get("properties") or {})
            assert presentes == esperadas, (nome, indice, sorted(presentes))


def test_valores_discriminados_pelos_estilos_existem_nos_dados(execucao_completa):
    """Os estilos de referência comparam valores de texto literais; se a
    origem mudar a grafia, a rodovia não pavimentada perde o tracejado e o
    rótulo desaparece — sem erro visível."""
    assert execucao_completa.returncode == 0
    camadas_js = (apoio.DIR_JS / "camadas.js").read_text(encoding="utf-8")

    _, rodovias = apoio.ler_js(apoio.DIR_DADOS / "rodovias.js")
    props = [f["properties"] for f in rodovias["features"]]
    for chave, valor in (("classe", "Rodovia"), ("pav", "Não Pavimentada")):
        assert '"%s"' % valor in camadas_js, valor
        assert any(p[chave] == valor for p in props), (chave, valor)
    assert any(p["sigla"] for p in props), "nenhuma sigla para rotular"

    _, drenagem = apoio.ler_js(apoio.DIR_DADOS / "drenagem.js")
    assert any(f["properties"]["nome"] for f in drenagem["features"]), \
        "nenhum curso nomeado para rotular"


def test_ids_de_camada_sao_os_mesmos_do_registro_e_dos_controles():
    """Fecha a cadeia arquivo → global → id de camada → chave de estado →
    controle do painel (achado 4, `limite_municipal` em todos os pontos)."""
    camadas_js = (apoio.DIR_JS / "camadas.js").read_text(encoding="utf-8")
    bloco = re.search(r"CAMADAS_TEMATICAS\s*=\s*\[(.*?)\]", camadas_js, re.S)
    assert bloco, "CAMADAS_TEMATICAS não encontrada em js/camadas.js"
    assert tuple(re.findall(r'"([^"]+)"', bloco.group(1))) == \
        cfg.CAMADAS_TEMATICAS
    auxiliares = set(re.findall(r"porId\.(\w+)\s*=", camadas_js))
    assert auxiliares == set(cfg.FONTES_AUX)

    html = apoio.INDEX_HTML.read_text(encoding="utf-8")
    radios = re.findall(r'name="aa-camada" value="([^"]+)"', html)
    assert radios == list(cfg.CAMADAS_TEMATICAS) + ["comparar"]
    assert set(re.findall(r'data-ref="([^"]+)"', html)) == set(cfg.FONTES_AUX)


def test_enquadrar_usa_a_extensao_do_raster():
    """Seção 7.1: `view.fit(extensaoDoRaster, …)`.

    São duas caixas com papéis diferentes e o valor do raster vem do pipeline
    (`config.EXTENSAO_4326`): a caixa larga limita o pan, a do raster enquadra.
    Trocá-las enquadra o dado num quadro 1,43× mais largo e 1,66× mais alto que
    ele.
    """
    texto = (apoio.DIR_JS / "mapa.js").read_text(encoding="utf-8")

    def extensao(nome):
        bloco = re.search(r"var %s\s*=\s*\[(.*?)\]" % nome, texto, re.S)
        assert bloco, "%s não encontrada em js/mapa.js" % nome
        return tuple(float(v) for v in bloco.group(1).split(","))

    assert extensao("EXTENSAO_DADO_4326") == cfg.EXTENSAO_4326
    assert extensao("EXTENSAO_4326") == (-50.36, -21.76, -50.01, -21.47)
    assert re.search(r"vista\.fit\(EXTENSAO_DADO_3857", texto)
    assert re.search(r"ZoomToExtent\(\{\s*extent:\s*EXTENSAO_DADO_3857", texto)
    assert re.search(r"extent:\s*EXTENSAO_3857", texto), \
        "a View deve manter a caixa larga como restrição de pan"


def test_maxzoom_definido_apenas_em_mapa_js():
    arquivos = sorted(apoio.DIR_JS.glob("*.js")) + [apoio.INDEX_HTML]
    com_maxzoom = [p.name for p in arquivos
                   if "maxZoom" in p.read_text(encoding="utf-8")]
    assert com_maxzoom == ["mapa.js"]
    mapa = (apoio.DIR_JS / "mapa.js").read_text(encoding="utf-8")
    assert re.search(r"maxZoom:\s*16", mapa)
