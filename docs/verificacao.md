# Verificação no navegador — OBJETIVOD_WEB

Documento **gerado** por `pipeline/verificar_site.py --completo`; não editar à mão. Ele é a evidência da verificação exigida pela seção 13 do design: cada número abaixo saiu da execução registrada aqui.

## 1. Quando, onde e com o quê

| item | valor |
| --- | --- |
| data e hora do início | 2026-12-05 09:03:04 |
| data e hora do fim | 2026-12-05 09:06:27 |
| duração | 203.2 s |
| site verificado | `/home/mateus/CYAN/07_TEMP/06_DISSERTACAO-001/OBJETIVOD_WEB` |
| comando do servidor | `/home/mateus/anaconda3/bin/python3 -m http.server 43895 --bind 127.0.0.1 --directory /tmp/verif_pages` |
| URL do site (subdiretório simulado) | http://127.0.0.1:43895/objetivod-web/ |
| URL do export antigo (somente leitura) | http://127.0.0.1:43895/objetivod-antigo/ |
| URL em file:// | `file:///home/mateus/CYAN/07_TEMP/06_DISSERTACAO-001/OBJETIVOD_WEB/index.html` |
| Chrome | 145.0.7632.116 |
| driver | Playwright 1.65.3 (channel=chrome, Chrome do sistema, sem download de browser) |
| Python | 3.12.4 |
| Pillow | 12.1.1 |
| sistema | Linux 7.0.0-43-generic |
| viewport | 1366x768 (14_mobile em 414x896) |
| comando desta verificação | `cd /home/mateus/CYAN/07_TEMP/06_DISSERTACAO-001/OBJETIVOD_WEB && PYTHONPATH=/tmp/pyverif python3 pipeline/verificar_site.py --completo` |

O servidor publica o diretório **pai** e o site entra por um link simbólico (`/tmp/verif_pages/objetivod-web`), de modo que o site é visto sob um subdiretório, como no GitHub Pages: qualquer caminho absoluto quebraria. O export antigo entra como segundo link apenas para a comparação visual; `http.server` só atende GET e a pasta de origem não é modificada.

## 2. Roteiro e screenshots (`docs/verificacao/`)

| arquivo | tamanho | o que mostra |
| --- | --- | --- |
| `01_visao_geral.png` | 1428.4 KB | Carga inicial em 1366x768: 1974 ativa, base ctm50, opacidade 80%, vista inicial z12 |
| `02_uso_1974.png` | 1235.2 KB | Uso e ocupacao 1974 (5 classes) com a legenda correspondente, area enquadrada |
| `03_uso_2025.png` | 1385.0 KB | Uso e ocupacao 2025 (3 classes) com a legenda correspondente |
| `04_transicoes.png` | 1421.5 KB | Transicao compatibilizada 1974-2025 (12 classes, 4 grupos com subtotal) |
| `05_comparacao_swipe.png` | 1319.6 KB | Modo comparar com a cortina em 50%: 1974 a esquerda, 2025 a direita |
| `05b_comparacao_cortina20.png` | 1381.9 KB | Mesma vista com a cortina em 20%: o recorte acompanha a alca |
| `05c_pos_comparar.png` | 1385.0 KB | Saida do modo comparar com 2025 ativa: a camada cobre a tela inteira, sem recorte residual |
| `06_legenda_hectares.png` | 83.0 KB | Recorte da legenda das transicoes, inteira: rotulo, hectares, percentual e subtotal por grupo (janela esticada para 961 px de altura so nesta captura) |
| `07_referencias.png` | 1169.7 KB | Drenagem (236 feicoes) e rodovias (10 feicoes) LIGADAS em z14, com rotulos: as duas camadas nao tem properties.cod e sao validadas pelo ESQUEMA proprio (achado 1) |
| `08_zoom16_bordas.png` | 428.3 KB | z16 (2.22 m/pixel no terreno) centrado na fronteira entre Pastagem (cod 3) e Vegetação (cod 4) de 1974, em lat -21.59123 / lon -50.18438 |
| `08b_zoom16_detalhe.png` | 53.9 KB | Recorte 400x300 px no centro de 08: a borda e uma aresta vetorial nitida, com o traco de 0,7 px de contorno. Ela segue a grade de 30 m da origem (degraus de ~13 px a 2.22 m/pixel), porque a vetorizacao nao acrescenta detalhe; o que desaparece e a interpolacao do pixel esticado, visivel em 09_antigo_zoom16.png |
| `09_antigo_zoom16.png` | 121.0 KB | Export antigo (qgis2web, raster PNG de 23 KB em ImageStatic) na MESMA coordenada, a 2.22 m/pixel contra 2.22 m/pixel do site novo (razao 1.00): o pixel de 30 m aparece esticado |
| `10_popup.png` | 1368.0 KB | Popup sobre a classe 35 nas transicoes |
| `10b_popup_comparar.png` | 1272.1 KB | Popup aberto NO MODO COMPARAR (prova do achado 2: a cortina nao bloqueia o singleclick) num ponto sem dado em 2025 |
| `11_sobre.png` | 667.5 KB | Painel Metodologia / Sobre: raster publicado, divergencia de 22,1%, cor divergente das figuras impressas e limite de z16 |
| `12_base_multi.png` | 1450.7 KB | Base carta topografica multiescalas (XYZ/TMS, sem reprojecao) |
| `13_base_rapideye.png` | 1450.5 KB | Base imagem de satelite RapidEye (WMS) |
| `14_mobile.png` | 185.2 KB | Viewport 414x896 com a gaveta aberta sobre o mapa, no topo do painel |

Observações por captura:

- `08b_zoom16_detalhe.png`: pixels por classe no recorte: cod 3: 4991, cod 4: 395
- `09_antigo_zoom16.png`: camadas de 2025, de transicoes e Google Labels desligadas para isolar o raster de 1974; a pasta OBJETIVOD/ foi servida por link simbolico e so recebeu GET
- `10_popup.png`: Transição compatibilizada — 1974 → 2025 |  | Classe: Pastagem → Ciclo sucroalcooleiro (código 35) |  | Área total da classe: 13.547,5787 ha (43,2%) |  | Origem (1974): Pastagem |  | Destino (2025): Ciclo sucroalcooleiro |  | lat -21,53511 / lon -50,23269
- `10b_popup_comparar.png`: Comparação 1974 × 2025 |  | 1974 (esquerda): Café (cód 1) — 8.712,6119 ha (27,4%) |  | 2025 (direita): sem dado (fora da pegada de 2025) |  | Ambos os anos são informados, mesmo fora do lado visível da cortina. |  | lat -21,54509 / lon -50,16772

A fronteira usada em `08`/`08b` está em lat -21.59123 / lon -50.18438, entre as classes 3 e 4 de 1974, a 2.22 m/pixel (z16). O export antigo foi levado à mesma coordenada a 2.22 m/pixel (razão 1.00).

## 3. Requisições ao BDGEx

A origem do número de bytes é explícita em cada linha: `cabeçalho` = `content-length` da resposta; `corpo` = `len(response.body())`, usado quando o cabeçalho não vem (resposta em `transfer-encoding: chunked`). O portão de aprovação é o **conteúdo** da imagem, decodificada com PIL: reprova imagem com um único valor de pixel. A igualdade `bytes in (334, 175)` é apenas marca informativa (decisão 5 do plano / achado 13).

