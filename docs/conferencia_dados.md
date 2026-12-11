# Conferência dos dados — Objetivo D (site)

Gerado por `pipeline/06_relatorio.py` em 2026-12-05, a partir das medições de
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

- separação de cores: 5 pares de transição abaixo de ΔE 25 (relatados, nenhuma cor alterada): 25×35=15.0, 23×43=19.3, 35×45=22.4, 33×44=22.8, 15×25=24.6


## 2. Método de cálculo de área

Área de referência (a que vai à legenda, ao popup e aos textos) =
**contagem de pixels × área geodésica da célula daquela linha do raster**,
calculada com `pyproj.Geod(ellps="WGS84")` sobre o raster original, **antes** de
qualquer vetorização. Área em EPSG:4326 (graus) não é usada em ponto algum do
projeto, e o front-end não tem nenhuma função de cálculo de área.

A célula muda de tamanho com a latitude, por isso a conta é feita linha a linha:
833,1148 m² na primeira linha, 832,6246 m² no centro, 832,1341 m² na última.

**Checagem cruzada em EPSG:32722** (mesma contagem de pixels, célula medida em
UTM 22S): o total de uso_1974 fica em 31.797,9747 ha contra 31.819,3650 ha do cálculo
geodésico, diferença de **-21,39 ha (-0,0672%)**. Os dois métodos concordam; o
geodésico é o adotado porque reproduz dígito a dígito as tabelas vigentes do
acervo, o que torna a conferência trivial.

Área das geometrias (apenas conferência, nunca publicação): `Geod` sobre a
geometria final, em hectares — ver a seção 5.


## 3. Áreas por classe: raster × tabelas do acervo

Cada par abaixo declara **a pegada** usada, porque a pegada é propriedade do par
raster × coluna, não do raster: a coluna 2025 de `area_uso_1974_1985_2025.csv` é
o mapa de 2025 recortado pela pegada de 1974, enquanto a coluna 2025 de
`area_uso_por_ano.csv` é a pegada própria de 2025. Tolerâncias aplicadas apenas
às classes listadas: aviso acima de 0,5%, abort acima de 5,0%.

### 3.1 `uso_1974.tif` (pegada própria do raster) × `area_uso_1974_1985_2025.csv`, coluna/par `1974`

| cód | classe (rótulo canônico) | pixels | ha no raster | ha no CSV | dif. ha | dif. % | situação |
|---|---|---|---|---|---|---|---|
| 1 | CAFÉ | 104.631 | 8.712,6119 | 8.712,6119 | 0,0000 | 0,0000 | ok |
| 2 | CULTIVOS TEMPORÁRIOS | 37.775 | 3.145,8531 | 3.145,8531 | 0,0000 | 0,0000 | ok |
| 3 | PASTAGEM | 221.503 | 18.441,9099 | 18.441,9099 | 0,0000 | 0,0000 | ok |
| 4 | VEGETAÇÃO | 16.832 | 1.401,4900 | 1.401,4900 | 0,0000 | 0,0000 | ok |

Total da pegada: **31.819,3650 ha** em 382.152 px.


### 3.2 `uso_2025.tif` (pegada própria do raster) × `area_uso_por_ano.csv`, coluna/par `2025`

| cód | classe (rótulo canônico) | pixels | ha no raster | ha no CSV | dif. ha | dif. % | situação |
|---|---|---|---|---|---|---|---|
| 3 | PASTAGEM | 56.486 | 4.702,9644 | 4.702,9644 | 0,0000 | 0,0000 | ok |
| 4 | VEGETAÇÃO | 28.511 | 2.373,7283 | 2.373,7283 | 0,0000 | 0,0000 | ok |
| 5 | CICLO SUCROALCOOLEIRO | 293.901 | 24.471,7616 | 24.471,7616 | 0,0000 | 0,0000 | ok |

Total da pegada: **31.548,4543 ha** em 378.898 px.


### 3.3 `uso_2025.tif` (restrito à pegada de 1974) × `area_uso_1974_1985_2025.csv`, coluna/par `2025`

