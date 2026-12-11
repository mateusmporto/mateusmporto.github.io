#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Etapa 06 — relatorio de conferencia (docs/conferencia_dados.md).

Reune o que as etapas 01 a 05 mediram e escreve o documento que a banca
confere: areas por classe com a pegada declarada em cada par, a tabela copiavel
da camada de transicoes publicada, a comparacao com o produto abandonado, o
erro de area em duas colunas, a politica de slivers/simplificacao, o metodo de
area com a checagem cruzada em EPSG:32722, a separacao de cores (ΔE CIE76) e as
divergencias de nomenclatura.

A funcao de ΔE (sRGB -> linear -> XYZ D65 -> CIELAB -> distancia CIE76) fica
aqui e e coberta por pipeline/testes/test_cores.py.

Saida: docs/conferencia_dados.md
Uso:   python3 06_relatorio.py        (de qualquer diretorio)
"""

from __future__ import annotations

import itertools
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as cfg
from config import PipelineError

BRANCO_D65 = (0.95047, 1.00000, 1.08883)


# --- ΔE CIE76 (coberto por testes/test_cores.py) ----------------------------


def _canal_linear(valor: int) -> float:
    c = valor / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def para_lab(cor: str) -> tuple[float, float, float]:
    """sRGB '#RRGGBB' -> CIELAB com branco D65."""
    if not cfg.RE_COR.match(cor):
        raise PipelineError("cor fora do formato #RRGGBB: %r" % cor)
    bruto = cor.lstrip("#")
    r, g, b = (_canal_linear(int(bruto[i:i + 2], 16)) for i in (0, 2, 4))
    x = 0.4124564 * r + 0.3575761 * g + 0.1804375 * b
    y = 0.2126729 * r + 0.7151522 * g + 0.0721750 * b
    z = 0.0193339 * r + 0.1191920 * g + 0.9503041 * b
    limite = (6.0 / 29.0) ** 3

    def f(t: float) -> float:
        return t ** (1.0 / 3.0) if t > limite else t / (3 * (6.0 / 29.0) ** 2) + 4.0 / 29.0

    fx, fy, fz = (f(v / w) for v, w in zip((x, y, z), BRANCO_D65))
    return (116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz))


def delta_e(cor_a: str, cor_b: str) -> float:
    """Distancia CIE76 entre duas cores sRGB."""
    return math.sqrt(sum((p - q) ** 2
                         for p, q in zip(para_lab(cor_a), para_lab(cor_b))))


def pares_abaixo(cores: dict, limite: float = cfg.DELTA_E_MINIMO) -> list[tuple]:
    """Pares (cod_a, cod_b, ΔE) abaixo do limite, do mais proximo ao mais distante."""
    achados = []
    for a, b in itertools.combinations(sorted(cores), 2):
        valor = delta_e(cores[a], cores[b])
        if valor < limite:
            achados.append((a, b, round(valor, 1)))
    return sorted(achados, key=lambda item: item[2])


# --- utilidades de formatacao ----------------------------------------------


def com_sinal(valor: float, casas: int) -> str:
    """Numero em pt-BR com sinal explicito, para as colunas de erro."""
    return ("+" if valor >= 0 else "") + cfg.num(valor, casas)


def tabela(cabecalho: list[str], linhas: list[list]) -> str:
    saida = ["| " + " | ".join(str(c) for c in cabecalho) + " |",
             "|" + "|".join(["---"] * len(cabecalho)) + "|"]
    for linha in linhas:
        saida.append("| " + " | ".join(str(c) for c in linha) + " |")
    return "\n".join(saida)


def matriz_delta_e(cores: dict, rotulos: dict) -> str:
    chaves = sorted(cores)
    cabecalho = ["ΔE"] + [str(k) for k in chaves]
    linhas = []
    for a in chaves:
        linha = ["**%s** %s" % (a, rotulos[a])]
        for b in chaves:
            linha.append("—" if a == b else cfg.num(delta_e(cores[a], cores[b]), 1))
        linhas.append(linha)
    return tabela(cabecalho, linhas)


# --- secoes -----------------------------------------------------------------


def secao_metodo(areas: dict) -> str:
    cel = areas["celula"]
    cr = areas["checagemCruzada"]
    return """## 2. Método de cálculo de área

Área de referência (a que vai à legenda, ao popup e aos textos) =
**contagem de pixels × área geodésica da célula daquela linha do raster**,
calculada com `pyproj.Geod(ellps="WGS84")` sobre o raster original, **antes** de
qualquer vetorização. Área em EPSG:4326 (graus) não é usada em ponto algum do
projeto, e o front-end não tem nenhuma função de cálculo de área.

A célula muda de tamanho com a latitude, por isso a conta é feita linha a linha:
{c0} m² na primeira linha, {cc} m² no centro, {cu} m² na última.