| # | base | status | bytes | origem do número | formato | dimensões | cores distintas | único valor? | URL |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | ctm50 | 200 | 43.944 | cabecalho | PNG | 256x256 | 171 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.708984375%2C-50.09765625%2C-21.62109375` |
| 2 | ctm50 | 200 | 48.940 | cabecalho | PNG | 256x256 | 255 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.2734375%2C-21.62109375%2C-50.185546875%2C-21.533203125` |
| 3 | ctm50 | 200 | 46.365 | cabecalho | PNG | 256x256 | 173 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.62109375%2C-50.09765625%2C-21.533203125` |
| 4 | ctm50 | 200 | 40.466 | cabecalho | PNG | 256x256 | 256 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.533203125%2C-50.09765625%2C-21.4453125` |
| 5 | ctm50 | 200 | 47.372 | cabecalho | PNG | 256x256 | 255 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.2734375%2C-21.708984375%2C-50.185546875%2C-21.62109375` |
| 6 | ctm50 | 200 | 46.007 | cabecalho | PNG | 256x256 | 162 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.09765625%2C-21.62109375%2C-50.009765625%2C-21.533203125` |
| 7 | ctm50 | 200 | 44.161 | cabecalho | PNG | 256x256 | 162 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.09765625%2C-21.708984375%2C-50.009765625%2C-21.62109375` |
| 8 | ctm50 | 200 | 46.835 | cabecalho | PNG | 256x256 | 255 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.2734375%2C-21.533203125%2C-50.185546875%2C-21.4453125` |
| 9 | ctm50 | 200 | 43.293 | cabecalho | PNG | 256x256 | 255 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.2734375%2C-21.796875%2C-50.185546875%2C-21.708984375` |
| 10 | ctm50 | 200 | 41.642 | cabecalho | PNG | 256x256 | 255 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.796875%2C-50.09765625%2C-21.708984375` |
| 11 | ctm50 | 200 | 44.845 | cabecalho | PNG | 256x256 | 170 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.361328125%2C-21.62109375%2C-50.2734375%2C-21.533203125` |
| 12 | ctm50 | 200 | 44.701 | cabecalho | PNG | 256x256 | 255 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.09765625%2C-21.533203125%2C-50.009765625%2C-21.4453125` |
| 13 | ctm50 | 200 | 44.403 | cabecalho | PNG | 256x256 | 174 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.361328125%2C-21.708984375%2C-50.2734375%2C-21.62109375` |
| 14 | ctm50 | 200 | 39.630 | cabecalho | PNG | 256x256 | 254 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.009765625%2C-21.62109375%2C-49.921875%2C-21.533203125` |
| 15 | ctm50 | 200 | 45.767 | cabecalho | PNG | 256x256 | 256 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.361328125%2C-21.533203125%2C-50.2734375%2C-21.4453125` |
| 16 | ctm50 | 200 | 44.840 | cabecalho | PNG | 256x256 | 255 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.09765625%2C-21.796875%2C-50.009765625%2C-21.708984375` |
| 17 | ctm50 | 200 | 44.223 | cabecalho | PNG | 256x256 | 255 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.361328125%2C-21.796875%2C-50.2734375%2C-21.708984375` |
| 18 | ctm50 | 200 | 42.420 | cabecalho | PNG | 256x256 | 255 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.009765625%2C-21.708984375%2C-49.921875%2C-21.62109375` |
| 19 | ctm50 | 200 | 46.607 | cabecalho | PNG | 256x256 | 254 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.009765625%2C-21.533203125%2C-49.921875%2C-21.4453125` |
| 20 | ctm50 | 200 | 35.433 | cabecalho | PNG | 256x256 | 256 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.009765625%2C-21.796875%2C-49.921875%2C-21.708984375` |
| 21 | ctm50 | 200 | 44.074 | cabecalho | PNG | 256x256 | 212 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.62109375%2C-50.1416015625%2C-21.5771484375` |
| 22 | ctm50 | 200 | 46.011 | cabecalho | PNG | 256x256 | 192 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.2294921875%2C-21.5771484375%2C-50.185546875%2C-21.533203125` |
| 23 | ctm50 | 200 | 45.834 | cabecalho | PNG | 256x256 | 202 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.6650390625%2C-50.1416015625%2C-21.62109375` |
| 24 | ctm50 | 200 | 42.199 | cabecalho | PNG | 256x256 | 201 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.2294921875%2C-21.6650390625%2C-50.185546875%2C-21.62109375` |
| 25 | ctm50 | 200 | 43.928 | cabecalho | PNG | 256x256 | 210 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.2294921875%2C-21.62109375%2C-50.185546875%2C-21.5771484375` |
| 26 | ctm50 | 200 | 50.502 | cabecalho | PNG | 256x256 | 200 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.5771484375%2C-50.1416015625%2C-21.533203125` |
| 27 | ctm50 | 200 | 42.373 | cabecalho | PNG | 256x256 | 195 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1416015625%2C-21.5771484375%2C-50.09765625%2C-21.533203125` |
| 28 | ctm50 | 200 | 47.315 | cabecalho | PNG | 256x256 | 204 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1416015625%2C-21.62109375%2C-50.09765625%2C-21.5771484375` |
| 29 | ctm50 | 200 | 46.401 | cabecalho | PNG | 256x256 | 193 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1416015625%2C-21.6650390625%2C-50.09765625%2C-21.62109375` |
| 30 | ctm50 | 200 | 40.397 | cabecalho | PNG | 256x256 | 209 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.708984375%2C-50.1416015625%2C-21.6650390625` |
| 31 | ctm50 | 200 | 47.032 | cabecalho | PNG | 256x256 | 254 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.2734375%2C-21.62109375%2C-50.2294921875%2C-21.5771484375` |
| 32 | ctm50 | 200 | 37.795 | cabecalho | PNG | 256x256 | 194 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.2294921875%2C-21.708984375%2C-50.185546875%2C-21.6650390625` |
| 33 | ctm50 | 200 | 44.592 | cabecalho | PNG | 256x256 | 256 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.2734375%2C-21.5771484375%2C-50.2294921875%2C-21.533203125` |
| 34 | ctm50 | 200 | 48.948 | cabecalho | PNG | 256x256 | 254 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.2734375%2C-21.6650390625%2C-50.2294921875%2C-21.62109375` |
| 35 | ctm50 | 200 | 35.340 | cabecalho | PNG | 256x256 | 191 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1416015625%2C-21.708984375%2C-50.09765625%2C-21.6650390625` |
| 36 | ctm50 | 200 | 43.613 | cabecalho | PNG | 256x256 | 255 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.2734375%2C-21.708984375%2C-50.2294921875%2C-21.6650390625` |
| 37 | ctm50 | 200 | 44.873 | cabecalho | PNG | 256x256 | 200 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.09765625%2C-21.62109375%2C-50.0537109375%2C-21.5771484375` |
| 38 | ctm50 | 200 | 43.642 | cabecalho | PNG | 256x256 | 195 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.09765625%2C-21.6650390625%2C-50.0537109375%2C-21.62109375` |
| 39 | ctm50 | 200 | 44.758 | cabecalho | PNG | 256x256 | 196 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.09765625%2C-21.5771484375%2C-50.0537109375%2C-21.533203125` |
| 40 | ctm50 | 200 | 36.710 | cabecalho | PNG | 256x256 | 190 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.09765625%2C-21.708984375%2C-50.0537109375%2C-21.6650390625` |
| 41 | ctm50 | 200 | 21.409 | cabecalho | PNG | 256x256 | 216 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1910400390625%2C-21.6156005859375%2C-50.185546875%2C-21.610107421875` |
| 42 | ctm50 | 200 | 23.382 | cabecalho | PNG | 256x256 | 227 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1910400390625%2C-21.62109375%2C-50.185546875%2C-21.6156005859375` |
| 43 | ctm50 | 200 | 23.088 | cabecalho | PNG | 256x256 | 228 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.6156005859375%2C-50.1800537109375%2C-21.610107421875` |
| 44 | ctm50 | 200 | 24.326 | cabecalho | PNG | 256x256 | 219 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.6265869140625%2C-50.1800537109375%2C-21.62109375` |
| 45 | ctm50 | 200 | 24.890 | cabecalho | PNG | 256x256 | 231 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1800537109375%2C-21.6156005859375%2C-50.174560546875%2C-21.610107421875` |
| 46 | ctm50 | 200 | 24.445 | cabecalho | PNG | 256x256 | 224 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.62109375%2C-50.1800537109375%2C-21.6156005859375` |
| 47 | ctm50 | 200 | 24.747 | cabecalho | PNG | 256x256 | 227 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1910400390625%2C-21.6265869140625%2C-50.185546875%2C-21.62109375` |
| 48 | ctm50 | 200 | 23.428 | cabecalho | PNG | 256x256 | 218 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1800537109375%2C-21.6265869140625%2C-50.174560546875%2C-21.62109375` |
| 49 | ctm50 | 200 | 23.887 | cabecalho | PNG | 256x256 | 208 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.610107421875%2C-50.1800537109375%2C-21.6046142578125` |
| 50 | ctm50 | 200 | 24.853 | cabecalho | PNG | 256x256 | 223 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1800537109375%2C-21.62109375%2C-50.174560546875%2C-21.6156005859375` |
| 51 | ctm50 | 200 | 21.125 | cabecalho | PNG | 256x256 | 227 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1910400390625%2C-21.610107421875%2C-50.185546875%2C-21.6046142578125` |
| 52 | ctm50 | 200 | 19.709 | cabecalho | PNG | 256x256 | 228 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1800537109375%2C-21.610107421875%2C-50.174560546875%2C-21.6046142578125` |
| 53 | ctm50 | 200 | 21.466 | cabecalho | PNG | 256x256 | 232 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.196533203125%2C-21.6156005859375%2C-50.1910400390625%2C-21.610107421875` |
| 54 | ctm50 | 200 | 18.333 | cabecalho | PNG | 256x256 | 206 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.196533203125%2C-21.62109375%2C-50.1910400390625%2C-21.6156005859375` |
| 55 | ctm50 | 200 | 24.122 | cabecalho | PNG | 256x256 | 213 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.174560546875%2C-21.62109375%2C-50.1690673828125%2C-21.6156005859375` |
| 56 | ctm50 | 200 | 24.123 | cabecalho | PNG | 256x256 | 207 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.174560546875%2C-21.6156005859375%2C-50.1690673828125%2C-21.610107421875` |
| 57 | ctm50 | 200 | 22.615 | cabecalho | PNG | 256x256 | 225 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.196533203125%2C-21.6265869140625%2C-50.1910400390625%2C-21.62109375` |
| 58 | ctm50 | 200 | 23.475 | cabecalho | PNG | 256x256 | 229 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.196533203125%2C-21.610107421875%2C-50.1910400390625%2C-21.6046142578125` |
| 59 | ctm50 | 200 | 22.565 | cabecalho | PNG | 256x256 | 220 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.174560546875%2C-21.6265869140625%2C-50.1690673828125%2C-21.62109375` |
| 60 | ctm50 | 200 | 16.946 | cabecalho | PNG | 256x256 | 209 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.174560546875%2C-21.610107421875%2C-50.1690673828125%2C-21.6046142578125` |
| 61 | ctm_multi | 200 | 51.482 | cabecalho | PNG | 256x256 | 255 | não | `https://bdgex.eb.mil.br/mapcache/tms/1.0.0/ctmmultiescalas_mercator@GoogleMapsCompatible/12/1477/1797.png` |
| 62 | ctm_multi | 200 | 60.809 | cabecalho | PNG | 256x256 | 161 | não | `https://bdgex.eb.mil.br/mapcache/tms/1.0.0/ctmmultiescalas_mercator@GoogleMapsCompatible/12/1478/1796.png` |
| 63 | ctm_multi | 200 | 58.269 | cabecalho | PNG | 256x256 | 171 | não | `https://bdgex.eb.mil.br/mapcache/tms/1.0.0/ctmmultiescalas_mercator@GoogleMapsCompatible/12/1477/1795.png` |
| 64 | ctm_multi | 200 | 60.562 | cabecalho | PNG | 256x256 | 172 | não | `https://bdgex.eb.mil.br/mapcache/tms/1.0.0/ctmmultiescalas_mercator@GoogleMapsCompatible/12/1477/1796.png` |
| 65 | ctm_multi | 200 | 62.017 | cabecalho | PNG | 256x256 | 255 | não | `https://bdgex.eb.mil.br/mapcache/tms/1.0.0/ctmmultiescalas_mercator@GoogleMapsCompatible/12/1476/1795.png` |
| 66 | ctm_multi | 200 | 63.649 | cabecalho | PNG | 256x256 | 256 | não | `https://bdgex.eb.mil.br/mapcache/tms/1.0.0/ctmmultiescalas_mercator@GoogleMapsCompatible/12/1476/1796.png` |
| 67 | ctm_multi | 200 | 58.584 | cabecalho | PNG | 256x256 | 164 | não | `https://bdgex.eb.mil.br/mapcache/tms/1.0.0/ctmmultiescalas_mercator@GoogleMapsCompatible/12/1478/1795.png` |
| 68 | ctm_multi | 200 | 61.182 | cabecalho | PNG | 256x256 | 254 | não | `https://bdgex.eb.mil.br/mapcache/tms/1.0.0/ctmmultiescalas_mercator@GoogleMapsCompatible/12/1476/1797.png` |
| 69 | ctm_multi | 200 | 57.876 | cabecalho | PNG | 256x256 | 169 | não | `https://bdgex.eb.mil.br/mapcache/tms/1.0.0/ctmmultiescalas_mercator@GoogleMapsCompatible/12/1475/1796.png` |
| 70 | ctm_multi | 200 | 51.988 | cabecalho | PNG | 256x256 | 256 | não | `https://bdgex.eb.mil.br/mapcache/tms/1.0.0/ctmmultiescalas_mercator@GoogleMapsCompatible/12/1477/1794.png` |
| 71 | ctm_multi | 200 | 54.199 | cabecalho | PNG | 256x256 | 255 | não | `https://bdgex.eb.mil.br/mapcache/tms/1.0.0/ctmmultiescalas_mercator@GoogleMapsCompatible/12/1476/1794.png` |
| 72 | ctm_multi | 200 | 58.202 | cabecalho | PNG | 256x256 | 168 | não | `https://bdgex.eb.mil.br/mapcache/tms/1.0.0/ctmmultiescalas_mercator@GoogleMapsCompatible/12/1475/1795.png` |
| 73 | ctm_multi | 200 | 57.529 | cabecalho | PNG | 256x256 | 255 | não | `https://bdgex.eb.mil.br/mapcache/tms/1.0.0/ctmmultiescalas_mercator@GoogleMapsCompatible/12/1478/1797.png` |
| 74 | ctm_multi | 200 | 58.989 | cabecalho | PNG | 256x256 | 255 | não | `https://bdgex.eb.mil.br/mapcache/tms/1.0.0/ctmmultiescalas_mercator@GoogleMapsCompatible/12/1475/1797.png` |
| 75 | ctm_multi | 200 | 57.505 | cabecalho | PNG | 256x256 | 256 | não | `https://bdgex.eb.mil.br/mapcache/tms/1.0.0/ctmmultiescalas_mercator@GoogleMapsCompatible/12/1478/1794.png` |
| 76 | ctm_multi | 200 | 57.059 | cabecalho | PNG | 256x256 | 256 | não | `https://bdgex.eb.mil.br/mapcache/tms/1.0.0/ctmmultiescalas_mercator@GoogleMapsCompatible/12/1475/1794.png` |
| 77 | ctm50 | 200 | 46.365 | cabecalho | PNG | 256x256 | 173 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.62109375%2C-50.09765625%2C-21.533203125` |
| 78 | ctm50 | 200 | 43.944 | cabecalho | PNG | 256x256 | 171 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.708984375%2C-50.09765625%2C-21.62109375` |
| 79 | ctm50 | 200 | 48.940 | cabecalho | PNG | 256x256 | 255 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.2734375%2C-21.62109375%2C-50.185546875%2C-21.533203125` |
| 80 | ctm50 | 200 | 47.372 | cabecalho | PNG | 256x256 | 255 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.2734375%2C-21.708984375%2C-50.185546875%2C-21.62109375` |
| 81 | ctm50 | 200 | 46.007 | cabecalho | PNG | 256x256 | 162 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.09765625%2C-21.62109375%2C-50.009765625%2C-21.533203125` |
| 82 | ctm50 | 200 | 40.466 | cabecalho | PNG | 256x256 | 256 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.533203125%2C-50.09765625%2C-21.4453125` |
| 83 | ctm50 | 200 | 44.161 | cabecalho | PNG | 256x256 | 162 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.09765625%2C-21.708984375%2C-50.009765625%2C-21.62109375` |
| 84 | ctm50 | 200 | 46.835 | cabecalho | PNG | 256x256 | 255 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.2734375%2C-21.533203125%2C-50.185546875%2C-21.4453125` |
| 85 | ctm50 | 200 | 41.642 | cabecalho | PNG | 256x256 | 255 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.796875%2C-50.09765625%2C-21.708984375` |
| 86 | ctm50 | 200 | 44.845 | cabecalho | PNG | 256x256 | 170 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.361328125%2C-21.62109375%2C-50.2734375%2C-21.533203125` |
| 87 | ctm50 | 200 | 43.293 | cabecalho | PNG | 256x256 | 255 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.2734375%2C-21.796875%2C-50.185546875%2C-21.708984375` |
| 88 | ctm50 | 200 | 44.403 | cabecalho | PNG | 256x256 | 174 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.361328125%2C-21.708984375%2C-50.2734375%2C-21.62109375` |
| 89 | ctm50 | 200 | 44.701 | cabecalho | PNG | 256x256 | 255 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.09765625%2C-21.533203125%2C-50.009765625%2C-21.4453125` |
| 90 | ctm50 | 200 | 44.840 | cabecalho | PNG | 256x256 | 255 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.09765625%2C-21.796875%2C-50.009765625%2C-21.708984375` |
| 91 | ctm50 | 200 | 45.767 | cabecalho | PNG | 256x256 | 256 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.361328125%2C-21.533203125%2C-50.2734375%2C-21.4453125` |
| 92 | ctm50 | 200 | 44.223 | cabecalho | PNG | 256x256 | 255 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.361328125%2C-21.796875%2C-50.2734375%2C-21.708984375` |
| 93 | ctm50 | 200 | 39.630 | cabecalho | PNG | 256x256 | 254 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.009765625%2C-21.62109375%2C-49.921875%2C-21.533203125` |
| 94 | ctm50 | 200 | 42.420 | cabecalho | PNG | 256x256 | 255 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.009765625%2C-21.708984375%2C-49.921875%2C-21.62109375` |
| 95 | ctm50 | 200 | 46.607 | cabecalho | PNG | 256x256 | 254 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.009765625%2C-21.533203125%2C-49.921875%2C-21.4453125` |
| 96 | ctm50 | 200 | 35.433 | cabecalho | PNG | 256x256 | 256 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.009765625%2C-21.796875%2C-49.921875%2C-21.708984375` |
| 97 | ctm50 | 200 | 53.219 | cabecalho | PNG | 256x256 | 241 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.64306640625%2C-50.16357421875%2C-21.62109375` |
| 98 | ctm50 | 200 | 52.367 | cabecalho | PNG | 256x256 | 241 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.62109375%2C-50.16357421875%2C-21.59912109375` |
| 99 | ctm50 | 200 | 41.977 | cabecalho | PNG | 256x256 | 238 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.59912109375%2C-50.16357421875%2C-21.5771484375` |
| 100 | ctm50 | 200 | 38.077 | cabecalho | PNG | 256x256 | 238 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.20751953125%2C-21.59912109375%2C-50.185546875%2C-21.5771484375` |
| 101 | ctm50 | 200 | 49.851 | cabecalho | PNG | 256x256 | 237 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.20751953125%2C-21.64306640625%2C-50.185546875%2C-21.62109375` |
| 102 | ctm50 | 200 | 52.312 | cabecalho | PNG | 256x256 | 241 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.20751953125%2C-21.62109375%2C-50.185546875%2C-21.59912109375` |
| 103 | ctm50 | 200 | 41.413 | cabecalho | PNG | 256x256 | 242 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.16357421875%2C-21.59912109375%2C-50.1416015625%2C-21.5771484375` |
| 104 | ctm50 | 200 | 41.121 | cabecalho | PNG | 256x256 | 236 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.16357421875%2C-21.62109375%2C-50.1416015625%2C-21.59912109375` |
| 105 | ctm50 | 200 | 52.680 | cabecalho | PNG | 256x256 | 242 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.6650390625%2C-50.16357421875%2C-21.64306640625` |
| 106 | ctm50 | 200 | 39.965 | cabecalho | PNG | 256x256 | 240 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.16357421875%2C-21.64306640625%2C-50.1416015625%2C-21.62109375` |
| 107 | ctm50 | 200 | 54.437 | cabecalho | PNG | 256x256 | 236 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.5771484375%2C-50.16357421875%2C-21.55517578125` |
| 108 | ctm50 | 200 | 52.975 | cabecalho | PNG | 256x256 | 237 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.20751953125%2C-21.5771484375%2C-50.185546875%2C-21.55517578125` |
| 109 | ctm50 | 200 | 41.828 | cabecalho | PNG | 256x256 | 242 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.2294921875%2C-21.59912109375%2C-50.20751953125%2C-21.5771484375` |
| 110 | ctm50 | 200 | 40.873 | cabecalho | PNG | 256x256 | 244 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.2294921875%2C-21.62109375%2C-50.20751953125%2C-21.59912109375` |
| 111 | ctm50 | 200 | 38.636 | cabecalho | PNG | 256x256 | 240 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.2294921875%2C-21.64306640625%2C-50.20751953125%2C-21.62109375` |
| 112 | ctm50 | 200 | 40.454 | cabecalho | PNG | 256x256 | 238 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.20751953125%2C-21.6650390625%2C-50.185546875%2C-21.64306640625` |
| 113 | ctm50 | 200 | 49.514 | cabecalho | PNG | 256x256 | 241 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.16357421875%2C-21.5771484375%2C-50.1416015625%2C-21.55517578125` |
| 114 | ctm50 | 200 | 39.401 | cabecalho | PNG | 256x256 | 238 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.16357421875%2C-21.6650390625%2C-50.1416015625%2C-21.64306640625` |
| 115 | ctm50 | 200 | 41.762 | cabecalho | PNG | 256x256 | 240 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.2294921875%2C-21.5771484375%2C-50.20751953125%2C-21.55517578125` |
| 116 | ctm50 | 200 | 39.743 | cabecalho | PNG | 256x256 | 240 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.2294921875%2C-21.6650390625%2C-50.20751953125%2C-21.64306640625` |
| 117 | ctm50 | 200 | 42.312 | cabecalho | PNG | 256x256 | 242 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1416015625%2C-21.59912109375%2C-50.11962890625%2C-21.5771484375` |
| 118 | ctm50 | 200 | 55.510 | cabecalho | PNG | 256x256 | 238 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1416015625%2C-21.62109375%2C-50.11962890625%2C-21.59912109375` |
| 119 | ctm50 | 200 | 52.498 | cabecalho | PNG | 256x256 | 237 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1416015625%2C-21.64306640625%2C-50.11962890625%2C-21.62109375` |
| 120 | ctm50 | 200 | 42.228 | cabecalho | PNG | 256x256 | 242 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1416015625%2C-21.5771484375%2C-50.11962890625%2C-21.55517578125` |
| 121 | ctm50 | 200 | 46.180 | cabecalho | PNG | 256x256 | 239 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1416015625%2C-21.6650390625%2C-50.11962890625%2C-21.64306640625` |
| 122 | ctm50 | 200 | 17.749 | cabecalho | PNG | 256x256 | 193 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.5936279296875%2C-50.1800537109375%2C-21.588134765625` |
| 123 | ctm50 | 200 | 13.899 | cabecalho | PNG | 256x256 | 130 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1910400390625%2C-21.59912109375%2C-50.185546875%2C-21.5936279296875` |
| 124 | ctm50 | 200 | 17.811 | cabecalho | PNG | 256x256 | 172 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1910400390625%2C-21.588134765625%2C-50.185546875%2C-21.5826416015625` |
| 125 | ctm50 | 200 | 16.335 | cabecalho | PNG | 256x256 | 187 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.588134765625%2C-50.1800537109375%2C-21.5826416015625` |
| 126 | ctm50 | 200 | 16.853 | cabecalho | PNG | 256x256 | 209 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.59912109375%2C-50.1800537109375%2C-21.5936279296875` |
| 127 | ctm50 | 200 | 16.001 | cabecalho | PNG | 256x256 | 164 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1910400390625%2C-21.5936279296875%2C-50.185546875%2C-21.588134765625` |
| 128 | ctm50 | 200 | 17.597 | cabecalho | PNG | 256x256 | 218 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1800537109375%2C-21.5936279296875%2C-50.174560546875%2C-21.588134765625` |
| 129 | ctm50 | 200 | 15.282 | cabecalho | PNG | 256x256 | 148 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1800537109375%2C-21.59912109375%2C-50.174560546875%2C-21.5936279296875` |
| 130 | ctm50 | 200 | 22.128 | cabecalho | PNG | 256x256 | 229 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.6046142578125%2C-50.1800537109375%2C-21.59912109375` |
| 131 | ctm50 | 200 | 16.406 | cabecalho | PNG | 256x256 | 207 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.5826416015625%2C-50.1800537109375%2C-21.5771484375` |
| 132 | ctm50 | 200 | 18.272 | cabecalho | PNG | 256x256 | 202 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1800537109375%2C-21.588134765625%2C-50.174560546875%2C-21.5826416015625` |
| 133 | ctm50 | 200 | 21.594 | cabecalho | PNG | 256x256 | 229 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1910400390625%2C-21.6046142578125%2C-50.185546875%2C-21.59912109375` |
| 134 | ctm50 | 200 | 15.709 | cabecalho | PNG | 256x256 | 163 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1910400390625%2C-21.5826416015625%2C-50.185546875%2C-21.5771484375` |
| 135 | ctm50 | 200 | 14.548 | cabecalho | PNG | 256x256 | 161 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.196533203125%2C-21.5936279296875%2C-50.1910400390625%2C-21.588134765625` |
| 136 | ctm50 | 200 | 12.889 | cabecalho | PNG | 256x256 | 123 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.196533203125%2C-21.59912109375%2C-50.1910400390625%2C-21.5936279296875` |
| 137 | ctm50 | 200 | 18.186 | cabecalho | PNG | 256x256 | 219 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1800537109375%2C-21.6046142578125%2C-50.174560546875%2C-21.59912109375` |
| 138 | ctm50 | 200 | 17.739 | cabecalho | PNG | 256x256 | 171 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.196533203125%2C-21.588134765625%2C-50.1910400390625%2C-21.5826416015625` |
| 139 | ctm50 | 200 | 15.978 | cabecalho | PNG | 256x256 | 217 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1800537109375%2C-21.5826416015625%2C-50.174560546875%2C-21.5771484375` |
| 140 | ctm50 | 200 | 18.815 | cabecalho | PNG | 256x256 | 209 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.196533203125%2C-21.6046142578125%2C-50.1910400390625%2C-21.59912109375` |
| 141 | ctm50 | 200 | 13.543 | cabecalho | PNG | 256x256 | 144 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.196533203125%2C-21.5826416015625%2C-50.1910400390625%2C-21.5771484375` |
| 142 | ctm50 | 200 | 14.581 | cabecalho | PNG | 256x256 | 125 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.174560546875%2C-21.5936279296875%2C-50.1690673828125%2C-21.588134765625` |
| 143 | ctm50 | 200 | 17.416 | cabecalho | PNG | 256x256 | 183 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.174560546875%2C-21.59912109375%2C-50.1690673828125%2C-21.5936279296875` |
| 144 | ctm50 | 200 | 23.473 | cabecalho | PNG | 256x256 | 221 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.174560546875%2C-21.588134765625%2C-50.1690673828125%2C-21.5826416015625` |
| 145 | ctm50 | 200 | 17.680 | cabecalho | PNG | 256x256 | 167 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.174560546875%2C-21.6046142578125%2C-50.1690673828125%2C-21.59912109375` |
| 146 | ctm50 | 200 | 24.592 | cabecalho | PNG | 256x256 | 226 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.174560546875%2C-21.5826416015625%2C-50.1690673828125%2C-21.5771484375` |
| 147 | ctm_multi | 200 | 60.562 | cabecalho | PNG | 256x256 | 172 | não | `https://bdgex.eb.mil.br/mapcache/tms/1.0.0/ctmmultiescalas_mercator@GoogleMapsCompatible/12/1477/1796.png` |
| 148 | ctm_multi | 200 | 58.269 | cabecalho | PNG | 256x256 | 171 | não | `https://bdgex.eb.mil.br/mapcache/tms/1.0.0/ctmmultiescalas_mercator@GoogleMapsCompatible/12/1477/1795.png` |
| 149 | ctm_multi | 200 | 63.649 | cabecalho | PNG | 256x256 | 256 | não | `https://bdgex.eb.mil.br/mapcache/tms/1.0.0/ctmmultiescalas_mercator@GoogleMapsCompatible/12/1476/1796.png` |
| 150 | ctm_multi | 200 | 62.017 | cabecalho | PNG | 256x256 | 255 | não | `https://bdgex.eb.mil.br/mapcache/tms/1.0.0/ctmmultiescalas_mercator@GoogleMapsCompatible/12/1476/1795.png` |
| 151 | ctm_multi | 200 | 60.809 | cabecalho | PNG | 256x256 | 161 | não | `https://bdgex.eb.mil.br/mapcache/tms/1.0.0/ctmmultiescalas_mercator@GoogleMapsCompatible/12/1478/1796.png` |
| 152 | ctm_multi | 200 | 51.482 | cabecalho | PNG | 256x256 | 255 | não | `https://bdgex.eb.mil.br/mapcache/tms/1.0.0/ctmmultiescalas_mercator@GoogleMapsCompatible/12/1477/1797.png` |
| 153 | ctm_multi | 200 | 58.584 | cabecalho | PNG | 256x256 | 164 | não | `https://bdgex.eb.mil.br/mapcache/tms/1.0.0/ctmmultiescalas_mercator@GoogleMapsCompatible/12/1478/1795.png` |
| 154 | ctm_multi | 200 | 61.182 | cabecalho | PNG | 256x256 | 254 | não | `https://bdgex.eb.mil.br/mapcache/tms/1.0.0/ctmmultiescalas_mercator@GoogleMapsCompatible/12/1476/1797.png` |
| 155 | ctm_multi | 200 | 51.988 | cabecalho | PNG | 256x256 | 256 | não | `https://bdgex.eb.mil.br/mapcache/tms/1.0.0/ctmmultiescalas_mercator@GoogleMapsCompatible/12/1477/1794.png` |
| 156 | ctm_multi | 200 | 57.876 | cabecalho | PNG | 256x256 | 169 | não | `https://bdgex.eb.mil.br/mapcache/tms/1.0.0/ctmmultiescalas_mercator@GoogleMapsCompatible/12/1475/1796.png` |
| 157 | ctm_multi | 200 | 54.199 | cabecalho | PNG | 256x256 | 255 | não | `https://bdgex.eb.mil.br/mapcache/tms/1.0.0/ctmmultiescalas_mercator@GoogleMapsCompatible/12/1476/1794.png` |
| 158 | ctm_multi | 200 | 58.202 | cabecalho | PNG | 256x256 | 168 | não | `https://bdgex.eb.mil.br/mapcache/tms/1.0.0/ctmmultiescalas_mercator@GoogleMapsCompatible/12/1475/1795.png` |
| 159 | ctm_multi | 200 | 57.529 | cabecalho | PNG | 256x256 | 255 | não | `https://bdgex.eb.mil.br/mapcache/tms/1.0.0/ctmmultiescalas_mercator@GoogleMapsCompatible/12/1478/1797.png` |
| 160 | ctm_multi | 200 | 57.505 | cabecalho | PNG | 256x256 | 256 | não | `https://bdgex.eb.mil.br/mapcache/tms/1.0.0/ctmmultiescalas_mercator@GoogleMapsCompatible/12/1478/1794.png` |
| 161 | ctm_multi | 200 | 58.989 | cabecalho | PNG | 256x256 | 255 | não | `https://bdgex.eb.mil.br/mapcache/tms/1.0.0/ctmmultiescalas_mercator@GoogleMapsCompatible/12/1475/1797.png` |
| 162 | ctm_multi | 200 | 57.059 | cabecalho | PNG | 256x256 | 256 | não | `https://bdgex.eb.mil.br/mapcache/tms/1.0.0/ctmmultiescalas_mercator@GoogleMapsCompatible/12/1475/1794.png` |
| 163 | rapideye | 200 | 58.817 | cabecalho | PNG | 256x256 | 256 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=rapideye&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.62109375%2C-50.09765625%2C-21.533203125` |
| 164 | rapideye | 200 | 60.907 | cabecalho | PNG | 256x256 | 256 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=rapideye&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.2734375%2C-21.62109375%2C-50.185546875%2C-21.533203125` |
| 165 | rapideye | 200 | 59.998 | cabecalho | PNG | 256x256 | 254 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=rapideye&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.708984375%2C-50.09765625%2C-21.62109375` |
| 166 | rapideye | 200 | 60.315 | cabecalho | PNG | 256x256 | 255 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=rapideye&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.2734375%2C-21.708984375%2C-50.185546875%2C-21.62109375` |
| 167 | rapideye | 200 | 57.651 | cabecalho | PNG | 256x256 | 256 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=rapideye&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.533203125%2C-50.09765625%2C-21.4453125` |
| 168 | rapideye | 200 | 58.689 | cabecalho | PNG | 256x256 | 256 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=rapideye&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.09765625%2C-21.62109375%2C-50.009765625%2C-21.533203125` |
| 169 | rapideye | 200 | 57.391 | cabecalho | PNG | 256x256 | 256 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=rapideye&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.09765625%2C-21.708984375%2C-50.009765625%2C-21.62109375` |
| 170 | rapideye | 200 | 60.209 | cabecalho | PNG | 256x256 | 256 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=rapideye&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.2734375%2C-21.533203125%2C-50.185546875%2C-21.4453125` |
| 171 | rapideye | 200 | 57.264 | cabecalho | PNG | 256x256 | 256 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=rapideye&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.796875%2C-50.09765625%2C-21.708984375` |
| 172 | rapideye | 200 | 59.544 | cabecalho | PNG | 256x256 | 256 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=rapideye&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.361328125%2C-21.62109375%2C-50.2734375%2C-21.533203125` |
| 173 | rapideye | 200 | 61.110 | cabecalho | PNG | 256x256 | 256 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=rapideye&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.361328125%2C-21.708984375%2C-50.2734375%2C-21.62109375` |
| 174 | rapideye | 200 | 60.253 | cabecalho | PNG | 256x256 | 256 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=rapideye&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.2734375%2C-21.796875%2C-50.185546875%2C-21.708984375` |
| 175 | rapideye | 200 | 58.277 | cabecalho | PNG | 256x256 | 256 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=rapideye&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.09765625%2C-21.533203125%2C-50.009765625%2C-21.4453125` |
| 176 | rapideye | 200 | 57.827 | cabecalho | PNG | 256x256 | 256 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=rapideye&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.09765625%2C-21.796875%2C-50.009765625%2C-21.708984375` |
| 177 | rapideye | 200 | 60.753 | cabecalho | PNG | 256x256 | 256 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=rapideye&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.361328125%2C-21.533203125%2C-50.2734375%2C-21.4453125` |
| 178 | rapideye | 200 | 56.849 | cabecalho | PNG | 256x256 | 256 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=rapideye&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.361328125%2C-21.796875%2C-50.2734375%2C-21.708984375` |
| 179 | ctm50 | 200 | 50.502 | cabecalho | PNG | 256x256 | 200 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.5771484375%2C-50.1416015625%2C-21.533203125` |
| 180 | ctm50 | 200 | 44.074 | cabecalho | PNG | 256x256 | 212 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.62109375%2C-50.1416015625%2C-21.5771484375` |
| 181 | ctm50 | 200 | 45.834 | cabecalho | PNG | 256x256 | 202 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.6650390625%2C-50.1416015625%2C-21.62109375` |
| 182 | ctm50 | 200 | 46.011 | cabecalho | PNG | 256x256 | 192 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.2294921875%2C-21.5771484375%2C-50.185546875%2C-21.533203125` |
| 183 | ctm50 | 200 | 43.928 | cabecalho | PNG | 256x256 | 210 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.2294921875%2C-21.62109375%2C-50.185546875%2C-21.5771484375` |
| 184 | ctm50 | 200 | 42.199 | cabecalho | PNG | 256x256 | 201 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.2294921875%2C-21.6650390625%2C-50.185546875%2C-21.62109375` |
| 185 | ctm50 | 200 | 40.397 | cabecalho | PNG | 256x256 | 209 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.708984375%2C-50.1416015625%2C-21.6650390625` |
| 186 | ctm50 | 200 | 37.795 | cabecalho | PNG | 256x256 | 194 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.2294921875%2C-21.708984375%2C-50.185546875%2C-21.6650390625` |
| 187 | ctm50 | 200 | 23.088 | cabecalho | PNG | 256x256 | 228 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.6156005859375%2C-50.1800537109375%2C-21.610107421875` |
| 188 | ctm50 | 200 | 24.445 | cabecalho | PNG | 256x256 | 224 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.62109375%2C-50.1800537109375%2C-21.6156005859375` |
| 189 | ctm50 | 200 | 21.409 | cabecalho | PNG | 256x256 | 216 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1910400390625%2C-21.6156005859375%2C-50.185546875%2C-21.610107421875` |
| 190 | ctm50 | 200 | 23.382 | cabecalho | PNG | 256x256 | 227 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1910400390625%2C-21.62109375%2C-50.185546875%2C-21.6156005859375` |
| 191 | ctm50 | 200 | 24.326 | cabecalho | PNG | 256x256 | 219 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.6265869140625%2C-50.1800537109375%2C-21.62109375` |
| 192 | ctm50 | 200 | 24.747 | cabecalho | PNG | 256x256 | 227 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1910400390625%2C-21.6265869140625%2C-50.185546875%2C-21.62109375` |
| 193 | ctm50 | 200 | 23.887 | cabecalho | PNG | 256x256 | 208 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.610107421875%2C-50.1800537109375%2C-21.6046142578125` |
| 194 | ctm50 | 200 | 21.125 | cabecalho | PNG | 256x256 | 227 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1910400390625%2C-21.610107421875%2C-50.185546875%2C-21.6046142578125` |
| 195 | ctm50 | 200 | 24.890 | cabecalho | PNG | 256x256 | 231 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1800537109375%2C-21.6156005859375%2C-50.174560546875%2C-21.610107421875` |
| 196 | ctm50 | 200 | 24.853 | cabecalho | PNG | 256x256 | 223 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1800537109375%2C-21.62109375%2C-50.174560546875%2C-21.6156005859375` |
| 197 | ctm50 | 200 | 23.428 | cabecalho | PNG | 256x256 | 218 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1800537109375%2C-21.6265869140625%2C-50.174560546875%2C-21.62109375` |
| 198 | ctm50 | 200 | 21.466 | cabecalho | PNG | 256x256 | 232 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.196533203125%2C-21.6156005859375%2C-50.1910400390625%2C-21.610107421875` |
| 199 | ctm50 | 200 | 18.333 | cabecalho | PNG | 256x256 | 206 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.196533203125%2C-21.62109375%2C-50.1910400390625%2C-21.6156005859375` |
| 200 | ctm50 | 200 | 22.615 | cabecalho | PNG | 256x256 | 225 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.196533203125%2C-21.6265869140625%2C-50.1910400390625%2C-21.62109375` |
| 201 | ctm50 | 200 | 19.709 | cabecalho | PNG | 256x256 | 228 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1800537109375%2C-21.610107421875%2C-50.174560546875%2C-21.6046142578125` |
| 202 | ctm50 | 200 | 23.475 | cabecalho | PNG | 256x256 | 229 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.196533203125%2C-21.610107421875%2C-50.1910400390625%2C-21.6046142578125` |
| 203 | ctm50 | 200 | 23.889 | cabecalho | PNG | 256x256 | 213 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1800537109375%2C-21.632080078125%2C-50.174560546875%2C-21.6265869140625` |
| 204 | ctm50 | 200 | 25.704 | cabecalho | PNG | 256x256 | 232 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.196533203125%2C-21.632080078125%2C-50.1910400390625%2C-21.6265869140625` |
| 205 | ctm50 | 200 | 24.009 | cabecalho | PNG | 256x256 | 202 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.185546875%2C-21.632080078125%2C-50.1800537109375%2C-21.6265869140625` |
| 206 | ctm50 | 200 | 25.043 | cabecalho | PNG | 256x256 | 211 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1910400390625%2C-21.632080078125%2C-50.185546875%2C-21.6265869140625` |
| 207 | ctm50 | 200 | 24.123 | cabecalho | PNG | 256x256 | 207 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.174560546875%2C-21.6156005859375%2C-50.1690673828125%2C-21.610107421875` |
| 208 | ctm50 | 200 | 24.122 | cabecalho | PNG | 256x256 | 213 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.174560546875%2C-21.62109375%2C-50.1690673828125%2C-21.6156005859375` |
| 209 | ctm50 | 200 | 22.565 | cabecalho | PNG | 256x256 | 220 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.174560546875%2C-21.6265869140625%2C-50.1690673828125%2C-21.62109375` |
| 210 | ctm50 | 200 | 16.946 | cabecalho | PNG | 256x256 | 209 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.174560546875%2C-21.610107421875%2C-50.1690673828125%2C-21.6046142578125` |
| 211 | ctm50 | 200 | 24.157 | cabecalho | PNG | 256x256 | 230 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.174560546875%2C-21.632080078125%2C-50.1690673828125%2C-21.6265869140625` |
| 212 | ctm50 | 200 | 23.232 | cabecalho | PNG | 256x256 | 231 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1690673828125%2C-21.6265869140625%2C-50.16357421875%2C-21.62109375` |
| 213 | ctm50 | 200 | 24.963 | cabecalho | PNG | 256x256 | 231 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1690673828125%2C-21.62109375%2C-50.16357421875%2C-21.6156005859375` |
| 214 | ctm50 | 200 | 24.522 | cabecalho | PNG | 256x256 | 225 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1690673828125%2C-21.6156005859375%2C-50.16357421875%2C-21.610107421875` |
| 215 | ctm50 | 200 | 24.235 | cabecalho | PNG | 256x256 | 224 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1690673828125%2C-21.632080078125%2C-50.16357421875%2C-21.6265869140625` |
| 216 | ctm50 | 200 | 24.224 | cabecalho | PNG | 256x256 | 232 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1690673828125%2C-21.610107421875%2C-50.16357421875%2C-21.6046142578125` |
| 217 | ctm50 | 200 | 19.437 | cabecalho | PNG | 256x256 | 229 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.16357421875%2C-21.632080078125%2C-50.1580810546875%2C-21.6265869140625` |
| 218 | ctm50 | 200 | 22.733 | cabecalho | PNG | 256x256 | 213 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.16357421875%2C-21.62109375%2C-50.1580810546875%2C-21.6156005859375` |
| 219 | ctm50 | 200 | 18.423 | cabecalho | PNG | 256x256 | 214 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.16357421875%2C-21.6265869140625%2C-50.1580810546875%2C-21.62109375` |
| 220 | ctm50 | 200 | 14.113 | cabecalho | PNG | 256x256 | 158 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.16357421875%2C-21.6156005859375%2C-50.1580810546875%2C-21.610107421875` |
| 221 | ctm50 | 200 | 20.323 | cabecalho | PNG | 256x256 | 211 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.16357421875%2C-21.610107421875%2C-50.1580810546875%2C-21.6046142578125` |
| 222 | ctm50 | 200 | 16.223 | cabecalho | PNG | 256x256 | 159 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1580810546875%2C-21.632080078125%2C-50.152587890625%2C-21.6265869140625` |
| 223 | ctm50 | 200 | 16.961 | cabecalho | PNG | 256x256 | 222 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1580810546875%2C-21.6265869140625%2C-50.152587890625%2C-21.62109375` |
| 224 | ctm50 | 200 | 17.110 | cabecalho | PNG | 256x256 | 218 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1580810546875%2C-21.62109375%2C-50.152587890625%2C-21.6156005859375` |
| 225 | ctm50 | 200 | 16.328 | cabecalho | PNG | 256x256 | 164 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1580810546875%2C-21.6156005859375%2C-50.152587890625%2C-21.610107421875` |
| 226 | ctm50 | 200 | 13.602 | cabecalho | PNG | 256x256 | 179 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-50.1580810546875%2C-21.610107421875%2C-50.152587890625%2C-21.6046142578125` |
| 227 | ctm50 | 200 | 44.720 | cabecalho | PNG | 256x256 | 255 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-49.921875%2C-21.533203125%2C-49.833984375%2C-21.4453125` |
| 228 | ctm50 | 200 | 37.200 | cabecalho | PNG | 256x256 | 255 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-49.921875%2C-21.796875%2C-49.833984375%2C-21.708984375` |
| 229 | ctm50 | 200 | 40.746 | cabecalho | PNG | 256x256 | 170 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-49.921875%2C-21.708984375%2C-49.833984375%2C-21.62109375` |
| 230 | ctm50 | 200 | 37.717 | cabecalho | PNG | 256x256 | 178 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-49.921875%2C-21.62109375%2C-49.833984375%2C-21.533203125` |
| 231 | ctm50 | 200 | 41.198 | cabecalho | PNG | 256x256 | 255 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-49.833984375%2C-21.533203125%2C-49.74609375%2C-21.4453125` |
| 232 | ctm50 | 200 | 40.602 | cabecalho | PNG | 256x256 | 254 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-49.833984375%2C-21.796875%2C-49.74609375%2C-21.708984375` |
| 233 | ctm50 | 200 | 42.520 | cabecalho | PNG | 256x256 | 253 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-49.833984375%2C-21.708984375%2C-49.74609375%2C-21.62109375` |
| 234 | ctm50 | 200 | 39.885 | cabecalho | PNG | 256x256 | 240 | não | `https://bdgex.eb.mil.br/mapcache?REQUEST=GetMap&SERVICE=WMS&VERSION=1.1.1&FORMAT=image%2Fpng&STYLES=&TRANSPARENT=TRUE&LAYERS=ctm50&TILED=true&WIDTH=256&HEIGHT=256&SRS=EPSG%3A4326&BBOX=-49.833984375%2C-21.62109375%2C-49.74609375%2C-21.533203125` |

