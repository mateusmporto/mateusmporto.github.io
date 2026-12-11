# OBJETIVOD_WEB — mapa do uso e ocupação do solo em Alto Alegre (SP)

Site cartográfico estático do Objetivo D: uso e ocupação do solo em **1974** e
**2025** e a **transição compatibilizada 1974 → 2025**, sobre a carta
topográfica do BDGEx, com drenagem e rodovias opcionais, legenda em **hectares**
e tudo em português do Brasil.

Este site substitui o export antigo do plugin `qgis2web`, em que as três
camadas eram PNGs de 909×648 esticados por `ImageStatic` com `maxZoom: 28` — a
origem da queixa de que o dado "degradava" ao aproximar. Aqui as três camadas
são **polígonos vetoriais** derivados da própria grade de ~30 m (a borda é uma
geometria, não um pixel ampliado) e o zoom máximo está **travado em z16**
(~2,2 m/pixel na latitude da área). A vetorização **não cria detalhe**: ela
apenas evita a borda esticada e declara o limite do dado.

## Como abrir

**Duplo clique.** Abra `index.html` no navegador. Funciona em `file://`: não há
módulos ES, não há `fetch` de arquivo local e todos os caminhos são relativos
(`./css/...`, `./js/...`, `./dados/...`). As camadas são carregadas sob demanda
por injeção de `<script>`.

**Servindo localmente** (mais próximo do ambiente de publicação):

```bash
cd OBJETIVOD_WEB
python3 -m http.server 8787 --bind 127.0.0.1
# abra http://127.0.0.1:8787/
```

As bases cartográficas vêm do BDGEx por **HTTPS**; sem internet o mapa abre e as
camadas temáticas funcionam, mas o fundo fica vazio e um aviso dispensável
aparece.

## Como publicar no GitHub Pages

O site é estático e roda em **subdiretório**: basta copiar a pasta inteira para
dentro do repositório publicado (por exemplo `docs/objetivod-web/`) e apontar o
Pages para a raiz que a contém. Nada no código começa com `/`, então
`https://<usuário>.github.io/<repo>/objetivod-web/` funciona sem ajuste. A
verificação em `pipeline/verificar_site.py` serve o site exatamente assim (com um
link simbólico em `/tmp/verif_pages`), justamente para que um caminho absoluto
quebre o teste.

Não há etapa de build: sem Node, sem npm, sem bundler. O OpenLayers 10.11.0 está
vendorizado em `vendor/ol-10.11.0/`.

## Estrutura de pastas

```
index.html                  única página; ordem fixa dos scripts
README.md                   este arquivo
css/app.css                 layout, painel, legenda, cortina, popup
js/formato.js               formatação pt-BR, escurecer cor, utilidades
js/dados.js                 registro arquivo→global, ESQUEMA por camada, loader
js/mapa.js                  vista, bases do BDGEx, controles (único maxZoom)
js/camadas.js               as 6 camadas (fonte vazia + zIndex fixo) e estilos
js/legenda.js               legenda desenhada a partir de AA_LEGENDA
js/comparador.js            cortina 1974 × 2025 (ativar/desativar)
js/popup.js                 identificação por clique
js/sobre.js                 modal "Metodologia / Sobre"
js/app.js                   estado único e aplicarEstado()
dados/legenda.js            AA_LEGENDA: cor, rótulo, hectare, subtotal
dados/uso_1974.js           AA_DADOS_USO_1974      (~416 KB)
dados/uso_2025.js           AA_DADOS_USO_2025      (~3.402 KB)
dados/transicao_1974_2025.js AA_DADOS_TRANSICAO    (~3.686 KB)
dados/drenagem.js           AA_DADOS_DRENAGEM      (~95 KB)
dados/rodovias.js           AA_DADOS_RODOVIAS      (~3 KB)
dados/limite_municipal.js   AA_DADOS_LIMITE        (~31 KB)
vendor/ol-10.11.0/          ol.js, ol.css, LICENSE.md, ORIGEM.md, SHA256SUMS
pipeline/                   geração reprodutível de dados/ e docs/
pipeline/saida/*.json       medições de cada etapa (4 arquivos; entram no entregável)
pipeline/testes/            pytest do pipeline e dos pontos de contato com o site
pipeline/verificar_site.py  verificação no navegador (--smoke e --completo)
docs/inspecao_rasters.md    conferência de grade, CRS e contagem de pixels
docs/conferencia_dados.md   áreas, erro em duas componentes, separação de cores
docs/verificacao.md         verificação no navegador (gerada por --completo)
docs/verificacao/*.png      as 18 capturas citadas por docs/verificacao.md
```

