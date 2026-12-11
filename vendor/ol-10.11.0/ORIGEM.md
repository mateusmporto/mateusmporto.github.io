# Origem do vendor — OpenLayers 10.11.0

Biblioteca de mapa do site, vendorizada (sem CDN em tempo de execução, sem
Node/npm, sem bundler). O site usa o **build clássico** (`ol.js` expõe a global
`ol`), porque módulos ES são bloqueados em `file://` e o `index.html` precisa
abrir por duplo clique.

Baixado com `curl` em **2026-12-04** (data do download), a partir do jsDelivr:

| Arquivo local | URL de origem | HTTP | Bytes | sha256 |
|---|---|---|---|---|
| `ol.js` | `https://cdn.jsdelivr.net/npm/ol@10.11.0/dist/ol.js` | 200 | 1.070.771 | `a4e607e98b56846d543e2131161720845c7a80170d5f00aa2bc8b6c4e0f9194a` |
| `ol.css` | `https://cdn.jsdelivr.net/npm/ol@10.11.0/ol.css` | 200 | 6.343 | `abc8afd72cc10bd29cc143f443bae4a6804bd3cb3fb262e6b6a6bc6c924ea34f` |
| `LICENSE.md` | `https://cdn.jsdelivr.net/npm/ol@10.11.0/LICENSE.md` | 200 | 1.337 | `6c4347b83a8c9feef18d57b18e3b6c44cf901b3c344a4a1fbd837e421555ab8e` |

O CSS fica na **raiz** do pacote: `https://cdn.jsdelivr.net/npm/ol@10.11.0/dist/ol.css`
responde **404** (medido).

## Licença

OpenLayers é distribuído sob **BSD-2-Clause**; o texto integral está em
`LICENSE.md`, neste mesmo diretório, preservado sem alteração.

## Como refazer e conferir

```bash
cd <ESTE_DIRETORIO>
curl -sS -o ol.js      https://cdn.jsdelivr.net/npm/ol@10.11.0/dist/ol.js
curl -sS -o ol.css     https://cdn.jsdelivr.net/npm/ol@10.11.0/ol.css
curl -sS -o LICENSE.md https://cdn.jsdelivr.net/npm/ol@10.11.0/LICENSE.md
sha256sum -c SHA256SUMS      # ol.js: OK / ol.css: OK / LICENSE.md: OK
```

`SHA256SUMS` guarda as três somas da tabela acima, no formato do `sha256sum`.

## Nota sobre `tile.googleapis.com` dentro de `ol.js`

`grep -c "tile.googleapis.com" ol.js` devolve **1**: o build clássico embute a
classe de *source* do Google Map Tiles, que este site **nunca instancia** (as
bases estão em `js/mapa.js` e apontam só para `bdgex.eb.mil.br` por HTTPS). Por
isso o grep de termos proibidos da verificação cobre `index.html`, `js/` e
`css/` e **exclui `vendor/`**; a prova em tempo de execução é a asserção de que
o conjunto de domínios externos requisitados é subconjunto de
`{bdgex.eb.mil.br}`.