Por base (o limiar de densidade da seção 13 é `max(bytes) > 20.000` em cada base):

| base | respostas | menor | maior |
| --- | --- | --- | --- |
| ctm50 | 186 | 12889 B | 55510 B |
| ctm_multi | 32 | 51482 B | 63649 B |
| rapideye | 16 | 56849 B | 61110 B |

## 4. Tempos de repintura (orçamento do achado 6)

Cada medida é o intervalo `movestart` → `rendercomplete` após um pan de 300 px, com a camada de transições ativa. Os pans alternam entre duas posições; as duas primeiras passadas são de aquecimento e ficam **fora** da média, para que a latência de rede do BDGEx em tile novo não seja contada como repintura. Os valores de aquecimento estão publicados ao lado.

| orçamento | zoom | resolução da vista (EPSG:3857) | feições em tela | aquecimento (descartado) | 5 medidas | média | máximo | limite | situação |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| z12 | 12 | 38.22 m/px | 12 | [399.6, 2.6] | [1.9, 1.9, 1.8, 1.6, 2] | 1.8 ms | 2.0 ms | 800 ms | APROVADO |
| z16 | 16 | 2.39 m/px | 12 | [350.8, 3] | [2.7, 3, 2.1, 2.5, 3] | 2.7 ms | 3.0 ms | 400 ms | APROVADO |