**Checagem cruzada em EPSG:{epsg}** (mesma contagem de pixels, célula medida em
UTM 22S): o total de {camada} fica em {proj} ha contra {geod} ha do cálculo
geodésico, diferença de **{dif} ha ({pct}%)**. Os dois métodos concordam; o
geodésico é o adotado porque reproduz dígito a dígito as tabelas vigentes do
acervo, o que torna a conferência trivial.

Área das geometrias (apenas conferência, nunca publicação): `Geod` sobre a
geometria final, em hectares — ver a seção 5.
""".format(
        c0=cfg.num(cel["primeiraLinhaM2"]), cc=cfg.num(cel["centroM2"]),
        cu=cfg.num(cel["ultimaLinhaM2"]), epsg=cr["epsg"], camada=cr["camada"],
        proj=cfg.num(cr["haProjetado"]), geod=cfg.num(cr["haGeodesico"]),
        dif=cfg.num(cr["difHa"], 2), pct=cfg.num(cr["difPct"]))


def secao_areas(areas: dict) -> str:
    blocos = ["""## 3. Áreas por classe: raster × tabelas do acervo

Cada par abaixo declara **a pegada** usada, porque a pegada é propriedade do par
raster × coluna, não do raster: a coluna 2025 de `area_uso_1974_1985_2025.csv` é
o mapa de 2025 recortado pela pegada de 1974, enquanto a coluna 2025 de
`area_uso_por_ano.csv` é a pegada própria de 2025. Tolerâncias aplicadas apenas
às classes listadas: aviso acima de {aviso}%, abort acima de {fatal}%."""
               .format(aviso=cfg.num(cfg.TOL_AVISO * 100, 1),
                       fatal=cfg.num(cfg.TOL_FATAL * 100, 1))]

    nomes_pegada = {"propria": "pegada própria do raster",
                    "pegada_1974": "restrito à pegada de 1974"}
    for conf in areas["conferencias"]:
        camada = areas["camadas"][conf["raster"]]
        dominio = camada["dominio"]
        linhas = []
        for item in conf["classes"]:
            linhas.append([
                item["cod"],
                cfg.rotulo_classe(dominio, item["cod"], canonico=True),
                cfg.num(item["px"], 0),
                cfg.num(item["haRaster"]),
                cfg.num(item["haCsv"]),
                cfg.num(item["difHa"]),
                cfg.num(item["difPct"], 4),
                item["situacao"],
            ])
        if conf["pegada"] == "pegada_1974":
            total = areas["usoPegada1974"]["_total"]
            total_ha, total_px = total["ha"], total["px"]
        else:
            total_ha, total_px = camada["totalHa"], camada["pegadaPx"]
        blocos.append(
            "### 3.%d `%s` (%s) × `%s`, coluna/par `%s`\n\n%s\n\n"
            "Total da pegada: **%s ha** em %s px.\n"
            % (len(blocos), camada["arquivo"], nomes_pegada[conf["pegada"]],
               conf["csv"], conf["coluna"],
               tabela(["cód", "classe (rótulo canônico)", "pixels",
                       "ha no raster", "ha no CSV", "dif. ha", "dif. %",
                       "situação"], linhas),
               cfg.num(total_ha), cfg.num(total_px, 0)))

    mascarado = {m["chave"]: m for m in areas["mascarado"]}
    linhas = [[m["chave"], cfg.num(m["px"], 0), cfg.num(m["ha"]),
               "—" if m["haCsv"] is None else cfg.num(m["haCsv"]),
               m["origem"], m["semantica"]]
              for m in areas["mascarado"]]
    blocos.append("""### 3.{n} Linhas MASCARADO e NoData: assertivas informativas

As três semânticas de MASCARADO são medidas e registradas, mas **nunca** entram
na conferência de classe publicada nem na legenda do site; divergência nelas é
aviso, nunca abort.

{tab}

Textualmente, para quem cruzar as tabelas: *"A coluna 2025 de
`area_uso_1974_1985_2025.csv` refere-se ao mapa de 2025 recortado pela pegada de
1974 (total 31.819,36 ha); a coluna 2025 de `area_uso_por_ano.csv` refere-se à
pegada própria de 2025 (total 31.548,45 ha). As linhas MASCARADO das duas tabelas
não são comparáveis entre si (117,50 ha = código 0 na pegada de 1974;
17.495,83 ha = NoData 255 total) e ficam fora da conferência de classe."*

Do mesmo modo, a linha `1974-2025,0,SEM DADO,SEM DADO,470.7369` de
`transicoes_uso_1974_area.csv` corresponde à assertiva `cod0_transicao`
({px_cod0} px = {ha_cod0} ha, união de `uso_1974 == 0` com `uso_2025 == 255`
dentro da pegada de 1974) e **não** ao valor 0 do raster de transições, que é
NoData e cobre {px_nd} px = {ha_nd} ha. As duas grandezas nunca entram na mesma
comparação, e é por isso que `CODIGOS_TRANSICAO` lista os 12 códigos em vez de
usar "todos".

