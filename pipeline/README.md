# Pipeline de dados — site do Objetivo D

Scripts que transformam os rasters de 30 m do acervo nos sete arquivos
`dados/*.js` consumidos pelo site, com a conferência numérica que a banca vai
checar. Tudo em Python 3.12 (Anaconda local), sem nenhuma dependência nova.

**Os arquivos gerados fazem parte do entregável** (`dados/*.js`,
`docs/inspecao_rasters.md`, `docs/conferencia_dados.md`,
`pipeline/saida/*.json`): o autor publica o diretório como está. Não edite
nenhum deles à mão — reexecute o pipeline.

## Como rodar

```bash
cd /tmp && python3 /caminho/para/OBJETIVOD_WEB/pipeline/executar.py
```

O diretório de trabalho é irrelevante de propósito: todos os caminhos saem de
`Path(__file__).resolve().parent` (`config.PIPELINE_DIR`), e rodar com o CWD
fora do projeto é justamente o teste de que não há caminho relativo ao CWD.
Cada etapa também roda isolada e é idempotente:

```bash
python3 pipeline/01_inspecionar.py        # grade, CRS, NoData, pixels, coerência da transição
python3 pipeline/02_areas_referencia.py   # áreas geodésicas + matriz CONFERENCIAS
python3 pipeline/03_vetorizar.py          # as 3 camadas temáticas (sem sieve, sem simplificação)
python3 pipeline/04_auxiliares.py         # drenagem, rodovias e limite municipal
python3 pipeline/05_legenda.py            # dados/legenda.js (cor, rótulo, hectare, subtotal)
python3 pipeline/06_relatorio.py          # docs/conferencia_dados.md
```

As etapas 03 a 06 dependem de `pipeline/saida/areas_referencia.json` (etapa 02);
a 06 depende também dos `*.json` das etapas 01, 03 e 04. Se faltar algum, a
etapa aborta dizendo qual script rodar antes.

Testes:

```bash
cd /caminho/para/OBJETIVOD_WEB && python3 -m pytest pipeline/testes -q
```

O pytest roda o pipeline inteiro uma vez (fixture de sessão, com CWD em `/tmp`)
e confere as saídas; leva ~20 s. Ele deixa `__pycache__/` e `.pytest_cache/`
pelo caminho: são artefatos de execução e podem ser apagados
(`rm -rf pipeline/__pycache__ pipeline/testes/__pycache__ .pytest_cache
pipeline/testes/.pytest_cache`), não fazem parte do entregável.

## O que cada etapa escreve

| Etapa | Saídas |
|---|---|
| `01_inspecionar.py` | `docs/inspecao_rasters.md`, `pipeline/saida/inspecao.json` |
| `02_areas_referencia.py` | `pipeline/saida/areas_referencia.json` (**única origem dos hectares do site**) |
| `03_vetorizar.py` | `dados/uso_1974.js`, `dados/uso_2025.js`, `dados/transicao_1974_2025.js`, `pipeline/saida/vetorizacao.json` |
| `04_auxiliares.py` | `dados/drenagem.js`, `dados/rodovias.js`, `dados/limite_municipal.js`, `pipeline/saida/auxiliares.json` |
| `05_legenda.py` | `dados/legenda.js` (`window.AA_LEGENDA`) |
| `06_relatorio.py` | `docs/conferencia_dados.md` |

Não existe saída `--geojson` nem o diretório `dados/geojson/`: o entregável tem
só os arquivos que o site consome. O conteúdo de cada `dados/*.js` entre
`window.AA_DADOS_… = ` e o `;` final é GeoJSON válido, caso alguém precise abrir
no QGIS.

## Regras que o pipeline garante

- **Origem é somente leitura.** Nenhum script abre arquivo do acervo para
  escrita e nenhum chama `gdalinfo -stats` (criaria `.aux.xml` ao lado dos
  rasters). `executar.py` compara o inventário recursivo (tamanho e mtime) de
  `OBJETIVOA/classification/resultados/`, `dados/` e `OBJETIVOD/` antes e depois,
  e aborta com a lista de diferenças se algo mudou. Os auxiliares preexistentes
  `transicao_harm_1974_2025.tif.aux.xml` e `.tif.ovr` (12/09) devem permanecer.