Duas medidas complementares vão publicadas ao lado, porque a média acima é baixa por um motivo concreto: num pan de 300 px de volta a uma posição já visitada, o OpenLayers reaproveita o grupo de desenho da camada vetorial e só translada o canvas. Nenhuma das duas é o critério da seção 13; elas existem para o revisor enxergar o custo real de desenho.

| orçamento | 3 pans seguidos na mesma direção (extensão e tile novos) | redesenho forçado da camada de transições, sem rede (`changed()` + `render()`) | média do redesenho |
| --- | --- | --- | --- |
| z12 | [1.8, 394.2] ms | [115.4, 125, 103.9, 129.2, 124.7] ms | 119.6 ms |
| z16 | [2.2, 336, 338.2] ms | [56.6, 54, 52.9, 55.8, 50.8] ms | 54.0 ms |

Como ler as duas colunas: nos pans seguidos o número **inclui o download de tiles novos do BDGEx** — é latência de serviço externo, não desenho. O redesenho forçado não toca a rede e é o custo real de traçar a camada mais pesada do site (as 12 feições de transição, 156.428 vértices): é ele que o orçamento do achado 6 existe para vigiar, e ele fica uma ordem de grandeza abaixo dos dois limites. A série de pans seguidos pode terminar antes de 3 medidas: o `extent` da vista (`constrainOnlyCenter`) impede o deslocamento quando a borda da área é alcançada, e a série para sozinha.