| cód | classe (rótulo canônico) | pixels | ha no raster | ha no CSV | dif. ha | dif. % | situação |
|---|---|---|---|---|---|---|---|
| 3 | PASTAGEM | 56.333 | 4.690,2225 | 4.690,2225 | 0,0000 | 0,0000 | ok |
| 4 | VEGETAÇÃO | 27.512 | 2.290,5715 | 2.290,5715 | 0,0000 | 0,0000 | ok |
| 5 | CICLO SUCROALCOOLEIRO | 292.717 | 24.373,1635 | 24.373,1635 | 0,0000 | 0,0000 | ok |

Total da pegada: **31.819,3650 ha** em 382.152 px.


### 3.4 `transicao_uso_1974_2025.tif` (pegada própria do raster) × `transicoes_uso_1974_area.csv`, coluna/par `1974-2025`

| cód | classe (rótulo canônico) | pixels | ha no raster | ha no CSV | dif. ha | dif. % | situação |
|---|---|---|---|---|---|---|---|
| 13 | CAFÉ -> PASTAGEM | 11.583 | 964,4529 | 964,4529 | 0,0000 | 0,0000 | ok |
| 14 | CAFÉ -> VEGETAÇÃO | 3.557 | 296,2061 | 296,2061 | 0,0000 | 0,0000 | ok |
| 15 | CAFÉ -> CICLO SUCROALCOOLEIRO | 88.970 | 7.408,5632 | 7.408,5632 | 0,0000 | 0,0000 | ok |
| 23 | CULTIVOS TEMPORÁRIOS -> PASTAGEM | 3.882 | 323,2899 | 323,2899 | 0,0000 | 0,0000 | ok |
| 24 | CULTIVOS TEMPORÁRIOS -> VEGETAÇÃO | 1.515 | 126,1692 | 126,1692 | 0,0000 | 0,0000 | ok |
| 25 | CULTIVOS TEMPORÁRIOS -> CICLO SUCROALCOOLEIRO | 32.157 | 2.677,9937 | 2.677,9937 | 0,0000 | 0,0000 | ok |
| 33 | PASTAGEM -> PASTAGEM | 39.933 | 3.324,6192 | 3.324,6192 | 0,0000 | 0,0000 | ok |
| 34 | PASTAGEM -> VEGETAÇÃO | 15.533 | 1.293,1632 | 1.293,1632 | 0,0000 | 0,0000 | ok |
| 35 | PASTAGEM -> CICLO SUCROALCOOLEIRO | 162.715 | 13.547,5787 | 13.547,5787 | 0,0000 | 0,0000 | ok |
| 43 | VEGETAÇÃO -> PASTAGEM | 919 | 76,5281 | 76,5281 | 0,0000 | 0,0000 | ok |
| 44 | VEGETAÇÃO -> VEGETAÇÃO | 6.906 | 574,9498 | 574,9498 | 0,0000 | 0,0000 | ok |
| 45 | VEGETAÇÃO -> CICLO SUCROALCOOLEIRO | 8.828 | 735,1140 | 735,1140 | 0,0000 | 0,0000 | ok |

Total da pegada: **31.348,6280 ha** em 376.498 px.


### 3.5 Linhas MASCARADO e NoData: assertivas informativas

As três semânticas de MASCARADO são medidas e registradas, mas **nunca** entram
na conferência de classe publicada nem na legenda do site; divergência nelas é
aviso, nunca abort.

| assertiva | pixels | ha medido | ha no CSV | origem do número | semântica |
|---|---|---|---|---|---|
| cod0 | 1.411 | 117,5000 | 117,5000 | area_uso_1974_1985_2025.csv (1974) | código 0 do raster uso_1974 (classe mascarada, 1.411 px) |
| nodata_total | 210.134 | 17.495,8262 | 17.495,8262 | area_uso_por_ano.csv (2025) | todo o NoData 255 de uso_2025 (210.134 px) |
| nodata_na_pegada_1974 | 5.590 | 465,4074 | 465,4074 | area_uso_1974_1985_2025.csv (2025) | NoData 255 de uso_2025 dentro da pegada de 1974 (5.590 px) |
| cod0_transicao | 5.654 | 470,7369 | 470,7369 | transicoes_uso_1974_area.csv (1974-2025) | união de uso_1974 == 0 com uso_2025 == 255 dentro da pegada de 1974 (5.654 px); NÃO é o NoData 0 do raster de transições (212.534 px = 17.695,6525 ha) |
| nodata_transicao | 212.534 | 17.695,6525 | — | raster | NoData 0 do raster de transições; grandeza não comparável à linha 0/SEM DADO do CSV (470,7369 ha) |

