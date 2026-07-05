import datetime
import shutil
import subprocess
import sys
from pathlib import Path

PASTA = Path(__file__).resolve().parent
FONTE = PASTA / "apresentacao.md"
BIB = PASTA / "referencias.bib"
PREAMBULO_BEAMER = PASTA / "preambulo-beamer.tex"
REVEALJS_URL = "https://unpkg.com/reveal.js@4.6.1"


def checar_pandoc():
    if shutil.which("pandoc") is None:
        sys.exit("pandoc nao encontrado no PATH (ative o ambiente conda 'pandoc-win').")


def renderizar_html():
    saida = PASTA / "apresentacao.html"
    cmd = [
        "pandoc", str(FONTE),
        "--standalone",
        "--embed-resources",
        "--to", "revealjs",
        "-V", f"revealjs-url={REVEALJS_URL}",
        "-V", "theme=white",
        "--citeproc",
        "--bibliography", str(BIB),
        "--metadata", f"date={datetime.date.today().isoformat()}",
        "-o", str(saida),
    ]
    subprocess.run(cmd, check=True, cwd=PASTA)
    print(f"HTML gerado: {saida}")


def renderizar_pdf():
    saida = PASTA / "apresentacao.pdf"
    cmd = [
        "pandoc", str(FONTE),
        "--to", "beamer",
        "--pdf-engine", "lualatex",
        "--include-in-header", str(PREAMBULO_BEAMER),
        "--citeproc",
        "--bibliography", str(BIB),
        "--metadata", f"date={datetime.date.today().isoformat()}",
        "-o", str(saida),
    ]
    subprocess.run(cmd, check=True, cwd=PASTA)
    print(f"PDF gerado: {saida}")


if __name__ == "__main__":
    checar_pandoc()
    alvo = sys.argv[1] if len(sys.argv) > 1 else "all"
    if alvo in ("all", "html"):
        renderizar_html()
    if alvo in ("all", "pdf"):
        renderizar_pdf()