Nenhum orçamento reprovou, logo **a contingência de desempenho não foi acionada**: `DISSOLVER_POR_CLASSE` segue `True` e não existe camada `dados/<nome>_z12.js`. `ol.layer.VectorImage` permanece descartado.

## 5. Log de console

| tipo | mensagem | origem |
| --- | --- | --- |
| warning | Canvas2D: Multiple readback operations using getImageData are faster with the willReadFrequently attribute set to true. See: https://html.spec.whatwg.org/multipage/canvas.html#concept-canvas-will-read | http://127.0.0.1:43895/objetivod-web/vendor/ol-10.11.0/ol.js |
| warning | Canvas2D: Multiple readback operations using getImageData are faster with the willReadFrequently attribute set to true. See: https://html.spec.whatwg.org/multipage/canvas.html#concept-canvas-will-read | http://127.0.0.1:43895/objetivod-web/vendor/ol-10.11.0/ol.js |

- `console.error`: 0
- `pageerror`: 0
- requisições falhadas (`requestfailed`): 0
- respostas HTTP observadas: 272, das quais 234 ao BDGEx

A sonda deliberada de falha do loader (`./dados/inexistente.js`, que produz um 404 e um `console.error` de propósito) **não** é executada neste modo: ela pertence ao `--smoke`, onde está verificada. Por isso o log acima não tem erro algum.