Textualmente, para quem cruzar as tabelas: *"A coluna 2025 de
`area_uso_1974_1985_2025.csv` refere-se ao mapa de 2025 recortado pela pegada de
1974 (total 31.819,36 ha); a coluna 2025 de `area_uso_por_ano.csv` refere-se à
pegada própria de 2025 (total 31.548,45 ha). As linhas MASCARADO das duas tabelas
não são comparáveis entre si (117,50 ha = código 0 na pegada de 1974;
17.495,83 ha = NoData 255 total) e ficam fora da conferência de classe."*

Do mesmo modo, a linha `1974-2025,0,SEM DADO,SEM DADO,470.7369` de
`transicoes_uso_1974_area.csv` corresponde à assertiva `cod0_transicao`
(5.654 px = 470,7369 ha, união de `uso_1974 == 0` com `uso_2025 == 255`
dentro da pegada de 1974) e **não** ao valor 0 do raster de transições, que é
NoData e cobre 212.534 px = 17.695,6525 ha. As duas grandezas nunca entram na mesma
comparação, e é por isso que `CODIGOS_TRANSICAO` lista os 12 códigos em vez de
usar "todos".

As duas pegadas de uso são diferentes por construção: 1974 tem
382.152 px e 2025 tem 378.898 px (3.254 px, 270,91 ha de diferença), o que a
interface declara ao comparar anos e ao abrir o popup.


## 4. Camada de transições publicada

Raster publicado: **`transicao_uso_1974_2025.tif`** (24/11/2026), obtido por tabulação cruzada dos
mapas de 1974 e 2025 aqui publicados — **0 pixel de divergência** contra
a tabulação cruzada derivada em `01_inspecionar.py`.

Tabela em formato copiável para o texto da dissertação (hectares com 4 casas,
percentual da pegada com 2):

| código | origem → destino | pixels | área_ha | % da pegada |
|---|---|---|---|---|
| 13 | Café → Pastagem | 11.583 | 964,4529 | 3,08 |
| 14 | Café → Vegetação | 3.557 | 296,2061 | 0,94 |
| 15 | Café → Ciclo sucroalcooleiro | 88.970 | 7.408,5632 | 23,63 |
| 23 | Cultivos temporários → Pastagem | 3.882 | 323,2899 | 1,03 |
| 24 | Cultivos temporários → Vegetação | 1.515 | 126,1692 | 0,40 |
| 25 | Cultivos temporários → Ciclo sucroalcooleiro | 32.157 | 2.677,9937 | 8,54 |
| 33 | Pastagem → Pastagem | 39.933 | 3.324,6192 | 10,61 |
| 34 | Pastagem → Vegetação | 15.533 | 1.293,1632 | 4,13 |
| 35 | Pastagem → Ciclo sucroalcooleiro | 162.715 | 13.547,5787 | 43,22 |
| 43 | Vegetação → Pastagem | 919 | 76,5281 | 0,24 |
| 44 | Vegetação → Vegetação | 6.906 | 574,9498 | 1,83 |
| 45 | Vegetação → Ciclo sucroalcooleiro | 8.828 | 735,1140 | 2,34 |
|  | **total** | **376.498** | **31.348,6280** | **100,00** |

### 4.1 Comparação com a versão abandonada

`transicao_harm_1974_2025.tif` (07/09/2026) pertence à geração anterior da classificação e divergiu
da tabulação cruzada em **83.125 px = 22,08% da pegada**. Somando os
destinos PASTAGEM (códigos ×3), esse arquivo implicaria 125.148 px de
pastagem em 2025 contra os 56.486 px do mapa de 2025 publicado — mais que o
dobro. Com o raster publicado a soma dos destinos ×3 é 56.317 px,
coerente com 2025 (a diferença de 169 px são pixels onde 1974 é mascarado
ou sem dado).

