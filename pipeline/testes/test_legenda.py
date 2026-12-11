# -*- coding: utf-8 -*-
"""Contrato de dados/legenda.js, rotulos e validador por camada (achado 1)."""

from __future__ import annotations

import pytest

import apoio
from apoio import cfg

modulo05 = apoio.carregar_script("05_legenda.py")

CHAVES_RAIZ = {"geradoEm", "metodoArea", "camadas"}
CHAVES_CAMADA = {"titulo", "totalHa", "pegadaPx", "classes"}
CHAVES_CLASSE = {"cod", "rotulo", "cor", "areaHa", "pct", "grupo", "ordem"}
CHAVES_CLASSE_TRANSICAO = CHAVES_CLASSE | {"origem", "destino"}
CHAVES_GRUPO = {"nome", "subtotalHa", "pct", "ordem"}


# --- contrato camelCase da secao 7.3 (estendido com grupos) -----------------


def test_chaves_da_raiz(legenda):
    assert set(legenda) == CHAVES_RAIZ
    assert set(legenda["camadas"]) == set(cfg.CAMADAS_TEMATICAS)
    assert legenda["metodoArea"] == cfg.METODO_AREA
    assert len(legenda["geradoEm"]) == 10


def test_chaves_das_camadas_e_das_classes(legenda):
    for nome, camada in legenda["camadas"].items():
        esperadas = CHAVES_CAMADA | ({"grupos"}
                                     if nome == "transicao_1974_2025" else set())
        assert set(camada) == esperadas, nome
        for classe in camada["classes"]:
            esperadas_classe = (CHAVES_CLASSE_TRANSICAO
                                if nome == "transicao_1974_2025"
                                else CHAVES_CLASSE)
            assert set(classe) == esperadas_classe, (nome, classe["cod"])
            assert isinstance(classe["cod"], int)
            assert classe["rotulo"]
            assert cfg.RE_COR.match(classe["cor"])
            assert classe["areaHa"] > 0
            assert 0 <= classe["pct"] <= 100
            assert isinstance(classe["ordem"], int)


def test_contagem_de_classes_e_cor_do_autor(legenda):
    camadas = legenda["camadas"]
    assert len(camadas["uso_1974"]["classes"]) == 5
    assert len(camadas["uso_2025"]["classes"]) == 3
    assert len(camadas["transicao_1974_2025"]["classes"]) == 12
    cor5 = {c["cod"]: c["cor"] for c in camadas["uso_2025"]["classes"]}[5]
    assert cor5 == "#B5295A"


def test_totais_das_camadas(legenda):
    camadas = legenda["camadas"]
    assert camadas["uso_1974"]["totalHa"] == pytest.approx(31819.3650, abs=1e-4)
    assert camadas["uso_2025"]["totalHa"] == pytest.approx(31548.4543, abs=1e-4)
    assert camadas["transicao_1974_2025"]["totalHa"] == \
        pytest.approx(31348.6280, abs=1e-4)
    for camada in camadas.values():
        soma = sum(c["areaHa"] for c in camada["classes"])
        assert soma == pytest.approx(camada["totalHa"], abs=0.01)


def test_areas_por_classe_de_1974(legenda):
    por_cod = {c["cod"]: c["areaHa"]
               for c in legenda["camadas"]["uso_1974"]["classes"]}
    assert por_cod == pytest.approx({1: 8712.6119, 2: 3145.8531, 3: 18441.9099,
                                     4: 1401.4900, 0: 117.5000}, abs=1e-4)


def test_ordem_por_area_decrescente(legenda):
    uso = legenda["camadas"]["uso_1974"]["classes"]
    assert [c["ordem"] for c in uso] == [1, 2, 3, 4, 5]
    assert uso == sorted(uso, key=lambda c: (-c["areaHa"], c["cod"]))
    transicoes = legenda["camadas"]["transicao_1974_2025"]
    for grupo in transicoes["grupos"]:
        do_grupo = [c for c in transicoes["classes"]
                    if c["grupo"] == grupo["nome"]]
        assert [c["ordem"] for c in do_grupo] == list(range(1, len(do_grupo) + 1))
        assert do_grupo == sorted(do_grupo, key=lambda c: (-c["areaHa"], c["cod"]))


# --- subtotais de grupo emitidos pelo Python (achado 9) ---------------------


def test_grupos_na_ordem_declarada(legenda):
    grupos = legenda["camadas"]["transicao_1974_2025"]["grupos"]
    assert [g["nome"] for g in grupos] == cfg.GRUPOS_ORDEM
    assert [g["ordem"] for g in grupos] == [1, 2, 3, 4]
    for grupo in grupos:
        assert set(grupo) == CHAVES_GRUPO


def test_subtotal_de_grupo_e_a_soma_das_classes(legenda):
    camada = legenda["camadas"]["transicao_1974_2025"]
    for grupo in camada["grupos"]:
        soma = sum(c["areaHa"] for c in camada["classes"]
                   if c["grupo"] == grupo["nome"])
        assert grupo["subtotalHa"] == pytest.approx(soma, abs=0.0001)
        assert grupo["pct"] == pytest.approx(
            soma / camada["totalHa"] * 100.0, abs=0.01)
    total = sum(g["subtotalHa"] for g in camada["grupos"])
    assert total == pytest.approx(31348.6280, abs=0.0001)


