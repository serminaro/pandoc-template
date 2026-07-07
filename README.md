# pandoc-template

Base reutilizavel para apresentacoes tecnicas com **Pandoc + Python puro**,
pensada para ambiente **Windows sem privilegio de administrador** (conda +
VS Code + Jupyter Notebook), sem depender do Quarto nem de Node/Chrome.

Alternativa mais "manual" ao `quarto-template` (Linux): aqui o Python
**não roda embutido no documento** — você gera os gráficos e diagramas à
parte, num notebook, e o Pandoc só junta markdown + imagens + citações.
Menos automático, menos peças dependendo de binários externos.

## Uso

```bash
python novo_projeto.py <caminho-do-novo-projeto>
cd <caminho-do-novo-projeto>
conda run -n pandoc-win python render.py
```

Isso copia `template/` para o destino. Todos os projetos criados a partir
daqui compartilham um único ambiente conda, `pandoc-win` (pandoc, pandas,
numpy, matplotlib, jupyter, ipykernel) — criado na primeira vez que você
roda `novo_projeto.py`, reaproveitado nas seguintes.

No Windows, os mesmos comandos funcionam no Prompt do Anaconda ou no
terminal integrado do VS Code (`python novo_projeto.py ...`, `conda run -n
pandoc-win python render.py`).

## Fluxo de trabalho

1. Abra `figuras.ipynb` no VS Code (selecione o kernel **Python
   (pandoc-win)**) e rode todas as células — gera os PNGs em `figuras/`.
2. Edite `apresentacao.md` (prosa, `##` separa slides, `![](figuras/x.png)`
   referencia imagem, `[@chave]` cita do `referencias.bib`).
3. `python render.py` (ou `render.py html` / `render.py pdf` para só um
   formato) — gera `apresentacao.html` (revealjs, autocontido) e
   `apresentacao.pdf` (beamer, via LuaLaTeX).

## O que vem no template

- `apresentacao.md` — markdown com metadata do revealjs (`theme`,
  `slideNumber`, `aspectratio`) e citação de exemplo.
- `referencias.bib` — aponte para o `.bib` exportado pelo Zotero + Better
  BibTeX (formato "Better BibTeX", "Keep updated" ligado) em vez deste
  arquivo de exemplo.
- `figuras.ipynb` — notebook que gera os PNGs (gráfico + diagrama).
- `estilo_graficos.py` — paleta/grade matplotlib (validadas pela skill
  `dataviz`) **mais** `fluxograma()`, que desenha caixas/setas com
  matplotlib — substitui o Mermaid (que dependeria de Node/Chrome,
  indisponível num Windows sem liberdade de instalação).
- `preambulo-beamer.tex` — ajustes do PDF (remove símbolos de navegação,
  numeração de página).
- `render.py` — chama o `pandoc` via `subprocess` para os dois formatos.
  Script Python puro (não bash/PowerShell) para funcionar igual em
  qualquer SO.

## Pré-requisitos (uma vez, na máquina Windows)

Diferente do `quarto-template` (que precisou de tarball + symlink no
Linux), aqui **tudo é instalável via conda, sem admin**:

```bash
conda install -c conda-forge pandoc
```

(o `environment.yml` já inclui `pandoc` — `conda env create -f
environment.yml` resolve tudo de uma vez; é isso que `novo_projeto.py` roda
sozinho na primeira vez.)

Para o PDF (beamer via LuaLaTeX), é necessária alguma distribuição LaTeX.
**TinyTeX** não exige admin (instala em `%APPDATA%`, não em
`Program Files`):

```powershell
# PowerShell, sem admin
iex (iwr https://yihui.org/tinytex/install-bin-windows.ps1 -UseBasicParsing)
```

Depois, confirme que o `lualatex` está no PATH (`lualatex --version`); se
não estiver, reabra o terminal (o instalador ajusta o PATH do usuário).

## Saída HTML — nota sobre rede

`render.py` usa `pandoc --embed-resources`, que busca o reveal.js de uma
CDN (`unpkg.com`/`jsdelivr.net`) **no momento de renderizar**, embutindo tudo
num único `.html` autocontido ao final. Se a rede corporativa bloquear essas
CDNs durante o render (não durante a apresentação — o HTML já sai pronto),
a alternativa é vendorizar uma cópia local do reveal.js e apontar
`-V revealjs-url=<pasta-local>` no `render.py`. Não implementado agora
porque ainda não é um problema confirmado — só vale a pena se o CDN
realmente falhar na sua rede.

## Armadilhas

