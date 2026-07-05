import matplotlib as mpl
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

SUPERFICIE = "#fcfcfb"
TINTA_PRIMARIA = "#0b0b0b"
TINTA_SECUNDARIA = "#52514e"
TINTA_MUTED = "#898781"
GRADE = "#e1e0d9"
EIXO = "#c3c2b7"

# Ordem fixa, nunca ciclada aleatoriamente entre graficos (identidade da serie).
CATEGORICAS = [
    "#2a78d6",  # azul
    "#1baf7a",  # agua
    "#eda100",  # amarelo
    "#008300",  # verde
    "#4a3aa7",  # violeta
    "#e34948",  # vermelho
    "#e87ba4",  # magenta
    "#eb6834",  # laranja
]

STATUS = {
    "bom": "#0ca30c",
    "atencao": "#fab219",
    "grave": "#ec835a",
    "critico": "#d03b3b",
}


def aplicar_estilo():
    mpl.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Segoe UI", "DejaVu Sans", "Arial"],
        "figure.facecolor": SUPERFICIE,
        "axes.facecolor": SUPERFICIE,
        "axes.edgecolor": EIXO,
        "axes.labelcolor": TINTA_SECUNDARIA,
        "axes.grid": True,
        "axes.axisbelow": True,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "grid.color": GRADE,
        "grid.linewidth": 1,
        "grid.linestyle": "-",
        "text.color": TINTA_PRIMARIA,
        "xtick.color": TINTA_MUTED,
        "ytick.color": TINTA_MUTED,
        "legend.frameon": False,
        "lines.linewidth": 2,
        "lines.solid_capstyle": "round",
        "lines.solid_joinstyle": "round",
        "savefig.facecolor": SUPERFICIE,
        "savefig.dpi": 150,
    })


def cores(n):
    if n > len(CATEGORICAS):
        raise ValueError(f"paleta fixa tem {len(CATEGORICAS)} cores, pediu {n}")
    return CATEGORICAS[:n]


def formatar_milhar(eixo):
    eixo.set_major_formatter(
        mticker.FuncFormatter(lambda x, _: f"{x:,.0f}".replace(",", "."))
    )


def fluxograma(etapas, arquivo, largura_caixa=2.2, altura_caixa=0.9, espaco=0.6):
    """Desenha um fluxo horizontal simples (caixas + setas) e salva em `arquivo`.

    `etapas` e uma lista de strings, uma por caixa, na ordem do fluxo.
    Substitui o papel do Mermaid quando nao ha Node/Chrome disponivel.
    """
    aplicar_estilo()
    n = len(etapas)
    largura_total = n * largura_caixa + (n - 1) * espaco
    fig, ax = plt.subplots(figsize=(largura_total, altura_caixa + 0.6))

    for i, texto in enumerate(etapas):
        x0 = i * (largura_caixa + espaco)
        caixa = FancyBboxPatch(
            (x0, 0), largura_caixa, altura_caixa,
            boxstyle="round,pad=0.02,rounding_size=0.08",
            linewidth=1, edgecolor=CATEGORICAS[0],
            facecolor="#eaf1fb",
        )
        ax.add_patch(caixa)
        ax.text(
            x0 + largura_caixa / 2, altura_caixa / 2, texto,
            ha="center", va="center", fontsize=11, color=TINTA_PRIMARIA,
        )
        if i < n - 1:
            seta = FancyArrowPatch(
                (x0 + largura_caixa, altura_caixa / 2),
                (x0 + largura_caixa + espaco, altura_caixa / 2),
                arrowstyle="-|>", mutation_scale=14,
                linewidth=1.5, color=TINTA_SECUNDARIA,
            )
            ax.add_patch(seta)

    ax.set_xlim(-0.1, largura_total + 0.1)
    ax.set_ylim(-0.1, altura_caixa + 0.1)
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(arquivo, bbox_inches="tight")
    plt.close(fig)