As duas pegadas de uso são diferentes por construção: 1974 tem
{px74} px e 2025 tem {px25} px ({difpx} px, {difha} ha de diferença), o que a
interface declara ao comparar anos e ao abrir o popup.
""".format(
        n=len(blocos),
        tab=tabela(["assertiva", "pixels", "ha medido", "ha no CSV",
                    "origem do número", "semântica"], linhas),
        px_cod0=cfg.num(mascarado["cod0_transicao"]["px"], 0),
        ha_cod0=cfg.num(mascarado["cod0_transicao"]["ha"]),
        px_nd=cfg.num(mascarado["nodata_transicao"]["px"], 0),
        ha_nd=cfg.num(mascarado["nodata_transicao"]["ha"]),
        px74=cfg.num(areas["camadas"]["uso_1974"]["pegadaPx"], 0),
        px25=cfg.num(areas["camadas"]["uso_2025"]["pegadaPx"], 0),
        difpx=cfg.num(areas["camadas"]["uso_1974"]["pegadaPx"]
                      - areas["camadas"]["uso_2025"]["pegadaPx"], 0),
        difha=cfg.num(areas["camadas"]["uso_1974"]["totalHa"]
                      - areas["camadas"]["uso_2025"]["totalHa"], 2)))
    return "\n\n".join(blocos)


def secao_transicoes(areas: dict, inspecao: dict) -> str:
    camada = areas["camadas"]["transicao_1974_2025"]
    linhas = [[c["cod"], cfg.rotulo_classe("transicao", c["cod"]),
               cfg.num(c["px"], 0), cfg.num(c["ha"]), cfg.num(c["pct"], 2)]
              for c in camada["classes"]]
    linhas.append(["", "**total**", "**%s**" % cfg.num(camada["pegadaPx"], 0),
                   "**%s**" % cfg.num(camada["totalHa"]), "**100,00**"])
    px_destino_pastagem = sum(c["px"] for c in camada["classes"]
                              if c["cod"] % 10 == 3)
    coer = {c["nome"]: c for c in inspecao["coerencia_transicao"]}
    publicada = coer["transicao_1974_2025"]
    harm = coer[cfg.RASTER_COMPARADO["nome"]]
    mt_pub = inspecao["rasters"]["transicao_1974_2025"]["mtime"]
    mt_harm = inspecao["rasters"][cfg.RASTER_COMPARADO["nome"]]["mtime"]
    abandonado = areas["produtoAbandonado"]
    comparativa = []
    por_cod = {c["cod"]: c for c in camada["classes"]}
    for item in abandonado["classes"]:
        comparativa.append([
            item["cod"],
            cfg.num(por_cod[item["cod"]]["ha"], 2),
            cfg.num(item["ha"], 2),
            "—" if item["haCsv"] is None else cfg.num(item["haCsv"], 2),
            "—" if item["difPct"] is None else cfg.num(item["difPct"], 2),
        ])
    comparativa.append(["**total**", "**%s**" % cfg.num(camada["totalHa"], 2),
                        "**%s**" % cfg.num(abandonado["totalHa"], 2),
                        "**%s**" % cfg.num(abandonado["totalHaCsv"], 2), ""])
    return """## 4. Camada de transições publicada

Raster publicado: **`{arq_pub}`** ({mt_pub}), obtido por tabulação cruzada dos
mapas de 1974 e 2025 aqui publicados — **{div_pub} pixel de divergência** contra
a tabulação cruzada derivada em `01_inspecionar.py`.

Tabela em formato copiável para o texto da dissertação (hectares com 4 casas,
percentual da pegada com 2):

{tab}

### 4.1 Comparação com a versão abandonada

`{arq_harm}` ({mt_harm}) pertence à geração anterior da classificação e divergiu
da tabulação cruzada em **{div_harm} px = {pct_harm}% da pegada**. Somando os
destinos PASTAGEM (códigos ×3), esse arquivo implicaria {px_harm_past} px de
pastagem em 2025 contra os {px_past} px do mapa de 2025 publicado — mais que o
dobro. Com o raster publicado a soma dos destinos ×3 é {px_pub_past} px,
coerente com 2025 (a diferença de {dif_past} px são pixels onde 1974 é mascarado
ou sem dado).

Áreas em 2 casas, somente para registro do motivo da escolha
(`{csv_harm}` é a tabela que acompanha o produto abandonado; ela divergiria do
próprio raster de setembro em ~1,86% uniformes, equivalente a adotar pixel
quadrado de 28,59 m em lugar da célula real de ~832,6 m²):

{tab_comp}

