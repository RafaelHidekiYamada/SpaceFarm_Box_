import argparse
import hashlib
import hmac
from pathlib import Path

# ============================================================
# SpaceFarm Box - Exemplo de Hash SHA-256
# Verificação de integridade de arquivo
# ============================================================

PASTA_PROJETO = Path(__file__).resolve().parent.parent
ARQUIVO_DADOS = PASTA_PROJETO / "data" / "dataset_real_nasa_power.csv"


def calcular_hash_sha256(caminho_arquivo, tamanho_bloco=1024 * 1024):
    """
    Calcula o hash SHA-256 de um arquivo.
    O hash permite verificar se o arquivo foi alterado.
    """

    sha256 = hashlib.sha256()

    with open(caminho_arquivo, "rb") as arquivo:
        for bloco in iter(lambda: arquivo.read(tamanho_bloco), b""):
            sha256.update(bloco)

    return sha256.hexdigest()


def criar_parser():
    parser = argparse.ArgumentParser(description="Calcula ou verifica SHA-256.")
    parser.add_argument(
        "arquivo",
        nargs="?",
        type=Path,
        default=ARQUIVO_DADOS,
        help="Arquivo a verificar (padrão: dataset NASA POWER).",
    )
    parser.add_argument(
        "--esperado",
        help="Hash SHA-256 esperado; encerra com erro se houver divergência.",
    )
    return parser


def main():
    argumentos = criar_parser().parse_args()
    arquivo_dados = argumentos.arquivo.resolve()
    if not arquivo_dados.is_file():
        raise SystemExit(f"Arquivo não encontrado: {arquivo_dados}")

    hash_arquivo = calcular_hash_sha256(arquivo_dados)

    print("====================================")
    print("SPACEFARM BOX - HASH SHA-256")
    print("====================================")
    print(f"Arquivo analisado: {arquivo_dados}")
    print(f"Hash SHA-256: {hash_arquivo}")
    print("====================================")
    print()
    print("Interpretação:")
    print("Se o arquivo for alterado, o hash gerado será diferente.")
    print("Isso ajuda a verificar a integridade dos dados ambientais.")

    if argumentos.esperado:
        esperado = argumentos.esperado.strip().lower()
        if not hmac.compare_digest(hash_arquivo, esperado):
            raise SystemExit("FALHA: o hash não corresponde ao valor esperado.")
        print("Integridade confirmada: o hash corresponde ao valor esperado.")


if __name__ == "__main__":
    main()
