"""novo_projeto.py <destino>

Copia o template/ deste diretorio para o destino. Cria (uma vez) o ambiente
conda compartilhado "pandoc-win" entre todos os projetos criados a partir
deste template; nas proximas execucoes so copia o template.
"""
import shutil
import subprocess
import sys
from pathlib import Path

ENV_NAME = "pandoc-win"
BASE_DIR = Path(__file__).resolve().parent


def ambiente_existe():
    r = subprocess.run(["conda", "env", "list"], capture_output=True, text=True, check=True)
    return any(line.split() and line.split()[0] == ENV_NAME for line in r.stdout.splitlines())


def criar_ambiente():
    print(f"Ambiente conda '{ENV_NAME}' nao existe, criando...")
    subprocess.run(
        ["conda", "env", "create", "-n", ENV_NAME, "-f", str(BASE_DIR / "environment.yml")],
        check=True,
    )
    subprocess.run(
        ["conda", "run", "-n", ENV_NAME, "python", "-m", "ipykernel", "install", "--user",
         "--name", ENV_NAME, "--display-name", f"Python ({ENV_NAME})"],
        check=True,
    )


def main():
    if len(sys.argv) != 2:
        sys.exit("uso: python novo_projeto.py <caminho-do-novo-projeto>")
    destino = Path(sys.argv[1]).expanduser().resolve()

    if destino.exists():
        sys.exit(f"Ja existe: {destino} (nada foi sobrescrito)")

    if shutil.which("conda") is None:
        sys.exit("conda nao encontrado no PATH")

    if not ambiente_existe():
        criar_ambiente()
    else:
        print(f"Ambiente conda '{ENV_NAME}' ja existe, reaproveitando.")

    shutil.copytree(BASE_DIR / "template", destino)
    print(f"Projeto criado em: {destino}")
    print(f"Kernel Jupyter: 'Python ({ENV_NAME})' (selecione no VS Code ao abrir figuras.ipynb)")
    print("Gerar figuras: rode figuras.ipynb (Run All)")
    print(f"Renderizar: conda run -n {ENV_NAME} python render.py   (dentro da pasta do projeto)")


if __name__ == "__main__":
    main()