- **Escrita só dentro de `OBJETIVOD_WEB/`**, sempre atômica (`.tmp` +
  `os.replace`) e em UTF-8 **sem BOM**. Os CSVs do acervo são lidos com
  `encoding="utf-8-sig"`, porque todos têm BOM.
- **Área sempre geodésica**: contagem de pixels × área da célula *daquela linha*
  do raster (`pyproj.Geod(ellps="WGS84")`), medida no raster original. Área em
  graus não é usada em ponto algum, e o front-end não calcula área.
- **Fonte das transições travada**: `FONTE_TRANSICOES = "uso_1974_2025"`. Se o
  raster configurado divergir da tabulação cruzada `uso_1974 × uso_2025` em mais
  de 1% dos pixels válidos, o pipeline aborta com a tabela por código.
- **Sem sieve e sem simplificação** (`SIEVE_PIXELS = 0`,
  `TOLERANCIA_SIMPLIFICACAO = 0.0`), com o teste de erro por classe ativo: erro
  de vetorização acima de 2% aborta antes de escrever `dados/`.
- **Nenhuma cor é alterada por iniciativa do pipeline**: pares com ΔE abaixo de
  25 são relatados em `docs/conferencia_dados.md`, nunca trocados.

## Arquivos de configuração

- `config.py` — caminhos ancorados, grade esperada, NoData por arquivo, matriz
  `CONFERENCIAS`, `CODIGOS_TRANSICAO`, `FONTES_AUX`, `GRUPOS_ORDEM`, rótulos,
  tolerâncias e as utilidades compartilhadas (área geodésica, escrita atômica,
  leitura de CSV do acervo).
- `paleta.json` — as 6 cores de uso (códigos `0`..`5`) e as 12 cores de
  transição (códigos `13`..`45`), em `#RRGGBB`. `"5": "#B5295A"` é decisão do
  autor e difere das figuras impressas da dissertação (`#8B1E3F`), de propósito.

## Como refazer o `vendor/` (OpenLayers 10.11.0)

Sem Node/npm na máquina: as três URLs do jsDelivr são baixadas com `curl` e
conferidas por `sha256sum`. Medidas em 2026-12-04; o CSS **não** está em
`dist/`.

```bash
cd /caminho/para/OBJETIVOD_WEB/vendor/ol-10.11.0

curl -fsSL -o ol.js      https://cdn.jsdelivr.net/npm/ol@10.11.0/dist/ol.js
curl -fsSL -o ol.css     https://cdn.jsdelivr.net/npm/ol@10.11.0/ol.css
curl -fsSL -o LICENSE.md https://cdn.jsdelivr.net/npm/ol@10.11.0/LICENSE.md

cat > SHA256SUMS <<'EOF'
a4e607e98b56846d543e2131161720845c7a80170d5f00aa2bc8b6c4e0f9194a  ol.js
abc8afd72cc10bd29cc143f443bae4a6804bd3cb3fb262e6b6a6bc6c924ea34f  ol.css
6c4347b83a8c9feef18d57b18e3b6c44cf901b3c344a4a1fbd837e421555ab8e  LICENSE.md
EOF

sha256sum -c SHA256SUMS      # os três devem sair "OK"
```

Tamanhos esperados: `ol.js` 1.070.771 B, `ol.css` 6.343 B, `LICENSE.md` 1.337 B.
Licença BSD-2-Clause. `vendor/ol-10.11.0/ORIGEM.md` registra URL, data, bytes e
sha256 de cada arquivo.

Observação conhecida: `ol.js` 10.11.0 contém uma ocorrência da string
`tile.googleapis.com`, numa classe de *source* do Google que o site nunca
instancia. Por isso a verificação de termos proibidos cobre `index.html`, `js/`
e `css/`, e **exclui** `vendor/`; a prova em tempo de execução é a asserção de
que as únicas requisições externas vão a `bdgex.eb.mil.br`.

## Sem git

Este projeto não usa git em nenhum momento (nem `init`, `add`, `commit`,
`worktree` ou `.gitignore`), por instrução explícita do autor, que publica o
site por outro meio.