## 6. Greps no código servido

| grep | escopo | resultado |
| --- | --- | --- |
| `grep -rnE '(src|href)="/|url\(/|fetch\(["']/' <WEB>` | OBJETIVOD_WEB inteiro (49 arquivos de texto) | sem resultado |
| `cores de classe de AA_LEGENDA` | css/ | sem resultado |
| `grep -rn 'maplibre|googleapis|mt1.google'` | index.html, js/, css/ (vendor/ excluido — achado 7) | sem resultado |
| `grep -c 'cdn.jsdelivr|unpkg'` | index.html | 0 |
| `grep -rn '8B1E3F'` | js/, dados/, css/, index.html | sem resultado (citacao historica em pipeline/, justificada) |

**Por que `vendor/` fica fora do grep de `maplibre|googleapis|mt1.google`** (achado 7): `vendor/ol-10.11.0/ol.js` traz **1** ocorrência de `tile.googleapis.com`, dentro da classe de *source* do Google que o OpenLayers distribui e que este site **nunca instancia** (as três bases são do BDGEx, criadas em `js/mapa.js`). Rodar o grep sobre o arquivo de terceiros reprovaria código correto; o escopo verificado é o código próprio: `index.html`, `js/` e `css/`. A ocorrência foi conferida uma a uma: `grep -c tile.googleapis.com vendor/ol-10.11.0/ol.js` → 1.

A cor antiga `#8B1E3F` também é procurada. Ela não aparece em `js/`, `dados/`, `css/` nem `index.html`. Permanece em `pipeline/config.py` e `pipeline/testes/test_cores.py` como **citação histórica**, porque o próprio design manda publicar o ΔE de 24,9 → 38,4, que só se calcula com ela.

## 7. Resultado de cada asserção

131 asserções e notas, 0 falhas.


### greps no codigo servido

| situação | asserção |
| --- | --- |
| ok | nenhum caminho de recurso absoluto em index.html/css/js (nenhum) |
| ok | nenhum caminho de recurso absoluto em OBJETIVOD_WEB inteiro (49 arquivos de texto lidos; nenhum) |
| ok | nenhuma cor de classe em css/ (nenhuma) |
| ok | nenhum termo proibido (maplibre/googleapis/mt1.google) em index.html/js/css; vendor/ fica fora porque ol.js 10.11.0 traz tile.googleapis.com em codigo nunca instanciado (nenhum) |
| ok | index.html sem CDN em tempo de execucao (esperado 0, obtido 0) |
| ok | cor antiga do ciclo sucroalcooleiro nao aparece em js/, dados/, css/ nem index.html (nenhum) |
| nota | citacoes historicas da cor antiga em pipeline/: ['pipeline/config.py', 'pipeline/testes/test_cores.py', 'pipeline/verificar_site.py'] |
| ok | vendor/ol-10.11.0 completo (ol.js, ol.css, LICENSE.md, ORIGEM.md, SHA256SUMS) |
| nota | Chrome aberto com {"channel": "chrome"} |
| nota | Chrome: 145.0.7632.116 / Playwright: 1.65.3 |