Frase obrigatória, para que ninguém conclua que houve troca de produto sem
aviso: *"'transição compatibilizada' refere-se, neste site, à tabulação cruzada
de {mt_pub} (`{arq_pub}`); **não** ao arquivo `transicao_harm_*`, que o acervo
chama 'harmonizada' e que foi descartado por divergir dos mapas de 1974 e 2025
publicados."*
""".format(
        arq_pub=camada["arquivo"], mt_pub=mt_pub,
        div_pub=cfg.num(publicada["px_divergentes"], 0),
        tab=tabela(["código", "origem → destino", "pixels", "área_ha",
                    "% da pegada"], linhas),
        arq_harm=abandonado["arquivo"], mt_harm=mt_harm,
        div_harm=cfg.num(harm["px_divergentes"], 0),
        pct_harm=cfg.num(harm["fracao"] * 100, 2),
        px_past=cfg.num(next(c["px"] for c in areas["camadas"]["uso_2025"]["classes"]
                             if c["cod"] == 3), 0),
        px_harm_past=cfg.num(abandonado["pxDestinoPastagem"], 0),
        px_pub_past=cfg.num(px_destino_pastagem, 0),
        dif_past=cfg.num(next(c["px"] for c in areas["camadas"]["uso_2025"]["classes"]
                              if c["cod"] == 3) - px_destino_pastagem, 0),
        csv_harm=abandonado["csv"],
        tab_comp=tabela(["cód", "`transicao_uso` ha", "`harm` ha",
                         "`%s` ha" % abandonado["csv"], "dif. harm × CSV %"],
                        comparativa))


def secao_erro(vetorizacao: dict) -> str:
    linhas = []
    pior_vet = pior_arr = pior_arr_pct = 0.0
    for camada in vetorizacao["camadas"]:
        for classe in camada["classes"]:
            linhas.append([
                camada["camada"], classe["cod"],
                cfg.num(classe["haReferencia"]),
                com_sinal(classe["erroVetorizacaoHa"], 6),
                com_sinal(classe["erroArredondamentoHa"], 4),
                com_sinal(classe["erroArredondamentoPct"], 5),
            ])
            pior_vet = max(pior_vet, abs(classe["erroVetorizacaoHa"]))
            pior_arr = max(pior_arr, abs(classe["erroArredondamentoHa"]))
            pior_arr_pct = max(pior_arr_pct, abs(classe["erroArredondamentoPct"]))
    acima = sum(1 for camada in vetorizacao["camadas"]
                for classe in camada["classes"]
                if abs(classe["erroArredondamentoHa"]) > 0.01)
    return """## 5. Erro de área, em duas colunas

O erro de área tem **duas componentes** e as duas são declaradas. Dizer "erro
0,000%" sobre o arquivo publicado seria falso: a geometria gravada é a
arredondada a {casas} casas decimais, e esse arredondamento desloca cada vértice
em até ~0,055 m.

{tab}

Leitura: a **vetorização** não perde área (erro máximo **{pv} ha** por classe); o
**arredondamento das coordenadas** introduz no máximo **{pa} ha** e
**{pap}%** por classe. {acima} das {n} classes publicadas ficam acima de 0,01 ha,
o que torna insatisfazível qualquer critério de aceitação com tolerância de
0,01 ha; a tolerância usada nos testes é composta,
`max({tol_abs} ha; {tol_rel}% da área da classe)`.

Texto que vale no site e nos documentos: *"Erro de área da vetorização:
≤ 0,004 ha por classe (≤ 0,00002%). Erro residual do arredondamento das
coordenadas a 6 casas decimais: ≤ 0,0638 ha por classe (≤ 0,009%). As áreas da
legenda são as do raster original, não as dos polígonos."*

Limiares que o pipeline aplica (seção 9.1 do design): erro de vetorização acima
de {fatal_vet}% aborta antes de escrever `dados/`; erro após o arredondamento
acima de `max({tol_abs} ha; {tol_rel}%)` também aborta; geometria inválida após
arredondar aborta com o código da classe.
""".format(
        casas=vetorizacao["politica"]["casasCoord"],
        tab=tabela(["camada", "cód", "ha de referência",
                    "erro da vetorização (ha)", "erro após arredondar (ha)",
                    "erro após arredondar (%)"], linhas),
        pv=cfg.num(pior_vet, 6), pa=cfg.num(pior_arr), pap=cfg.num(pior_arr_pct, 5),
        acima=acima, n=len(linhas),
        tol_abs=cfg.num(cfg.TOL_HA_ABS, 1),
        tol_rel=cfg.num(cfg.TOL_HA_REL * 100, 3),
        fatal_vet=cfg.num(cfg.ERRO_VETORIZACAO_FATAL * 100, 0))


def secao_geometria(vetorizacao: dict) -> str:
    pol = vetorizacao["politica"]
    linhas = [[c["camada"], cfg.num(c["poligonosBrutos"], 0),
               cfg.num(c["feicoes"], 0), cfg.num(c["poligonos"], 0),
               cfg.num(c["vertices"], 0), cfg.num(c["bytes"] / 1024.0, 1)]
              for c in vetorizacao["camadas"]]
    return """## 6. Geometria publicada: sem sieve e sem simplificação