Três bugs reais apareceram ao validar o template pela primeira vez. Corrigidos
no `template/`, mas registrados aqui porque são fáceis de reintroduzir por
engano ao editar o conteúdo:

1. **Todo heading de slide usa `##` (nível 2), nunca `#` (nível 1).** Um `#`
   isolado no meio do documento (por exemplo, pra "organizar em seções")
   confunde a detecção automática do `slide-level` do pandoc: os `##`
   seguintes deixam de virar slides horizontais e colapsam como sub-slides
   verticais de uma seção única. `apresentacao.md` já fixa
   `slide-level: 2` no front matter como reforço, mas isso não protege
   contra um `#` novo introduzido no corpo do texto.
2. **`theme:` não pode ir no front matter compartilhado.** O pandoc lê o
   mesmo campo `theme` tanto pro revealjs (nome de tema CSS válido, ex.:
   `white`) quanto pro beamer (tentando `\usetheme{theme}`, um comando
   LaTeX). Um valor como `white` não existe como tema beamer, e o PDF
   falha com `beamerthemewhite.sty not found`. Por isso o tema só é
   passado via `-V theme=white`, dentro de `renderizar_html()` em
   `render.py` — nunca no `apresentacao.md`.
3. **A versão do reveal.js em `REVEALJS_URL` (`render.py`) está fixada em
   `4.6.1` de propósito, não é um valor arbitrário.** O template embutido
   no pandoc 3.1.3 espera a API de plugins do reveal.js 4.x (objetos
   globais tipo `RevealNotes`/`RevealSearch`/`RevealZoom`, carregados como
   `<script>` clássico). Testei com `6.0.1` e o HTML saiu tecnicamente
   válido (arquivo gerado sem erro do pandoc), mas em branco no navegador,
   com `Reveal is not defined` no console — falha silenciosa, sem aviso na
   hora de renderizar. Se um dia atualizar o pandoc do ambiente, revalide
   essa combinação antes de mexer na versão do reveal.js.

## Adicionar mais um gráfico ou diagrama

O padrão do exemplo (`figuras.ipynb` → PNG em `figuras/` → referência em
`apresentacao.md`) se repete assim:

1. Em `figuras.ipynb`, uma célula nova por gráfico/diagrama:
   - Gráfico: monte o `DataFrame`, plote com `matplotlib` usando
     `cores()`/`formatar_milhar()` de `estilo_graficos.py` (mesma paleta em
     todos os gráficos), e salve com
     `fig.savefig("figuras/nome-descritivo.png", bbox_inches="tight")`.
   - Diagrama: `fluxograma(["Etapa 1", "Etapa 2", ...], "figuras/nome.png")`.
   - Use nome descritivo no arquivo (`crescimento-receita.png`, não
     `grafico2.png`) — fica referenciado no markdown, e "gráfico 2" perde o
     sentido assim que a ordem dos slides mudar.
2. Rode o notebook inteiro (Run All), não só a célula nova — mantém todas
   as figuras consistentes com o estado atual dos dados.
3. Em `apresentacao.md`, um `##` novo com `![](figuras/nome-descritivo.png)`.
   Se a imagem sair grande/pequena demais num dos dois formatos, ajuste o
   tamanho direto no markdown: `![](figuras/nome.png){width=70%}` (funciona
   tanto no revealjs quanto no beamer).
4. `python render.py` de novo (ou só `html`/`pdf` se quiser conferir mais
   rápido) — repete esse ciclo a cada mudança de dado, figura ou texto.

## Diferença central para o quarto-template

| | quarto-template (Linux) | pandoc-template (Windows, este) |
|---|---|---|
| Executa código Python embutido no doc | Sim (chunks `{python}`) | Não — roda à parte num notebook, salva PNG |
| Diagramas | Mermaid (precisa Node/Chrome) | matplotlib (`fluxograma()`, zero dependência nova) |
| Instalação da ferramenta principal | tarball em `~/opt` (sem apt) | `conda install -c conda-forge pandoc` |
| PDF | LuaLaTeX do sistema (`texlive-full`) | TinyTeX (sem admin, `%APPDATA%`) |
| Ambiente Python compartilhado | conda `quarto-debian` | conda `pandoc-win` |

## Licença

Distribuído sob a **GNU General Public License v3.0** (GPLv3) — veja
[`LICENSE`](LICENSE). Você pode usar, modificar e redistribuir livremente,
inclusive para fins comerciais, desde que qualquer versão modificada que você
distribua permaneça sob a mesma licença, com o código-fonte disponível.