def test_toda_classe_de_transicao_tem_grupo_e_digitos(legenda):
    for classe in legenda["camadas"]["transicao_1974_2025"]["classes"]:
        assert classe["grupo"] in cfg.GRUPOS_ORDEM
        assert classe["cod"] == classe["origem"] * 10 + classe["destino"]
    for nome in ("uso_1974", "uso_2025"):
        assert all(c["grupo"] is None
                   for c in legenda["camadas"][nome]["classes"])


def test_contrato_reprovaria_chave_fora_do_padrao(areas):
    paleta = cfg.carregar_paleta()
    montada = modulo05.montar(areas, paleta)
    montada["camadas"]["uso_1974"]["total_ha"] = 1   # snake_case nao existe
    with pytest.raises(cfg.PipelineError):
        modulo05.conferir_contrato(montada)


# --- arquivo gravado --------------------------------------------------------


def test_arquivo_sem_bom_e_com_acentos(legenda):
    caminho = apoio.DIR_DADOS / "legenda.js"
    bruto = caminho.read_bytes()
    assert not bruto.startswith(b"\xef\xbb\xbf")
    texto = bruto.decode("utf-8")
    assert "window.AA_LEGENDA" in texto
    assert "Cultivos temporários" in texto
    assert "Uso e ocupação — 1974" in texto
    assert "Transição compatibilizada — 1974 → 2025" in texto
    rotulos = {c["rotulo"] for camada in legenda["camadas"].values()
               for c in camada["classes"]}
    assert "Café → Ciclo sucroalcooleiro" in rotulos
    assert "Mascarado (urbano, água, área úmida)" in rotulos


# --- rotulos ----------------------------------------------------------------


def test_rotulo_dos_25_codigos_possiveis():
    for origem in range(1, 6):
        for destino in range(1, 6):
            cod = origem * 10 + destino
            assert cfg.decompor_transicao(cod) == (origem, destino)
            rotulo = cfg.rotulo_transicao(cod)
            assert rotulo == "%s → %s" % (cfg.ROTULO_EXIBICAO[origem],
                                          cfg.ROTULO_EXIBICAO[destino])
            canonico = cfg.rotulo_transicao(cod, canonico=True)
            assert canonico.startswith(cfg.ROTULO_CANONICO[origem])


@pytest.mark.parametrize("cod", [0, 6, 10, 16, 56, 61, 99, 100])
def test_codigo_de_transicao_invalido_levanta_erro(cod):
    with pytest.raises(cfg.PipelineError):
        cfg.decompor_transicao(cod)


def test_rotulo_de_uso_sem_entrada_levanta_erro():
    assert cfg.rotulo_classe("uso", 0) == "Mascarado (urbano, água, área úmida)"
    with pytest.raises(cfg.PipelineError):
        cfg.rotulo_classe("uso", 9)


# --- validador por camada, espelhando AA.dados.ESQUEMA (achado 1) ----------


def colecao(props: dict, tipo: str = "FeatureCollection"):
    return {"type": tipo,
            "features": [{"type": "Feature", "properties": props,
                          "geometry": {"type": "Point",
                                       "coordinates": [-50.2, -21.6]}}]}


def test_validador_aceita_tematica_com_cod():
    assert apoio.validar_colecao("uso_1974", colecao({"cod": 3})) == []


def test_validador_recusa_tematica_sem_cod():
    problemas = apoio.validar_colecao("uso_2025", colecao({}))
    assert any("sem cod" in p for p in problemas)
    problemas = apoio.validar_colecao("uso_2025", colecao({"cod": "3"}))
    assert any("cod não é int" in p for p in problemas)


def test_validador_aceita_auxiliares_sem_cod():
    """O ponto do achado 1: drenagem, rodovias e limite não têm cod."""
    assert apoio.validar_colecao("drenagem",
                                 colecao({"nome": "", "ordem": 1})) == []
    assert apoio.validar_colecao("rodovias",
                                 colecao({"sigla": "", "classe": "Rodovia",
                                          "pav": "Pavimentada"})) == []
    assert apoio.validar_colecao("limite_municipal", colecao({})) == []


def test_validador_recusa_ordem_fora_de_1_a_6():
    assert apoio.validar_colecao("drenagem", colecao({"ordem": 0}))
    assert apoio.validar_colecao("drenagem", colecao({"ordem": 7}))
    assert apoio.validar_colecao("drenagem", colecao({"ordem": None}))


def test_validador_recusa_casos_ruins():
    assert apoio.validar_colecao("uso_1974", {"features": []})
    assert apoio.validar_colecao("uso_1974", colecao({"cod": 3}, tipo="Feature"))
    sem_geometria = colecao({"cod": 3})
    sem_geometria["features"][0]["geometry"] = None
    assert any("sem geometria" in p
               for p in apoio.validar_colecao("uso_1974", sem_geometria))
    assert apoio.validar_colecao("uso_1974", "não é objeto")
    assert apoio.validar_colecao("camada_inexistente", colecao({"cod": 3}))


def test_validador_cruza_cod_com_a_legenda():
    problemas = apoio.validar_colecao("uso_1974", colecao({"cod": 99}),
                                      codigos_legenda={0, 1, 2, 3, 4})
    assert any("sem entrada na legenda" in p for p in problemas)