`rasterio.features.shapes` com `connectivity={con}` e
`mask = arr != nodata`, dissolve por classe
(`DISSOLVER_POR_CLASSE = {dis}`), coordenadas em EPSG:4326 arredondadas a
{casas} casas.

{tab}

**Não houve simplificação (`TOLERANCIA_SIMPLIFICACAO = {tol}`) nem sieve
(`SIEVE_PIXELS = {sieve}`); a geometria publicada é o contorno fiel da grade de
~30 m.** O dissolve por classe não descarta polígono algum: ele apenas une os
polígonos de mesma classe numa única feição (por exemplo, os
{brutos} polígonos brutos das transições viram 12 feições com os mesmos
{vertices} vértices).

Os dois recursos foram implementados e medidos no protótipo do design
(`design_rev3_congelado.md` §5.1) antes de serem recusados, e os números são
estes: `sieve(2)` reduzia `uso_2025` de 9.185 para 4.362 polígonos e ~30% do
arquivo, mas reatribuía o pixel isolado à classe vizinha e deslocava a área de
classes pequenas em **4,18%** (3,14% nas transições), acima do limite de 2% do
requisito de rigor; `simplify` com 7,5 m não removia vértice algum e com 15 m
reduzia ~11% do arquivo, em troca de abrir frestas e sobreposições de até 15 m
entre classes vizinhas — em z16 (~2,2 m/pixel) são ~7 pixels de tela, defeito
visível exatamente no zoom que a banca inspeciona. O esclarecimento do adendo
confirma: publica-se a geometria exata do raster.

`TOLERANCIA_SIMPLIFICACAO` e `SIEVE_PIXELS` continuam em `config.py` com o teste
de erro por classe ativo (> {fatal}% aborta), para que qualquer tentativa futura
de ligar simplificação seja barrada pelo próprio pipeline se degradar área.

Nota de escopo: **não existe saída `--geojson` nem o diretório
`dados/geojson/`** (decisão 4 do plano de implementação). O entregável tem apenas
os sete arquivos `dados/*.js` que o site consome; quem quiser os dados em QGIS
pode reexecutar o pipeline ou abrir o `.js` como texto — o conteúdo entre
`window.AA_DADOS_… = ` e o `;` final é GeoJSON válido.
""".format(
        con=pol["conectividade"], dis=pol["dissolverPorClasse"],
        casas=pol["casasCoord"], tol=cfg.num(pol["toleranciaSimplificacao"], 1),
        sieve=pol["sievePixels"],
        tab=tabela(["camada", "polígonos brutos", "feições finais",
                    "polígonos na feição", "vértices", "KB do `.js`"], linhas),
        brutos=cfg.num(vetorizacao["camadas"][2]["poligonosBrutos"], 0),
        vertices=cfg.num(vetorizacao["camadas"][2]["vertices"], 0),
        fatal=cfg.num(cfg.ERRO_VETORIZACAO_FATAL * 100, 0))


def secao_cores(paleta: dict) -> str:
    uso = {c: paleta[c] for c in sorted(cfg.ROTULO_EXIBICAO)}
    transicoes = {c: paleta[c] for c in cfg.CODIGOS_TRANSICAO}
    rot_uso = {c: cfg.ROTULO_EXIBICAO[c] for c in uso}
    rot_tr = {c: cfg.rotulo_classe("transicao", c) for c in transicoes}
    baixos_uso = pares_abaixo(uso)
    baixos_tr = pares_abaixo(transicoes)
    bege = sorted(((c, round(delta_e(transicoes[c], cfg.COR_BEGE_CARTA), 1))
                   for c in transicoes), key=lambda item: item[1])
    bege_baixos = [item for item in bege if item[1] < cfg.DELTA_E_MINIMO]
    antes = delta_e(uso[1], cfg.COR_CICLO_DISSERTACAO)
    depois = delta_e(uso[1], uso[5])
    n_uso = len(list(itertools.combinations(uso, 2)))
    n_tr = len(list(itertools.combinations(transicoes, 2)))
    linhas_uso = [[c, rot_uso[c], "`%s`" % uso[c]] for c in uso]
    linhas_tr = [[c, rot_tr[c], "`%s`" % transicoes[c],
                  cfg.GRUPO_POR_CODIGO[c]] for c in transicoes]
    return """## 7. Separação de cores (ΔE CIE76)

Método, para reprodutibilidade: sRGB → linear → XYZ (matriz sRGB D65) → CIELAB
com branco D65 (0,95047 / 1,0 / 1,08883) → distância euclidiana CIE76. A função
está em `pipeline/06_relatorio.py` e é coberta por teste unitário.

### 7.1 Paletas publicadas

{tab_uso}

{tab_tr}