### assercoes de interface (secao 13)

| situação | asserção |
| --- | --- |
| ok | document.characterSet (esperado 'UTF-8', obtido 'UTF-8') |
| ok | lang do documento (esperado 'pt-BR', obtido 'pt-BR') |
| ok | banners de falha e de aviso fora da tela na carga (atributo hidden com efeito sobre o display calculado) |
| ok | acentos integros no painel |
| ok | rotulo acentuado presente no painel |
| ok | maxZoom da vista (esperado 16, obtido 16) |
| ok | setZoom(18) fica limitado (esperado 16, obtido 16) |
| ok | AA.camadas.porId devolve camada para os seis ids |
| ok | AA.camadas.porId('inexistente') (esperado None, obtido None) |
| ok | itens de legenda em uso_1974 (esperado 5, obtido 5) |
| ok | itens de legenda em uso_2025 (esperado 3, obtido 3) |
| ok | itens de legenda em transicao_1974_2025 (esperado 12, obtido 12) |
| ok | textos da legenda de 1974 vindos de AA_LEGENDA (esperado ['Pastagem\|18.441,9 ha · 58,0%', 'Café\|8.712,6 ha · 27,4%', 'Cultivos temporários\|3.145,9 ha · 9,9%', 'Vegetação\|1.401,5 ha · 4,4%', 'Mascarado (urbano, água, área úmida)\|117,5 ha · 0,4%'], obtido ['Pastagem\|18.441,9 ha · 58,0%', 'Café\|8.712,6 ha · 27,4%', 'Cultivos temporários\|3.145,9 ha · 9,9%', 'Vegetação\|1.401,5 ha · 4,4%', 'Mascarado (urbano, água, área úmida)\|117,5 ha · 0,4%']) |
| ok | subtotais de grupo LIDOS de AA_LEGENDA.grupos (achado 9) (esperado ['Expansão do ciclo sucroalcooleiro\|24.369,2 ha · 77,7%', 'Permanência\|3.899,6 ha · 12,4%', 'Ganho de vegetação\|1.715,5 ha · 5,5%', 'Conversão para pastagem\|1.364,3 ha · 4,4%'], obtido ['Expansão do ciclo sucroalcooleiro\|24.369,2 ha · 77,7%', 'Permanência\|3.899,6 ha · 12,4%', 'Ganho de vegetação\|1.715,5 ha · 5,5%', 'Conversão para pastagem\|1.364,3 ha · 4,4%']) |
| ok | feicoes carregadas em drenagem (esperado 236, obtido 236) |
| ok | feicoes carregadas em rodovias (esperado 10, obtido 10) |
| ok | drenagem valida pelo ESQUEMA sem properties.cod (achado 1) |
| ok | rodovias validas pelo ESQUEMA sem properties.cod (achado 1) |
| ok | zIndex fixo das camadas de dado (esperado [10, 20, 30, 40], obtido [10, 20, 30, 40]) |
| ok | nada se sobrepoe na barra inferior nem no canto do mapa em z13 (modo camada; barra de escala com 281 px, 5 caixa(s) de escala e 0 rotulo(s) de cortina medidos): nenhuma colisao |
| ok | nada se sobrepoe na barra inferior nem no canto do mapa em z16 (modo camada; barra de escala com 225 px, 5 caixa(s) de escala e 0 rotulo(s) de cortina medidos): nenhuma colisao |
| ok | opacidade minima aplicada pela unica funcao de estado (esperado 0.2, obtido 0.2) |
| ok | opacidade clampeada em [0,2; 1] (esperado 0.2, obtido 0.2) |
| ok | uma base visivel por vez (ctm_multi) (esperado ['ctm_multi'], obtido ['ctm_multi']) |
| ok | uma base visivel por vez (rapideye) (esperado ['rapideye'], obtido ['rapideye']) |
| ok | uma base visivel por vez (ctm50) (esperado ['ctm50'], obtido ['ctm50']) |
| ok | pixel com feicao de transicao encontrado |
| ok | popup diz 'Área total da classe' |
| ok | popup repete rotulo e hectares da legenda (Cultivos temporários → Vegetação) |
| ok | popup das transicoes traz origem e destino |
| ok | popup traz lat/lon |
| ok | Esc fecha o popup |
| ok | modal Metodologia posicionado em fixed (flutua sobre a pagina) (esperado 'fixed', obtido 'fixed') |
| ok | caixa do modal sobre o mapa e dentro da janela (720x653 px, z-index 40, fundo rgba(34, 40, 43, 0.55)) |
| ok | modal Metodologia cita 'transicao_uso_1974_2025.tif' |
| ok | modal Metodologia cita '24/11/2026' |
| ok | modal Metodologia cita '22,1%' |
| ok | modal Metodologia cita '0,0638' |
| ok | modal Metodologia cita '38,4' |
| ok | modal Metodologia cita 'ctm50' |
| ok | modal Metodologia cita 'RapidEye' |
| ok | modal Metodologia cita 'z16' |
| ok | modal Metodologia cita 'Landsat 8 OLI' |
| ok | modal Metodologia cita 'BHO' |
| ok | modal Metodologia cita 'IBGE' |
| ok | modal traz link relativo para docs/conferencia_dados.md |
| ok | Esc fecha o modal Metodologia (hidden com efeito sobre o display calculado, como nos banners) |
| ok | itens de legenda no modo comparar (esperado 8, obtido 8) |
| ok | dois blocos empilhados e rotulados (achado 10) (esperado ['1974 (esquerda)', '2025 (direita)'], obtido ['1974 (esquerda)', '2025 (direita)']) |
| ok | chaves de prerender/postrender ativas (esperado 4, obtido 4) |
| ok | pixel com feicao tematica encontrado no modo comparar |
| ok | singleclick sintetico ABRE o popup no modo comparar (prova do achado 2) |
| ok | popup do modo comparar informa os dois anos |
| ok | popup do modo comparar traz a frase explicativa |
| ok | variavel --cortina acompanha AA.estado.cortina (esperado '20', obtido '20') |
| ok | cortina clampeada em [0, 100] (esperado 100, obtido 100) |
| ok | nada se sobrepoe na barra inferior nem no canto do mapa em z13 (modo comparar; barra de escala com 281 px, 5 caixa(s) de escala e 2 rotulo(s) de cortina medidos): nenhuma colisao |
| ok | nada se sobrepoe na barra inferior nem no canto do mapa em z16 (modo comparar; barra de escala com 225 px, 5 caixa(s) de escala e 2 rotulo(s) de cortina medidos): nenhuma colisao |
| ok | rotulo '1974' da cortina comeca depois dos controles de zoom, inteiro (sem cobri-los com z-index) |
| ok | AA.comparador._chaves zerado ao sair do comparar (esperado 0, obtido 0) |
| ok | cortina escondida fora do modo comparar |
| ok | visibilidade apos sair do comparar (esperado [False, True, False], obtido [False, True, False]) |
| ok | callback chamado exatamente uma vez em acerto de cache (esperado 1, obtido 1) |
| ok | callback assincrono inclusive em acerto de cache |
| ok | acerto de cache sem erro (esperado None, obtido None) |
| ok | fonte de drenagem nao duplica feicoes em acerto de cache (esperado 236, obtido 236) |
| nota | sonda deliberada de falha do loader NAO executada neste modo (coberta em --smoke); log de console publicado fica sem erro algum |

### roteiro 01-04: visao geral e uma captura por camada

| situação | asserção |
| --- | --- |
| ok | estado inicial da captura 01 (esperado ['uso_1974', 'ctm50', 12], obtido ['uso_1974', 'ctm50', 12]) |

### roteiro 05: cortina de comparacao e o seu desfazimento

| situação | asserção |
| --- | --- |
| ok | faixa entre 20% e 50% da largura muda ao mover a cortina (79.3% dos pixels; limite 10%) |
| ok | fora da faixa a imagem nao muda (0.37% dos pixels; limite 2%) |
| ok | AA.comparador._chaves zerado ao sair do comparar (esperado 0, obtido 0) |
| ok | a pegada de 2025 segue desenhada dos dois lados da ultima posicao da cortina (50% = coluna 513): 142247 px de cor de classe a esquerda e 109951 a direita. A pegada ocupa as colunas 80 a 945 de 1026 do mapa: o municipio nao alcanca as bordas da tela nesta vista, por isso a conta e feita em torno da cortina e nao por quartos da largura. |
| ok | 05c sem borda vertical de recorte: a cobertura por coluna da camada de 2025 varia 19 px na coluna de 20% e 44 px na de 50%, contra limite de 60 px (mediana das colunas 6 px, maior variacao da imagem 52 px) |

### roteiro 06: legenda com hectares

| situação | asserção |
| --- | --- |
| ok | legenda publica hectares vindos de AA_LEGENDA (classe 35, 'Pastagem → Ciclo sucroalcooleiro': '13.547,6 ha · 43,2%') |

### roteiro 07: drenagem e rodovias ligadas (achado 1)

