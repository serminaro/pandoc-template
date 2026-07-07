# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## O que é este repositório

Gerador de projetos de apresentação técnica com **Pandoc + Python puro**, para
**Windows sem privilégio de admin** (conda + VS Code + Jupyter). Não usa Quarto,
Node ou Chrome. Alternativa "manual" ao `quarto-template` (Linux): o Python
**não roda embutido no documento** — figuras são geradas à parte num notebook e
o Pandoc só junta markdown + PNGs + citações.

## Dois níveis, não confundir

- **Raiz do repo** (`novo_projeto.py`, `environment.yml`): o *gerador*.
  `novo_projeto.py <destino>` cria (uma vez) o ambiente conda compartilhado
  `pandoc-win` e copia `template/` para o destino. Nada aqui é renderizado.
- **`template/`**: o conteúdo *copiado* para cada projeto novo. É onde vive o
  ciclo de trabalho real (`render.py`, `apresentacao.md`, `figuras.ipynb`,
  `estilo_graficos.py`, `referencias.bib`, `preambulo-beamer.tex`).

Editar o template afeta apenas projetos **futuros**; projetos já criados têm
sua própria cópia. Ao mexer no fluxo de renderização, edite `template/`, não a
raiz.

## Comandos

```bash
# criar um projeto novo (cria o env pandoc-win na 1a vez)
python novo_projeto.py <caminho-do-novo-projeto>

# dentro da pasta do projeto gerado:
conda run -n pandoc-win python render.py        # HTML (revealjs) + PDF (beamer)
conda run -n pandoc-win python render.py html   # só HTML
conda run -n pandoc-win python render.py pdf     # só PDF
```

Não há suíte de testes nem linter. Validação é visual: renderizar e conferir o
`.html` no navegador e o `.pdf`. Figuras vêm de rodar `figuras.ipynb` inteiro
(Run All) com o kernel `Python (pandoc-win)` — o notebook grava PNGs em
`figuras/`, que o markdown referencia.

## Invariantes frágeis (fáceis de quebrar ao editar)

Três bugs reais já apareceram; o `template/` corrige, mas o conteúdo editável
pode reintroduzi-los:

1. **Todo heading de slide é `##` (nível 2), nunca `#`.** Um `#` solto no corpo
   confunde a detecção de `slide-level` do pandoc e colapsa os `##` seguintes em
   sub-slides verticais. `slide-level: 2` no front matter reforça, mas não
   protege contra um `#` novo no texto.
2. **`theme:` nunca vai no front matter de `apresentacao.md`.** Pandoc lê o mesmo
   campo para revealjs (nome de CSS, ex. `white`) e beamer (`\usetheme{...}`, que
   falharia). O tema é passado só via `-V theme=white` em `renderizar_html()`.
3. **`REVEALJS_URL` está fixado em `4.6.1` de propósito** (`render.py`). O
   template embutido no pandoc 3.1.3 espera a API de plugins do reveal.js 4.x.
   Versões 6.x geram HTML sem erro mas em branco no navegador (`Reveal is not
   defined`) — falha silenciosa. Revalide essa combinação antes de mudar a
   versão ou atualizar o pandoc.

## Convenções de figuras e estilo

- `estilo_graficos.py` define a paleta (validada pela skill `dataviz`) e helpers:
  `aplicar_estilo()`, `cores(n)` (paleta categórica de ordem fixa, `n` ≤ 8),
  `formatar_milhar(eixo)`, e `fluxograma(etapas, arquivo)` — substitui o Mermaid
  desenhando caixas/setas em matplotlib (zero dependência nova).
- PNGs usam **nome descritivo** (`crescimento-receita.png`, não `grafico2.png`):
  o nome é referenciado no markdown e sobrevive a reordenar slides.
- Tamanho de imagem por formato: `![](figuras/x.png){width=70%}` no markdown
  (funciona em revealjs e beamer).

## HTML autocontido e rede

`render.py` usa `--embed-resources`, que baixa o reveal.js da CDN
(`unpkg.com`) **no momento do render** e embute tudo num `.html` único. Se a
rede bloquear a CDN, a saída falha no render (não na apresentação). Vendorizar
uma cópia local + `-V revealjs-url=<pasta>` é a saída, não implementada por
ainda não ser problema confirmado.

## Pré-requisito de PDF

Beamer via `lualatex` precisa de uma distribuição LaTeX. Recomendada: **TinyTeX**
(instala em `%APPDATA%`, sem admin). O env conda não fornece o LaTeX.