Os arquivos de `dados/`, os quatro `pipeline/saida/*.json`
(`areas_referencia`, `inspecao`, `vetorizacao`, `auxiliares`) e os relatórios de
`docs/` são **gerados** e fazem parte do entregável: `docs/inspecao_rasters.md` e
`docs/conferencia_dados.md` vêm do pipeline; `docs/verificacao.md` e
`docs/verificacao/*.png`, da verificação no navegador. Não edite nada em `dados/`
à mão: o próximo `pipeline/executar.py` sobrescreve.

## Origem dos dados e atribuições

- **1974** — vetorização da carta topográfica IBGE 1:50.000 (acessada via
  BDGEx), com máscara urbana MapBiomas 2024, rasterizada na grade comum de ~30 m.
- **2025** — classificação de uso a partir de Landsat 8 OLI (três cenas 222/075
  de 2025), do Objetivo A desta dissertação.
- **Transição compatibilizada** — tabulação cruzada dos dois anos na grade
  comum (`transicao_uso_1974_2025.tif`, de 24/11/2026).
- **Bases cartográficas** — BDGEx / Exército Brasileiro (cartas do IBGE):
  `ctm50` (padrão), série multiescalas em Web Mercator e imagem RapidEye.
- **Drenagem** — Base Hidrográfica Ottocodificada (BHO) 2017 / ANA.
- **Rodovias** — Planimetria GDSP/SP (2007).
- **Limite municipal** — IBGE.

Todas as áreas em hectares são medidas no **raster original** (contagem de
pixels × área geodésica da célula, WGS84): o site não calcula área nenhuma. A
legenda, o popup e o painel "Metodologia / Sobre" leem os mesmos números de
`dados/legenda.js`.

## Como regerar os dados

```bash
cd /tmp && python3 <caminho>/OBJETIVOD_WEB/pipeline/executar.py
```

Roda as seis etapas na ordem (`01_inspecionar` … `06_relatorio`), confere que os
diretórios de origem não foram alterados e reescreve `dados/*.js`,
`docs/inspecao_rasters.md` e `docs/conferencia_dados.md`. O diretório de
trabalho `/tmp` é deliberado: prova que nenhum caminho do pipeline depende do
CWD. Detalhes e pré-requisitos em `pipeline/README.md`.

Testes do pipeline e da aplicação:

```bash
cd OBJETIVOD_WEB
python3 -m pytest pipeline/testes -q
PYTHONPATH=/tmp/pyverif python3 pipeline/verificar_site.py --smoke
PYTHONPATH=/tmp/pyverif python3 pipeline/verificar_site.py --completo
```

O modo `--smoke` abre o site no Chrome do sistema e confere interface, console
e rede em cerca de 20 s. O modo `--completo` faz o roteiro inteiro da
verificação: regrava os 18 screenshots de `docs/verificacao/`, abre com PIL
cada imagem recebida do BDGEx, mede a repintura em z12 e z16, repete as
asserções em `file://` e reescreve `docs/verificacao.md` — leva cerca de
5 minutos e depende do BDGEx estar no ar. Os dois modos sobem um
`http.server` numa porta livre servindo o diretório **pai** do site, de modo
que a verificação ocorre sob um subdiretório, como no GitHub Pages.

**Não existe saída `--geojson`** e não existe `dados/geojson/`: a pasta foi
removida do plano por não ser pedida em nenhum momento e por aumentar o
entregável sem ser referenciada pelo site. Quem quiser os polígonos em QGIS pode
abrir os `.js` de `dados/` (é GeoJSON depois do `window.AA_DADOS_* =`) ou
revetorizar com `pipeline/03_vetorizar.py`.

## Como refazer o vendor

```bash
cd vendor/ol-10.11.0
curl -sS -o ol.js      https://cdn.jsdelivr.net/npm/ol@10.11.0/dist/ol.js
curl -sS -o ol.css     https://cdn.jsdelivr.net/npm/ol@10.11.0/ol.css
curl -sS -o LICENSE.md https://cdn.jsdelivr.net/npm/ol@10.11.0/LICENSE.md
sha256sum -c SHA256SUMS
```

O CSS fica na **raiz** do pacote (`dist/ol.css` responde 404). As três somas
sha256, a data do download e a licença BSD-2-Clause estão em
`vendor/ol-10.11.0/ORIGEM.md`.

## Por que OpenLayers

MapLibre GL foi considerado e descartado: a base do BDGEx é WMS/TMS de carta
topográfica, não vetor; o WMS em EPSG:4326 exige **reprojeção no cliente**, que o
OpenLayers faz nativamente e o MapLibre não; e o build clássico do OpenLayers
funciona em `file://` sem bundler, requisito para abrir por duplo clique. O
projeto também não usa WebGL, o que mantém o site utilizável em máquina fraca e
em projeção de defesa.