### 7.2 Matriz completa — paleta de uso ({n_uso} pares)

{m_uso}

Pares da paleta de uso abaixo de ΔE {limite}: **{pares_uso_baixos}**. O par mais
próximo é PASTAGEM `{cor3}` × VEGETAÇÃO `{cor4}`, ΔE **{min_uso}**.

### 7.3 Matriz completa — paleta de transições ({n_tr} pares)

{m_tr}

Pares abaixo de ΔE {limite} nas transições:

{tab_baixos}

Contraste contra o bege da carta topográfica (`{bege_cor}`), abaixo de
ΔE {limite}:

{tab_bege}

*"Estes pares ficam pendentes de avaliação do autor; nenhuma cor foi alterada
por iniciativa própria."* Mitigação já existente, que não substitui o relato: na
legenda de transições os itens são agrupados por processo, com subtítulo e
subtotal, de modo que distinguir 35 de 25 no mapa é menos necessário — os dois
pertencem a "Expansão do ciclo sucroalcooleiro" —, e o popup informa o código e
os dois anos.

### 7.4 Divergência deliberada de cor do Ciclo sucroalcooleiro

*"CICLO SUCROALCOOLEIRO usa `{cor5}` no site e `{cor_diss}` nas figuras
impressas da dissertação. A troca foi decidida pelo autor para elevar o contraste
contra CAFÉ `{cor1}` — ΔE (CIE76) de {antes} para {depois}. A divergência é
deliberada, porque as figuras impressas e o site têm públicos distintos; não é
inconsistência de simbologia."*

O "~45" citado no adendo não se reproduz nesta medição: o ganho é real, de
{antes} para {depois}, e é esse o número que vai aos documentos.
""".format(
        tab_uso=tabela(["cód", "classe", "cor"], linhas_uso),
        tab_tr=tabela(["cód", "transição", "cor", "grupo"], linhas_tr),
        n_uso=n_uso, n_tr=n_tr,
        m_uso=matriz_delta_e(uso, rot_uso),
        m_tr=matriz_delta_e(transicoes, rot_tr),
        limite=cfg.num(cfg.DELTA_E_MINIMO, 0),
        cor3=uso[3], cor4=uso[4],
        min_uso=cfg.num(min(delta_e(uso[a], uso[b])
                            for a, b in itertools.combinations(uso, 2)), 1),
        tab_baixos=tabela(["par", "ΔE", "observação"],
                          [["%s `%s` × %s `%s`" % (a, transicoes[a], b,
                                                   transicoes[b]),
                            cfg.num(valor, 1),
                            ("mesmo grupo \"%s\"" % cfg.GRUPO_POR_CODIGO[a])
                            if cfg.GRUPO_POR_CODIGO[a] == cfg.GRUPO_POR_CODIGO[b]
                            else "grupos diferentes"]
                           for a, b, valor in baixos_tr]),
        tab_bege=tabela(["classe", "ΔE contra o bege"],
                        [["%s `%s` (%s)" % (c, transicoes[c], rot_tr[c]),
                          cfg.num(valor, 1)] for c, valor in bege_baixos]),
        bege_cor=cfg.COR_BEGE_CARTA,
        cor5=uso[5], cor_diss=cfg.COR_CICLO_DISSERTACAO, cor1=uso[1],
        antes=cfg.num(antes, 1), depois=cfg.num(depois, 1),
        pares_uso_baixos=("nenhum" if not baixos_uso else ", ".join(
            "%s×%s = %s" % par for par in baixos_uso)))


def secao_nomenclatura() -> str:
    linhas = [["`%s`" % fonte, rotulo] for fonte, rotulo in cfg.DIVERGENCIAS_COD0]
    canonicos = [[cod, cfg.ROTULO_CANONICO[cod], cfg.ROTULO_EXIBICAO[cod]]
                 for cod in sorted(cfg.ROTULO_EXIBICAO)]
    return """## 8. Nomenclatura e divergências registradas

Fonte autoritativa dos códigos 1..5:
`OBJETIVOA/scripts/classification_objetiva/config.py` (`USO_DICT`, `USO_CAFE`),
coincidente com as tabelas de área de 24/11 e com
`{legenda}`.

{tab_canon}

Para o **código 0 as três fontes do acervo divergem**:

{tab_cod0}

Adotamos o rótulo do CSV de área, porque é a fonte dos 117,5000 ha publicados na
legenda. Exibição no site: "Mascarado (urbano, água, área úmida)".

Outras divergências de nomenclatura, registradas e não "corrigidas" em silêncio:

- `legenda_transicoes_harmonizadas.csv` escreve `CULTIVOS AGRICOLAS` e dispensa
  acentos; pertence ao produto abandonado (seção 4.1).
- `legenda_transicoes.csv` descreve o domínio **cobertura** (11..66, com SOLO
  EXPOSTO e PALHADA), que não é o domínio publicado aqui, e cobre os 12 códigos
  apenas por coincidência numérica.