Áreas em 2 casas, somente para registro do motivo da escolha
(`transicoes_harmonizadas_area.csv` é a tabela que acompanha o produto abandonado; ela divergiria do
próprio raster de setembro em ~1,86% uniformes, equivalente a adotar pixel
quadrado de 28,59 m em lugar da célula real de ~832,6 m²):

| cód | `transicao_uso` ha | `harm` ha | `transicoes_harmonizadas_area.csv` ha | dif. harm × CSV % |
|---|---|---|---|---|
| 13 | 964,45 | 2.774,78 | 2.724,03 | 1,86 |
| 14 | 296,21 | 432,45 | 424,50 | 1,87 |
| 15 | 7.408,56 | 5.461,99 | 5.361,82 | 1,87 |
| 23 | 323,29 | 991,24 | 973,00 | 1,87 |
| 24 | 126,17 | 181,47 | 178,12 | 1,88 |
| 25 | 2.677,99 | 1.954,74 | 1.918,69 | 1,88 |
| 33 | 3.324,62 | 6.402,95 | 6.286,51 | 1,85 |
| 34 | 1.293,16 | 1.597,86 | 1.568,91 | 1,85 |
| 35 | 13.547,58 | 10.164,56 | 9.979,53 | 1,85 |
| 43 | 76,53 | 251,15 | 246,54 | 1,87 |
| 44 | 574,95 | 600,26 | 589,37 | 1,85 |
| 45 | 735,11 | 535,18 | 525,37 | 1,87 |
| **total** | **31.348,63** | **31.348,63** | **30.776,37** |  |

Frase obrigatória, para que ninguém conclua que houve troca de produto sem
aviso: *"'transição compatibilizada' refere-se, neste site, à tabulação cruzada
de 24/11/2026 (`transicao_uso_1974_2025.tif`); **não** ao arquivo `transicao_harm_*`, que o acervo
chama 'harmonizada' e que foi descartado por divergir dos mapas de 1974 e 2025
publicados."*


## 5. Erro de área, em duas colunas

O erro de área tem **duas componentes** e as duas são declaradas. Dizer "erro
0,000%" sobre o arquivo publicado seria falso: a geometria gravada é a
arredondada a 6 casas decimais, e esse arredondamento desloca cada vértice
em até ~0,055 m.

| camada | cód | ha de referência | erro da vetorização (ha) | erro após arredondar (ha) | erro após arredondar (%) |
|---|---|---|---|---|---|
| uso_1974 | 0 | 117,5000 | +0,000039 | -0,0079 | -0,00673 |
| uso_1974 | 1 | 8.712,6119 | -0,000492 | +0,0054 | +0,00006 |
| uso_1974 | 2 | 3.145,8531 | +0,000150 | -0,0008 | -0,00002 |
| uso_1974 | 3 | 18.441,9099 | -0,003110 | +0,0490 | +0,00027 |
| uso_1974 | 4 | 1.401,4900 | +0,000078 | -0,0137 | -0,00098 |
| uso_2025 | 3 | 4.702,9644 | -0,000266 | +0,0033 | +0,00007 |
| uso_2025 | 4 | 2.373,7283 | -0,000299 | -0,0044 | -0,00018 |
| uso_2025 | 5 | 24.471,7616 | -0,003661 | +0,0439 | +0,00018 |
| transicao_1974_2025 | 13 | 964,4529 | -0,000040 | -0,0070 | -0,00073 |
| transicao_1974_2025 | 14 | 296,2061 | +0,000009 | -0,0045 | -0,00151 |
| transicao_1974_2025 | 15 | 7.408,5632 | -0,000257 | +0,0179 | +0,00024 |
| transicao_1974_2025 | 23 | 323,2899 | -0,000071 | +0,0129 | +0,00400 |
| transicao_1974_2025 | 24 | 126,1692 | -0,000003 | +0,0103 | +0,00818 |
| transicao_1974_2025 | 25 | 2.677,9937 | -0,000023 | -0,0234 | -0,00088 |
| transicao_1974_2025 | 33 | 3.324,6192 | -0,000147 | -0,0022 | -0,00006 |
| transicao_1974_2025 | 34 | 1.293,1632 | -0,000001 | -0,0145 | -0,00112 |
| transicao_1974_2025 | 35 | 13.547,5787 | -0,001743 | +0,0638 | +0,00047 |
| transicao_1974_2025 | 43 | 76,5281 | +0,000040 | +0,0003 | +0,00044 |
| transicao_1974_2025 | 44 | 574,9498 | -0,000107 | +0,0051 | +0,00088 |
| transicao_1974_2025 | 45 | 735,1140 | +0,000174 | -0,0182 | -0,00247 |

