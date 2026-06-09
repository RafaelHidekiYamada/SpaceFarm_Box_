# Requer: pip install -e . na raiz do repositório antes da primeira execução.
"""CLI para consultar o modelo de desenvolvimento vegetal."""

import argparse
import json
import sys
from pathlib import Path

PASTA_PROJETO = Path(__file__).resolve().parents[2]
PASTA_CODIGO = PASTA_PROJETO / "src"
if str(PASTA_CODIGO) in sys.path:
    sys.path.remove(str(PASTA_CODIGO))
sys.path.insert(0, str(PASTA_CODIGO))

from spacefarm_box import obter_catalogo, simular_desenvolvimento  # noqa: E402


def criar_parser():
    parser = argparse.ArgumentParser(description="Simula cultivo espacial SpaceFarm Box")
    parser.add_argument("--catalogo", action="store_true", help="Exibe opcoes suportadas")
    parser.add_argument("--corpo", default="LUA")
    parser.add_argument("--semente", default="ARABIDOPSIS_THALIANA_COL0")
    parser.add_argument("--substrato", default="APOLLO_17")
    parser.add_argument("--dias", type=int, default=20)
    parser.add_argument("--saida", type=Path, help="Arquivo JSON opcional")
    return parser


def main():
    argumentos = criar_parser().parse_args()
    resultado = (
        obter_catalogo()
        if argumentos.catalogo
        else simular_desenvolvimento(
            argumentos.corpo,
            argumentos.semente,
            argumentos.substrato,
            argumentos.dias,
        )
    )
    texto = json.dumps(resultado, indent=2, ensure_ascii=False) + "\n"
    if argumentos.saida:
        argumentos.saida.parent.mkdir(parents=True, exist_ok=True)
        argumentos.saida.write_text(texto, encoding="utf-8")
    print(texto, end="")


if __name__ == "__main__":
    main()