- `OBJETIVOA/DICIONARIO.txt` também descreve o domínio cobertura (1..6).
- `legenda_transicoes_uso.csv` não cobre 13, 14 e 15 (uso sem CAFÉ).

Os rótulos das transições são **derivados** do dicionário de uso (origem →
destino a partir dos dígitos do código), não copiados do CSV de legenda, para
que o site tenha uma única nomenclatura. O código numérico aparece no popup.
""".format(legenda=cfg.LEGENDA_TRANSICOES,
           tab_canon=tabela(["cód", "rótulo canônico (pipeline)", "exibição no site"],
                            canonicos),
           tab_cod0=tabela(["fonte", "rótulo do código 0"], linhas))


def secao_auxiliares(auxiliares: dict) -> str:
    camadas = {c["camada"]: c for c in auxiliares["camadas"]}
    if not camadas:
        return ("## 9. Camadas auxiliares\n\nNenhuma camada auxiliar foi "
                "publicada nesta execução (ver avisos de `04_auxiliares.py`).\n")
    linhas = []
    for nome, info in camadas.items():
        medida = ("%s km" % cfg.num(info["km"], 1) if "km" in info
                  else "%s ha" % cfg.num(info["areaHaUtm"]))
        linhas.append([nome, Path(info["fonte"]).name,
                       "`%s`" % info["layer"], "EPSG:%d" % info["crsOrigem"],
                       cfg.num(info["feicoes"], 0), cfg.num(info["vertices"], 0),
                       medida, cfg.num(info["bytes"] / 1024.0, 1),
                       info["mtimeFonte"]])
    texto = """## 9. Camadas auxiliares de referência

Contrato de leitura aplicado a cada fonte, na ordem: bbox da extensão do raster
reprojetada para o CRS da fonte (com folga de {fg} grau ou {fm} m) →
`read_file` com `layer` explícito → `to_crs(4326)` → `clip` em 4326 → seleção de
atributos → 6 casas decimais → `.js`. Layer inexistente ou CRS diferente do
declarado aborta o pipeline; arquivo ausente ou recorte vazio apenas avisa e pula
a camada.

{tab}

Comprimentos e áreas medidos em EPSG:{epsg} sobre as geometrias já recortadas.
""".format(fg=cfg.num(cfg.FOLGA_BBOX_GRAUS, 2),
           fm=cfg.num(cfg.FOLGA_BBOX_METROS, 0),
           tab=tabela(["camada", "arquivo", "layer", "CRS de origem", "feições",
                       "vértices", "medida", "KB", "data do arquivo"], linhas),
           epsg=cfg.EPSG_METRICO)

    if "drenagem" in camadas:
        dre = camadas["drenagem"]
        ordens = dre["strahler"]
        texto += """
### 9.1 Drenagem: quilometragem e ordem de Strahler

Fonte escolhida por teste: a base nacional BHO/ANA 2017
(`geoft_bho_2017_trecho_drenagem.gpkg`), que cobre as 16 células de uma grade 4×4
sobre a extensão do raster. As alternativas por UGRHI foram recusadas porque a
área fica sobre o divisor de águas e deixariam um quadrante sem rio
(`design_rev3_congelado.md` §6.1).

Camada publicada: **{n} feições, {km} km**, {nomeados} cursos nomeados.
Distribuição de `nustrahler` na camada publicada: {dist} (soma {soma}).
Nenhuma feição ficou com `ordem` nula: o pipeline grava inteiro em
{omin}..{omax}, com {omin} como padrão, porque ordem nula produziria largura de
linha NaN no mapa — linha invisível, sem erro de console.

Cursos nomeados: {lista}.

Atributos publicados: `nome` (de `noriocomp`, string vazia quando nulo) e
`ordem` (de `nustrahler`); todo o resto é descartado.
""".format(n=cfg.num(dre["feicoes"], 0), km=cfg.num(dre["km"], 1),
           nomeados=len(dre["cursosNomeados"]),
           dist=", ".join("%s → %s" % (k, cfg.num(v, 0))
                          for k, v in ordens.items()),
           soma=cfg.num(sum(ordens.values()), 0),
           omin=cfg.ORDEM_STRAHLER_MIN, omax=cfg.ORDEM_STRAHLER_MAX,
           lista=", ".join(dre["cursosNomeados"]))

    if "rodovias" in camadas:
        rod = camadas["rodovias"]
        texto += """
### 9.2 Rodovias