Leitura: a **vetorização** não perde área (erro máximo **0,003661 ha** por classe); o
**arredondamento das coordenadas** introduz no máximo **0,0638 ha** e
**0,00818%** por classe. 10 das 20 classes publicadas ficam acima de 0,01 ha,
o que torna insatisfazível qualquer critério de aceitação com tolerância de
0,01 ha; a tolerância usada nos testes é composta,
`max(0,1 ha; 0,001% da área da classe)`.

Texto que vale no site e nos documentos: *"Erro de área da vetorização:
≤ 0,004 ha por classe (≤ 0,00002%). Erro residual do arredondamento das
coordenadas a 6 casas decimais: ≤ 0,0638 ha por classe (≤ 0,009%). As áreas da
legenda são as do raster original, não as dos polígonos."*

Limiares que o pipeline aplica (seção 9.1 do design): erro de vetorização acima
de 2% aborta antes de escrever `dados/`; erro após o arredondamento
acima de `max(0,1 ha; 0,001%)` também aborta; geometria inválida após
arredondar aborta com o código da classe.


## 6. Geometria publicada: sem sieve e sem simplificação

`rasterio.features.shapes` com `connectivity=4` e
`mask = arr != nodata`, dissolve por classe
(`DISSOLVER_POR_CLASSE = True`), coordenadas em EPSG:4326 arredondadas a
6 casas.

| camada | polígonos brutos | feições finais | polígonos na feição | vértices | KB do `.js` |
|---|---|---|---|---|---|
| uso_1974 | 149 | 5 | 149 | 17.864 | 416,2 |
| uso_2025 | 9.185 | 3 | 9.185 | 144.353 | 3.401,6 |
| transicao_1974_2025 | 10.372 | 12 | 10.372 | 156.428 | 3.686,1 |

**Não houve simplificação (`TOLERANCIA_SIMPLIFICACAO = 0,0`) nem sieve
(`SIEVE_PIXELS = 0`); a geometria publicada é o contorno fiel da grade de
~30 m.** O dissolve por classe não descarta polígono algum: ele apenas une os
polígonos de mesma classe numa única feição (por exemplo, os
10.372 polígonos brutos das transições viram 12 feições com os mesmos
156.428 vértices).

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
de erro por classe ativo (> 2% aborta), para que qualquer tentativa futura
de ligar simplificação seja barrada pelo próprio pipeline se degradar área.

Nota de escopo: **não existe saída `--geojson` nem o diretório
`dados/geojson/`** (decisão 4 do plano de implementação). O entregável tem apenas
os sete arquivos `dados/*.js` que o site consome; quem quiser os dados em QGIS
pode reexecutar o pipeline ou abrir o `.js` como texto — o conteúdo entre
`window.AA_DADOS_… = ` e o `;` final é GeoJSON válido.


## 7. Separação de cores (ΔE CIE76)

Método, para reprodutibilidade: sRGB → linear → XYZ (matriz sRGB D65) → CIELAB
com branco D65 (0,95047 / 1,0 / 1,08883) → distância euclidiana CIE76. A função
está em `pipeline/06_relatorio.py` e é coberta por teste unitário.

### 7.1 Paletas publicadas

| cód | classe | cor |
|---|---|---|
| 0 | Mascarado (urbano, água, área úmida) | `#BDBDBD` |
| 1 | Café | `#550000` |
| 2 | Cultivos temporários | `#F2C14E` |
| 3 | Pastagem | `#4C956C` |
| 4 | Vegetação | `#2E5339` |
| 5 | Ciclo sucroalcooleiro | `#B5295A` |

