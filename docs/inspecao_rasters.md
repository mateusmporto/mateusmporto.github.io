# Inspeção dos rasters de entrada

Gerado por `pipeline/01_inspecionar.py` em 2026-12-05. Todos os arquivos foram
abertos **em modo leitura**; `gdalinfo -stats` não foi executado em momento
algum (criaria `.aux.xml` ao lado dos rasters do acervo).

## 1. Grade comum

| arquivo | tamanho | CRS | origem (UL) | pixel | NoData | modificado |
|---|---|---|---|---|---|---|
| `uso_1974.tif` | 909×648 | EPSG:4326 | -50.305745742 / -21.527227469 | 0.00026949458523585647 | 255 | 24/11/2026 |
| `uso_2025.tif` | 909×648 | EPSG:4326 | -50.305745742 / -21.527227469 | 0.00026949458523585647 | 255 | 24/11/2026 |
| `transicao_uso_1974_2025.tif` | 909×648 | EPSG:4326 | -50.305745742 / -21.527227469 | 0.00026949458523585647 | 0 | 24/11/2026 |
| `transicao_harm_1974_2025.tif` | 909×648 | EPSG:4326 | -50.305745742 / -21.527227469 | 0.00026949458523585647 | 0 | 07/09/2026 |

Extensão em EPSG:4326: `-50.305746 / -21.701860 / -50.060775 / -21.527227`.
Os quatro arquivos compartilham exatamente a mesma grade, o que permite
comparação pixel a pixel.

Atenção: **o NoData das transições é 0, não 255**. Mascarar por 255 manteria os
212.534 px de valor 0 do raster de transições como se fossem uma classe.

Célula geodésica (WGS84), medida linha por linha: **833.1148 m²** na primeira
linha, **832.6246 m²** no centro, **832.1341 m²** na última
(variação 0.12%).

Arquivos auxiliares preexistentes na origem (de 12/09, não criados por este
pipeline e **não** apagados): `transicao_harm_1974_2025.tif.aux.xml` e
`transicao_harm_1974_2025.tif.ovr`.

## 2. Valores presentes (contagem exata de pixels)

### `uso_1974.tif`

382.152 px válidos (≠ 255) em 589.032 px da grade

| valor | classe | pixels | % dos px válidos |
|---|---|---|---|
| 0 | Mascarado (urbano, água, área úmida) | 1.411 | 0,37 |
| 1 | Café | 104.631 | 27,38 |
| 2 | Cultivos temporários | 37.775 | 9,88 |
| 3 | Pastagem | 221.503 | 57,96 |
| 4 | Vegetação | 16.832 | 4,40 |
| 255 | NoData | 206.880 | — |

### `uso_2025.tif`

378.898 px válidos (≠ 255) em 589.032 px da grade

| valor | classe | pixels | % dos px válidos |
|---|---|---|---|
| 3 | Pastagem | 56.486 | 14,91 |
| 4 | Vegetação | 28.511 | 7,52 |
| 5 | Ciclo sucroalcooleiro | 293.901 | 77,57 |
| 255 | NoData | 210.134 | — |

### `transicao_uso_1974_2025.tif`

376.498 px válidos (≠ 0) em 589.032 px da grade

| valor | classe | pixels | % dos px válidos |
|---|---|---|---|
| 0 | NoData | 212.534 | — |
| 13 | Café → Pastagem | 11.583 | 3,08 |
| 14 | Café → Vegetação | 3.557 | 0,94 |
| 15 | Café → Ciclo sucroalcooleiro | 88.970 | 23,63 |
| 23 | Cultivos temporários → Pastagem | 3.882 | 1,03 |
| 24 | Cultivos temporários → Vegetação | 1.515 | 0,40 |
| 25 | Cultivos temporários → Ciclo sucroalcooleiro | 32.157 | 8,54 |
| 33 | Pastagem → Pastagem | 39.933 | 10,61 |
| 34 | Pastagem → Vegetação | 15.533 | 4,13 |
| 35 | Pastagem → Ciclo sucroalcooleiro | 162.715 | 43,22 |
| 43 | Vegetação → Pastagem | 919 | 0,24 |
| 44 | Vegetação → Vegetação | 6.906 | 1,83 |
| 45 | Vegetação → Ciclo sucroalcooleiro | 8.828 | 2,34 |