| situação | asserção |
| --- | --- |
| ok | ligar drenagem e rodovias altera a tela (2.1% dos pixels do mapa; limite 1%) |
| ok | traco da drenagem desenhado em 07_referencias (1528 px proximos de #3B7EA1, tolerancia L1 60) |
| ok | ordem de zIndex com as referencias ligadas depois das transicoes (esperado [10, 20, 30, 40], obtido [10, 20, 30, 40]) |

### roteiro 08: zoom 16 sobre fronteira de classe

| situação | asserção |
| --- | --- |
| ok | fronteira entre duas classes de 1974 localizada |
| ok | recorte 08b em 400x300 px (esperado (300, 400), obtido (300, 400)) |
| ok | 08b tem pelo menos duas classes em quadro (cod 3: 4991 px, cod 4: 395 px) |

### roteiro 09: mesma vista no export antigo (comparacao)

| situação | asserção |
| --- | --- |
| ok | 09_antigo_zoom16.png produzido no export antigo (resolucao obtida 2.146e-05 graus/px = 2.22 m/px) |

### roteiro 10: popup no modo camada e no modo comparar

| situação | asserção |
| --- | --- |
| ok | pixel da classe 35 (PASTAGEM -> CANA) localizado |
| ok | popup da classe 35 repete o hectare da legenda |
| ok | pixel dentro da pegada de 1974 e NoData em 2025 localizado |
| ok | popup aberto no modo comparar (achado 2) |
| ok | popup traz a linha '2025 (direita): sem dado (fora da pegada de 2025)' (regra da secao 7.5) |

### roteiro 11-14: metodologia, bases alternativas e mobile

| situação | asserção |
| --- | --- |
| ok | uma base visivel por vez (ctm_multi) (esperado ['ctm_multi'], obtido ['ctm_multi']) |
| ok | uma base visivel por vez (rapideye) (esperado ['rapideye'], obtido ['rapideye']) |
| ok | gaveta aberta no viewport de 414x896 |
| ok | legenda visivel no mobile com os 12 itens das transicoes |
| ok | nada se sobrepoe na barra inferior nem no canto do mapa em z13 (viewport 414x896, barra empilhada; barra de escala com 281 px, 5 caixa(s) de escala e 0 rotulo(s) de cortina medidos): nenhuma colisao |

### orcamento de repintura com as transicoes ativas

| situação | asserção |
| --- | --- |
| nota | z16, medidas complementares: pans seguidos na mesma direcao (extensao e tile novos) [2.2, 336, 338.2] ms; redesenho forcado da camada de transicoes (changed() + render, sem rede) [56.6, 54, 52.9, 55.8, 50.8] ms, media 54.0 ms |
| ok | orcamento z16: media de 5 pans de 300 px = 2.7 ms (maximo 3.0 ms) contra limite de 400 ms; aquecimento descartado [350.8, 3] |
| nota | z12, medidas complementares: pans seguidos na mesma direcao (extensao e tile novos) [1.8, 394.2] ms; redesenho forcado da camada de transicoes (changed() + render, sem rede) [115.4, 125, 103.9, 129.2, 124.7] ms, media 119.6 ms |
| ok | orcamento z12: media de 5 pans de 300 px = 1.8 ms (maximo 2.0 ms) contra limite de 800 ms; aquecimento descartado [399.6, 2.6] |

### console, rede e tiles do BDGEx

| situação | asserção |
| --- | --- |
| ok | zero console.error inesperado (0 esperado(s) da sonda deliberada de falha do loader) |
| ok | zero pageerror |
| ok | respostas coletadas (272) |
| ok | zero 404 inesperado |
| ok | toda requisicao local fica sob http://127.0.0.1:43895/objetivod-web/ (nenhuma) |
| ok | dominios externos ⊆ {bdgex.eb.mil.br} (['bdgex.eb.mil.br']) |
| nota | BDGEx: 234 requisicoes, todas 200 |
| nota | BDGEx: maior resposta 63649 bytes (origem do numero: {'cabecalho'}) |
| ok | nenhuma requisicao falhada (nenhuma) |
| ok | BDGEx: 234 requisicoes, todas com status 200 |
| ok | tamanho disponivel para toda resposta do BDGEx (origens usadas: ['cabecalho']) |
| ok | toda resposta do BDGEx passa de 400 bytes (menor: 12889 B) |
| nota | marca informativa (decisao 5 / achado 13): 0 resposta(s) com exatamente 334 ou 175 bytes; o portao e o conteudo da imagem, nao a igualdade de bytes |
| ok | PIL decodifica as 234 imagens do BDGEx (formatos: ['PNG']; dimensoes: ['256x256']) |
| ok | nenhuma imagem do BDGEx tem um unico valor de pixel (portao de CONTEUDO por PIL, achado 13); 234 imagens conferidas, minimo de 123 cores distintas |
| ok | base ctm50 teve ao menos um tile denso: max 55510 B em 186 respostas (limite 20.000 B) |
| ok | base ctm_multi teve ao menos um tile denso: max 63649 B em 32 respostas (limite 20.000 B) |
| ok | base rapideye teve ao menos um tile denso: max 61110 B em 16 respostas (limite 20.000 B) |

### abertura por duplo clique (file://)

| situação | asserção |
| --- | --- |
| ok | file://: itens de legenda em uso_1974 (esperado 5, obtido 5) |
| ok | file://: itens de legenda em uso_2025 (esperado 3, obtido 3) |
| ok | file://: itens de legenda em transicao_1974_2025 (esperado 12, obtido 12) |
| ok | file://: document.characterSet (esperado 'UTF-8', obtido 'UTF-8') |
| ok | file://: acentos integros no painel |
| ok | file://: rotulo acentuado presente |
| ok | file://: zero console.error (nenhum) |
| ok | file://: zero pageerror (nenhum) |

## 8. Defeitos encontrados por esta verificação

- **Banners sempre na tela (corrigido).** A primeira execução deste roteiro mostrou, em todas as capturas, duas faixas vazias no topo: 20 px vermelhos do `#aa-banner-fatal` e 41 px creme do `#aa-banner-aviso`. Causa: `.aa-banner { display: flex }` em `css/app.css` vence a regra `[hidden] { display: none }` da folha do navegador, logo o atributo `hidden` do `index.html` só escondia o texto, não a faixa. Correção: uma regra, `.aa-banner[hidden] { display: none }`. Os outros elementos que usam `hidden` (cortina, popup e o subbloco de comparação) não declaram `display` e já funcionavam — conferido pelo `display` calculado dos seis; o modal passou a declarar `display: flex` nesta mesma rodada e levou a linha de proteção equivalente, `.aa-modal[hidden]`. A asserção "banners de falha e de aviso fora da tela na carga" passou a cobrir o caso nos dois modos do verificador.
- **O painel "Metodologia / Sobre" não tinha estilo nenhum (corrigido).** `css/app.css` não trazia regra para `.aa-modal`, `.aa-modal-caixa`, `.aa-modal-topo`, `.aa-modal-titulo`, `.aa-modal-fechar`, `.aa-modal-conteudo` nem `.aa-modal-secao` — eram os sete únicos seletores usados pelo `index.html`/`js/sobre.js` sem regra correspondente. O comportamento sempre esteve certo (abre no botão, fecha no ×, no Esc e no clique fora), mas o painel era desenhado no fluxo da página, depois da barra inferior, com cara de HTML cru. O design pede "modal, fecha com Esc/clique fora" (§7) e o item 11 do plano, ao enumerar o conteúdo de `app.css`, não lista o modal: foi por aí que a lacuna passou. Correção, decidida pelo autor: diálogo em `position: fixed` com fundo escurecido (`rgba(34,40,43,.55)`), caixa centrada de no máximo 720 px de largura e 85vh de altura, cabeçalho com o × e conteúdo com rolagem própria, usando só as variáveis de cor de interface que já existiam. **Nenhuma palavra do texto do painel foi alterada** — inclusive as formulações que declaram a limitação do dado, o raster publicado com as duas datas e os 22,1%, o método de área sem simplificação nem *sieve* e a troca de cor como divergência deliberada. Três asserções novas cobrem o caso: `position: fixed`, caixa sobre o mapa e dentro da janela, e `hidden` com efeito sobre o `display` calculado.
- **Rótulo "1974" da cortina cortado pelos controles de zoom (corrigido).** No modo comparar o rótulo nascia em `left: 8px`, atrás do `ol-zoom` (que ocupa 7–28 px) e do botão de enquadrar (7–28 px), e aparecia como "74". Correção por afastamento, não por `z-index`: `.aa-cortina-ano--esq { left: 52px }`, que limpa a coluna de controles com folga de 10 px e **não** cobre os botões de zoom. O rótulo "2025" nunca foi afetado. Asserção nova: o retângulo do rótulo da esquerda começa depois do retângulo do `.ol-zoom`, e nenhuma caixa de rótulo cruza nenhum controle, medido em z13 e z16.
- **Sobreposição na barra inferior (corrigido) — e ela acontecia também em 1366 px, não só em 414 px, como esta verificação havia registrado da primeira vez.** `#aa-escala` tinha largura e altura fixas (160×34 px), mas a barra de escala do OpenLayers muda de largura com o zoom (medido: 141 px em z10–z12, **281 px em z13**, 225 px em z14–z16) e desenha os seus dois textos em `position: absolute`: o rótulo do último passo escapa até 70 px à direita da barra e o "1 : N" fica 8 px acima dela. O resultado caía sobre a atribuição obrigatória (BDGEx/Exército e IBGE) e sobre a nota de resolução. Correção: a barra passa a **fluir** (é ela quem dá a largura do container) e os dois textos ficam presos ao container, que reserva 20 px acima e 80 px à direita; a atribuição ganhou `flex: 0 1 auto`. Em telas de até 560 px, escala e atribuição **empilham** — o mínimo para não haver sobreposição, já que o alvo declarado é o desktop de projeção. Asserção nova: nenhuma caixa da barra de escala cruza a atribuição ou a nota de resolução, medido em z13 e z16, nos modos camada e comparar, e em 414×896.

## 9. Limitações registradas

- Nenhuma.

Limitações de método que valem para toda execução:

- A nitidez da borda em `08b_zoom16_detalhe.png` é julgada por quem olha a imagem; o script garante o enquadramento (recorte de 400×300 px centrado na fronteira, com pelo menos duas classes em quadro) e publica a resolução em m/pixel, não uma nota de nitidez. O que a imagem mostra é uma aresta nítida que **acompanha a grade de 30 m** da origem: a vetorização troca o pixel esticado por geometria e não inventa detalhe — é esse o contraste com `09_antigo_zoom16.png`.
- Os cinco pares de cor abaixo de ΔE 25 na paleta de transições continuam em avaliação humana (seção 7.3 do design); nada aqui mede legibilidade de cor.
- O BDGEx é serviço externo: tempos e tamanhos medidos aqui valem para o momento registrado na seção 1.