| cód | transição | cor | grupo |
|---|---|---|---|
| 13 | Café → Pastagem | `#E4C795` | Conversão para pastagem |
| 14 | Café → Vegetação | `#8AD289` | Ganho de vegetação |
| 15 | Café → Ciclo sucroalcooleiro | `#E892AB` | Expansão do ciclo sucroalcooleiro |
| 23 | Cultivos temporários → Pastagem | `#D2A04B` | Conversão para pastagem |
| 24 | Cultivos temporários → Vegetação | `#48B946` | Ganho de vegetação |
| 25 | Cultivos temporários → Ciclo sucroalcooleiro | `#DB577E` | Expansão do ciclo sucroalcooleiro |
| 33 | Pastagem → Pastagem | `#B3C6BC` | Permanência |
| 34 | Pastagem → Vegetação | `#317E30` | Ganho de vegetação |
| 35 | Pastagem → Ciclo sucroalcooleiro | `#BD2855` | Expansão do ciclo sucroalcooleiro |
| 43 | Vegetação → Pastagem | `#9B7027` | Conversão para pastagem |
| 44 | Vegetação → Vegetação | `#71987D` | Permanência |
| 45 | Vegetação → Ciclo sucroalcooleiro | `#7E1B39` | Expansão do ciclo sucroalcooleiro |

### 7.2 Matriz completa — paleta de uso (15 pares)

| ΔE | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| **0** Mascarado (urbano, água, área úmida) | — | 75,0 | 62,8 | 41,3 | 50,1 | 68,0 |
| **1** Café | 75,0 | — | 81,8 | 80,5 | 59,6 | 38,4 |
| **2** Cultivos temporários | 62,8 | 81,8 | — | 65,9 | 75,1 | 85,9 |
| **3** Pastagem | 41,3 | 80,5 | 65,9 | — | 27,7 | 92,2 |
| **4** Vegetação | 50,1 | 59,6 | 75,1 | 27,7 | — | 78,5 |
| **5** Ciclo sucroalcooleiro | 68,0 | 38,4 | 85,9 | 92,2 | 78,5 | — |

Pares da paleta de uso abaixo de ΔE 25: **nenhum**. O par mais
próximo é PASTAGEM `#4C956C` × VEGETAÇÃO `#2E5339`, ΔE **27,7**.

### 7.3 Matriz completa — paleta de transições (66 pares)

| ΔE | 13 | 14 | 15 | 23 | 24 | 25 | 33 | 34 | 35 | 43 | 44 | 45 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **13** Café → Pastagem | — | 40,2 | 44,6 | 25,7 | 62,4 | 62,7 | 28,7 | 55,9 | 71,0 | 35,9 | 36,7 | 70,4 |
| **14** Café → Vegetação | 40,2 | — | 78,4 | 51,9 | 27,9 | 97,7 | 38,9 | 32,0 | 104,7 | 56,7 | 32,2 | 97,2 |
| **15** Café → Ciclo sucroalcooleiro | 44,6 | 78,4 | — | 56,1 | 101,8 | 24,6 | 44,9 | 86,3 | 38,1 | 55,1 | 56,6 | 43,1 |
| **23** Cultivos temporários → Pastagem | 25,7 | 51,9 | 56,1 | — | 64,2 | 65,4 | 51,7 | 56,7 | 68,9 | 19,3 | 50,5 | 68,3 |
| **24** Cultivos temporários → Vegetação | 62,4 | 27,9 | 101,8 | 64,2 | — | 118,0 | 65,4 | 28,0 | 122,6 | 66,5 | 52,3 | 113,0 |
| **25** Cultivos temporários → Ciclo sucroalcooleiro | 62,7 | 97,7 | 24,6 | 65,4 | 118,0 | — | 67,4 | 100,0 | 15,0 | 60,5 | 74,4 | 29,7 |
| **33** Pastagem → Pastagem | 28,7 | 38,9 | 44,9 | 51,7 | 65,4 | 67,4 | — | 55,0 | 77,6 | 54,0 | 22,8 | 72,3 |
| **34** Pastagem → Vegetação | 55,9 | 32,0 | 86,3 | 56,7 | 28,0 | 100,0 | 55,0 | — | 103,0 | 51,2 | 35,0 | 90,1 |
| **35** Pastagem → Ciclo sucroalcooleiro | 71,0 | 104,7 | 38,1 | 68,9 | 122,6 | 15,0 | 77,6 | 103,0 | — | 61,0 | 81,0 | 22,4 |
| **43** Vegetação → Pastagem | 35,9 | 56,7 | 55,1 | 19,3 | 66,5 | 60,5 | 54,0 | 51,2 | 61,0 | — | 46,6 | 55,4 |
| **44** Vegetação → Vegetação | 36,7 | 32,2 | 56,6 | 50,5 | 52,3 | 74,4 | 22,8 | 35,0 | 81,0 | 46,6 | — | 70,2 |
| **45** Vegetação → Ciclo sucroalcooleiro | 70,4 | 97,2 | 43,1 | 68,3 | 113,0 | 29,7 | 72,3 | 90,1 | 22,4 | 55,4 | 70,2 | — |