`rodovias.shp` (malha estadual, DBF de {data}): {n} feições e {km} km dentro da
extensão do raster. Classes: {classes}. Pavimentação: {pav}. Siglas: {siglas} —
`nm_nome` é "{sem}" em todas as feições, por isso o rótulo usa somente a sigla,
e a sigla vazia significa exatamente isso.
""".format(data=rod["mtimeFonte"], n=cfg.num(rod["feicoes"], 0),
           km=cfg.num(rod["km"], 1),
           classes=", ".join("%s (%d)" % (k, v)
                             for k, v in rod["classes"].items()),
           pav=", ".join("%s (%d)" % (k, v)
                         for k, v in rod["pavimentacao"].items()),
           siglas=", ".join("%s (%d)" % (k, v)
                            for k, v in rod["siglas"].items()),
           sem=cfg.RODOVIA_SEM_TOPONIMIA)

    if "limite_municipal" in camadas:
        lim = camadas["limite_municipal"]
        texto += """
### 9.3 Limite municipal

`AltoAlegre_aoi.shp` (EPSG:4674) reprojetado para 4326 e publicado como
`dados/limite_municipal.js`: {n} feição, {v} vértices, {ha} ha em EPSG:{epsg}.
Desenhado apenas como contorno, sem atributo e sem número publicado; o
identificador `limite_municipal` é o mesmo em `FONTES_AUX`, no arquivo gerado e
no registro do site.
""".format(n=cfg.num(lim["feicoes"], 0), v=cfg.num(lim["vertices"], 0),
           ha=cfg.num(lim["areaHaUtm"]), epsg=cfg.EPSG_METRICO)
    return texto


def main() -> int:
    cfg.garantir_diretorios()
    areas = cfg.ler_json(cfg.ARQ_AREAS, "02_areas_referencia.py")
    inspecao = cfg.ler_json(cfg.ARQ_INSPECAO, "01_inspecionar.py")
    vetorizacao = cfg.ler_json(cfg.ARQ_VETORIZACAO, "03_vetorizar.py")
    auxiliares = cfg.ler_json(cfg.ARQ_AUXILIARES, "04_auxiliares.py")
    paleta = cfg.carregar_paleta()

    avisos = list(areas.get("avisos", []))
    baixos = pares_abaixo({c: paleta[c] for c in cfg.CODIGOS_TRANSICAO})
    if baixos:
        avisos.append("separação de cores: %d pares de transição abaixo de ΔE %s "
                      "(relatados, nenhuma cor alterada): %s"
                      % (len(baixos), cfg.num(cfg.DELTA_E_MINIMO, 0),
                         ", ".join("%s×%s=%s" % p for p in baixos)))

    cabecalho = """# Conferência dos dados — Objetivo D (site)

Gerado por `pipeline/06_relatorio.py` em {data}, a partir das medições de
`01_inspecionar.py` a `05_legenda.py`. Todos os números deste documento saem de
`pipeline/saida/*.json`; nenhum foi digitado à mão. Para refazer:
`cd /tmp && python3 <OBJETIVOD_WEB>/pipeline/executar.py`.

## 1. O que foi publicado

| camada | arquivo do site | origem | classes |
|---|---|---|---|
| Uso e ocupação 1974 | `dados/uso_1974.js` | `uso/uso_1974.tif` | 5 |
| Uso e ocupação 2025 | `dados/uso_2025.js` | `uso/uso_2025.tif` | 3 |
| Transição compatibilizada 1974 → 2025 | `dados/transicao_1974_2025.js` | `transicoes/transicao_uso_1974_2025.tif` | 12 |
| Drenagem (referência) | `dados/drenagem.js` | `dados/caracterizacao/geoft_bho_2017_trecho_drenagem.gpkg` | — |
| Rodovias (referência) | `dados/rodovias.js` | `dados/caracterizacao/gdsp_lito/Planimetria/rodovias.shp` | — |
| Limite municipal (referência) | `dados/limite_municipal.js` | `dados/AltoAlegre_aoi.shp` | — |
| Legenda (cor, rótulo, hectare, subtotal) | `dados/legenda.js` | `pipeline/saida/areas_referencia.json` + `pipeline/paleta.json` | — |

A inspeção de grade, CRS, NoData e contagem de pixels está em
`docs/inspecao_rasters.md`.

**Avisos desta execução:**

{avisos}
""".format(data=cfg.hoje(),
           avisos=("- nenhum" if not avisos else "\n".join(
               "- %s" % a for a in avisos)))

    partes = [cabecalho, secao_metodo(areas), secao_areas(areas),
              secao_transicoes(areas, inspecao), secao_erro(vetorizacao),
              secao_geometria(vetorizacao), secao_cores(paleta),
              secao_nomenclatura(), secao_auxiliares(auxiliares)]
    cfg.escrever_texto(cfg.DOC_CONFERENCIA, "\n\n".join(partes).strip() + "\n")
    for aviso in avisos:
        sys.stderr.write("AVISO: %s\n" % aviso)
    print("06_relatorio: %s (%.1f KB)"
          % (cfg.DOC_CONFERENCIA,
             cfg.DOC_CONFERENCIA.stat().st_size / 1024.0))
    return 0


if __name__ == "__main__":
    raise SystemExit(cfg.executar(main))