### `transicao_harm_1974_2025.tif`

376.498 px válidos (≠ 0) em 589.032 px da grade

| valor | classe | pixels | % dos px válidos |
|---|---|---|---|
| 0 | NoData | 212.534 | — |
| 13 | Café → Pastagem | 33.324 | 8,85 |
| 14 | Café → Vegetação | 5.193 | 1,38 |
| 15 | Café → Ciclo sucroalcooleiro | 65.593 | 17,42 |
| 23 | Cultivos temporários → Pastagem | 11.903 | 3,16 |
| 24 | Cultivos temporários → Vegetação | 2.179 | 0,58 |
| 25 | Cultivos temporários → Ciclo sucroalcooleiro | 23.472 | 6,23 |
| 33 | Pastagem → Pastagem | 76.905 | 20,43 |
| 34 | Pastagem → Vegetação | 19.193 | 5,10 |
| 35 | Pastagem → Ciclo sucroalcooleiro | 122.083 | 32,43 |
| 43 | Vegetação → Pastagem | 3.016 | 0,80 |
| 44 | Vegetação → Vegetação | 7.210 | 1,92 |
| 45 | Vegetação → Ciclo sucroalcooleiro | 6.427 | 1,71 |


## 3. Qual CSV de legenda corresponde ao raster de transições

Códigos observados no raster publicado: 13, 14, 15, 23, 24, 25, 33, 34, 35, 43, 44, 45.

| CSV candidato | códigos | cobre os 12 observados? | colunas |
|---|---|---|---|
| `legenda_transicoes.csv` | 11..66 (36 linhas) | sim | `classe_origem`, `classe_destino` |
| `legenda_transicoes_uso.csv` | 22..55 (16 linhas) | não (falta [13, 14, 15]) | `uso_origem`, `uso_destino` |
| `legenda_transicoes_harmonizadas.csv` | 11..55 (25 linhas) | sim | `classe_origem`, `classe_destino` |
| `legenda_transicoes_uso_1974.csv` | 0..55 (26 linhas) | sim | `uso_origem`, `uso_destino` |

Legenda adotada: **`legenda_transicoes_uso_1974.csv`** (acentuada, com `CULTIVOS TEMPORÁRIOS`), par
de `transicoes_uso_1974_area.csv`. A correspondência é verificada por área na
etapa 02, não assumida pelo nome do arquivo.

## 4. Coerência da transição (guarda-corpo de reprodutibilidade)

Tabulação cruzada derivada aqui: `código = uso_1974 × 10 + uso_2025`, calculada
na interseção das pegadas (excluindo `uso_1974 == 0`, mascarado, e os NoData dos
dois anos). `FONTE_TRANSICOES = "uso_1974_2025"`; divergência acima de
1% dos pixels válidos aborta o pipeline.

| raster | px divergentes da tabulação cruzada | % da pegada |
|---|---|---|
| `transicao_uso_1974_2025.tif` | 0 | 0,00 |
| `transicao_harm_1974_2025.tif` | 83.125 | 22,08 |

| código | px na tabulação cruzada | px em `transicao_uso_1974_2025` | px em `transicao_harm_1974_2025` |
|---|---|---|---|
| 13 | 11.583 | 11.583 | 33.324 |
| 14 | 3.557 | 3.557 | 5.193 |
| 15 | 88.970 | 88.970 | 65.593 |
| 23 | 3.882 | 3.882 | 11.903 |
| 24 | 1.515 | 1.515 | 2.179 |
| 25 | 32.157 | 32.157 | 23.472 |
| 33 | 39.933 | 39.933 | 76.905 |
| 34 | 15.533 | 15.533 | 19.193 |
| 35 | 162.715 | 162.715 | 122.083 |
| 43 | 919 | 919 | 3.016 |
| 44 | 6.906 | 6.906 | 7.210 |
| 45 | 8.828 | 8.828 | 6.427 |

O raster publicado reproduz a tabulação cruzada **sem um único pixel de
divergência**. O `harm` (07/09) divergiu em 83.125 px, motivo pelo qual foi
abandonado (ver `docs/conferencia_dados.md`, seção de comparação).