Pares abaixo de ΔE 25 nas transições:

| par | ΔE | observação |
|---|---|---|
| 25 `#DB577E` × 35 `#BD2855` | 15,0 | mesmo grupo "Expansão do ciclo sucroalcooleiro" |
| 23 `#D2A04B` × 43 `#9B7027` | 19,3 | mesmo grupo "Conversão para pastagem" |
| 35 `#BD2855` × 45 `#7E1B39` | 22,4 | mesmo grupo "Expansão do ciclo sucroalcooleiro" |
| 33 `#B3C6BC` × 44 `#71987D` | 22,8 | mesmo grupo "Permanência" |
| 15 `#E892AB` × 25 `#DB577E` | 24,6 | mesmo grupo "Expansão do ciclo sucroalcooleiro" |

Contraste contra o bege da carta topográfica (`#F8F8D2`), abaixo de
ΔE 25:

| classe | ΔE contra o bege |
|---|---|
| 13 `#E4C795` (Café → Pastagem) | 20,7 |
| 33 `#B3C6BC` (Pastagem → Pastagem) | 24,2 |

*"Estes pares ficam pendentes de avaliação do autor; nenhuma cor foi alterada
por iniciativa própria."* Mitigação já existente, que não substitui o relato: na
legenda de transições os itens são agrupados por processo, com subtítulo e
subtotal, de modo que distinguir 35 de 25 no mapa é menos necessário — os dois
pertencem a "Expansão do ciclo sucroalcooleiro" —, e o popup informa o código e
os dois anos.

### 7.4 Divergência deliberada de cor do Ciclo sucroalcooleiro

*"CICLO SUCROALCOOLEIRO usa `#B5295A` no site e `#8B1E3F` nas figuras
impressas da dissertação. A troca foi decidida pelo autor para elevar o contraste
contra CAFÉ `#550000` — ΔE (CIE76) de 24,9 para 38,4. A divergência é
deliberada, porque as figuras impressas e o site têm públicos distintos; não é
inconsistência de simbologia."*

O "~45" citado no adendo não se reproduz nesta medição: o ganho é real, de
24,9 para 38,4, e é esse o número que vai aos documentos.


## 8. Nomenclatura e divergências registradas

Fonte autoritativa dos códigos 1..5:
`OBJETIVOA/scripts/classification_objetiva/config.py` (`USO_DICT`, `USO_CAFE`),
coincidente com as tabelas de área de 24/11 e com
`legenda_transicoes_uso_1974.csv`.

| cód | rótulo canônico (pipeline) | exibição no site |
|---|---|---|
| 0 | MASCARADO (urbano, água, área úmida e sem dado) | Mascarado (urbano, água, área úmida) |
| 1 | CAFÉ | Café |
| 2 | CULTIVOS TEMPORÁRIOS | Cultivos temporários |
| 3 | PASTAGEM | Pastagem |
| 4 | VEGETAÇÃO | Vegetação |
| 5 | CICLO SUCROALCOOLEIRO | Ciclo sucroalcooleiro |

Para o **código 0 as três fontes do acervo divergem**:

| fonte | rótulo do código 0 |
|---|---|
| `OBJETIVOA/scripts/classification_objetiva/config.py (USO_1974_DICT[0])` | URBANO DA CARTA |
| `OBJETIVOA/scripts_backup_pre_importancia/classification_objetiva/05_harmonize_1974.py (cabeçalho)` | MASCARADO (urbano - Mapbiomas_urban_2024) |
| `tabelas/area_uso_1974_1985_2025.csv (linha MASCARADO)` | MASCARADO (urbano, água, área úmida e sem dado) |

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


## 9. Camadas auxiliares de referência

Contrato de leitura aplicado a cada fonte, na ordem: bbox da extensão do raster
reprojetada para o CRS da fonte (com folga de 0,01 grau ou 1.200 m) →
`read_file` com `layer` explícito → `to_crs(4326)` → `clip` em 4326 → seleção de
atributos → 6 casas decimais → `.js`. Layer inexistente ou CRS diferente do
declarado aborta o pipeline; arquivo ausente ou recorte vazio apenas avisa e pula
a camada.

| camada | arquivo | layer | CRS de origem | feições | vértices | medida | KB | data do arquivo |
|---|---|---|---|---|---|---|---|---|
| drenagem | geoft_bho_2017_trecho_drenagem.gpkg | `geoft_bho_2017_trecho_drenagem` | EPSG:4674 | 236 | 3.027 | 249,6 km | 94,6 | 22/08/2026 |
| rodovias | rodovias.shp | `rodovias` | EPSG:4326 | 10 | 78 | 66,9 km | 3,4 | 24/08/2007 |
| limite_municipal | AltoAlegre_aoi.shp | `AltoAlegre_aoi` | EPSG:4674 | 1 | 1.346 | 31.837,4258 ha | 31,4 | 29/03/2026 |

Comprimentos e áreas medidos em EPSG:32722 sobre as geometrias já recortadas.

### 9.1 Drenagem: quilometragem e ordem de Strahler

Fonte escolhida por teste: a base nacional BHO/ANA 2017
(`geoft_bho_2017_trecho_drenagem.gpkg`), que cobre as 16 células de uma grade 4×4
sobre a extensão do raster. As alternativas por UGRHI foram recusadas porque a
área fica sobre o divisor de águas e deixariam um quadrante sem rio
(`design_rev3_congelado.md` §6.1).

Camada publicada: **236 feições, 249,6 km**, 10 cursos nomeados.
Distribuição de `nustrahler` na camada publicada: 1 → 120, 2 → 56, 3 → 51, 4 → 9 (soma 236).
Nenhuma feição ficou com `ordem` nula: o pipeline grava inteiro em
1..6, com 1 como padrão, porque ordem nula produziria largura de
linha NaN no mapa — linha invisível, sem erro de console.

Cursos nomeados: Córrego Baguaçu, Córrego Padre Claro, Córrego Pau-d'alho, Córrego da Cigarra, Córrego do Capitão Honorário, Córrego do Jacuzinho, Córrego do Matão, Ribeirão Bonito, Ribeirão Grande, Rio Aguapeí ou Feio.

Atributos publicados: `nome` (de `noriocomp`, string vazia quando nulo) e
`ordem` (de `nustrahler`); todo o resto é descartado.

### 9.2 Rodovias

`rodovias.shp` (malha estadual, DBF de 24/08/2007): 10 feições e 66,9 km dentro da
extensão do raster. Classes: Rodovia (6), Outras Estradas (4). Pavimentação: Não Pavimentada (2), Sem Informação (4), Pavimentada (4). Siglas: (sem sigla) (6), SP-419 (4) —
`nm_nome` é "Sem Toponímia na Carta Impressa" em todas as feições, por isso o rótulo usa somente a sigla,
e a sigla vazia significa exatamente isso.

### 9.3 Limite municipal

`AltoAlegre_aoi.shp` (EPSG:4674) reprojetado para 4326 e publicado como
`dados/limite_municipal.js`: 1 feição, 1.346 vértices, 31.837,4258 ha em EPSG:32722.
Desenhado apenas como contorno, sem atributo e sem número publicado; o
identificador `limite_municipal` é o mesmo em `FONTES_AUX`, no arquivo gerado e
no registro do site.
