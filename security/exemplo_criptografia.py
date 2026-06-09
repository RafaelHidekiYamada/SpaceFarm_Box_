import hashlib
import json
import os
import sys
from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

# Reutiliza calcular_hash_sha256 do módulo irmão (sem duplicar)
_PASTA = Path(__file__).resolve().parent
if str(_PASTA) not in sys.path:
    sys.path.insert(0, str(_PASTA))
from exemplo_hash_sha256 import calcular_hash_sha256  # noqa: E402

# ============================================================
# SpaceFarm Box — Etapa 9
# Demonstração de Criptografia: SHA-256, AES-256-GCM, RSA-2048-PSS
# ============================================================

PASTA_PROJETO = _PASTA.parent
ARQUIVO_DATASET = (
    PASTA_PROJETO / "data" / "agricultura_espacial" / "crescimento_arabidopsis_lunar.csv"
)


# ---------------------------------------------------------------------------
# Mecanismo 1 — SHA-256 (integridade)
# calcular_hash_sha256 já importado de exemplo_hash_sha256.py
# ---------------------------------------------------------------------------

def hash_dados_bytes(dados: bytes) -> str:
    """SHA-256 de dados em memória (complementa calcular_hash_sha256 para arquivos)."""
    return hashlib.sha256(dados).hexdigest()


# ---------------------------------------------------------------------------
# Mecanismo 2 — AES-256-GCM (simétrica — confidencialidade + integridade AEAD)
# Contexto: cifrar leitura do sensor ESP32 antes de enviar para S3/Lambda.
# AES-GCM garante confidencialidade e autenticidade em uma só operação.
# ---------------------------------------------------------------------------

def cifrar_leitura_sensor(dados_json: str) -> tuple[bytes, bytes, bytes]:
    """
    Cifra dados do sensor com AES-256-GCM.
    Retorna (chave, nonce, ciphertext_com_tag).
    A chave e o nonce devem ser transmitidos por canal seguro separado.
    """
    chave = AESGCM.generate_key(bit_length=256)   # 32 bytes aleatórios
    nonce = os.urandom(12)                          # 96 bits — recomendado pelo NIST para GCM
    cifrador = AESGCM(chave)
    cifrado = cifrador.encrypt(nonce, dados_json.encode("utf-8"), None)
    return chave, nonce, cifrado


def decifrar_leitura_sensor(chave: bytes, nonce: bytes, cifrado: bytes) -> str:
    """
    Decifra e verifica integridade com AES-256-GCM.
    Lança InvalidTag se os dados foram adulterados.
    """
    cifrador = AESGCM(chave)
    plaintext = cifrador.decrypt(nonce, cifrado, None)
    return plaintext.decode("utf-8")


# ---------------------------------------------------------------------------
# Mecanismo 3 — RSA-2048 com PSS (assimétrica — autenticidade)
# Contexto: assinar hash do dataset de Arabidopsis antes da publicação.
# Quem recebe pode verificar que o dataset veio de uma fonte confiável
# e não foi adulterado (mitigação de data poisoning no modelo ML).
# ---------------------------------------------------------------------------

def gerar_par_chaves_rsa() -> tuple:
    """Gera par RSA-2048. Retorna (chave_privada, chave_publica)."""
    chave_privada = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
    )
    return chave_privada, chave_privada.public_key()


def _padding_pss() -> padding.PSS:
    return padding.PSS(
        mgf=padding.MGF1(hashes.SHA256()),
        salt_length=padding.PSS.MAX_LENGTH,
    )


def assinar_hash_dataset(chave_privada, hash_bytes: bytes) -> bytes:
    """Assina hash_bytes com RSA-2048-PSS. Retorna assinatura."""
    return chave_privada.sign(hash_bytes, _padding_pss(), hashes.SHA256())


def verificar_assinatura(chave_publica, hash_bytes: bytes, assinatura: bytes) -> bool:
    """
    Verifica assinatura RSA-PSS.
    Retorna True se válida; False se a assinatura ou os dados foram adulterados.
    """
    try:
        chave_publica.verify(assinatura, hash_bytes, _padding_pss(), hashes.SHA256())
        return True
    except InvalidSignature:
        return False


# ---------------------------------------------------------------------------
# Main — fluxo completo de demonstração
# ---------------------------------------------------------------------------

def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    print()
    print("=" * 54)
    print("SpaceFarm Box — Demonstração de Criptografia")
    print("=" * 54)

    # --- Dados simulados de sensor ESP32 ---
    leitura = {
        "substrato": "APOLLO_17",
        "dia": 20,
        "temperatura_C": 24.5,
        "umidade_pct": 68.2,
    }
    leitura_json = json.dumps(leitura, ensure_ascii=False)
    leitura_bytes = leitura_json.encode("utf-8")

    # [1] SHA-256 da leitura em memória
    hash_leitura = hash_dados_bytes(leitura_bytes)
    print(f"[1] SHA-256 da leitura: {hash_leitura}")

    # [2] AES-256-GCM — cifrar
    chave, nonce, cifrado = cifrar_leitura_sensor(leitura_json)
    print(f"[2] AES-GCM: leitura cifrada ({len(cifrado)} bytes)")

    # [3] AES-256-GCM — decifrar e verificar integridade
    decifrado = decifrar_leitura_sensor(chave, nonce, cifrado)
    assert decifrado == leitura_json, "ERRO: dados corrompidos após decifração"
    print("[3] AES-GCM: decifrado OK — dados íntegros")

    # [4] SHA-256 do dataset real (reutiliza calcular_hash_sha256 do módulo irmão)
    hash_dataset_hex = calcular_hash_sha256(ARQUIVO_DATASET)
    print(f"[4] SHA-256 do dataset: {hash_dataset_hex}")

    # [5] RSA-2048-PSS — gerar par e assinar
    chave_privada, chave_publica = gerar_par_chaves_rsa()
    hash_dataset_bytes = bytes.fromhex(hash_dataset_hex)
    assinatura = assinar_hash_dataset(chave_privada, hash_dataset_bytes)
    print(f"[5] RSA: assinatura gerada ({len(assinatura)} bytes)")

    # [6] Verificar assinatura — deve ser VÁLIDA
    valida = verificar_assinatura(chave_publica, hash_dataset_bytes, assinatura)
    simbolo = "✓" if valida else "✗"
    resultado = "VÁLIDA" if valida else "INVÁLIDA"
    print(f"[6] RSA: verificação {resultado} {simbolo}")

    # [7] Adulteração deliberada — inverte 1 bit no hash e verifica novamente
    hash_adulterado = bytes([hash_dataset_bytes[0] ^ 0xFF]) + hash_dataset_bytes[1:]
    valida_apos = verificar_assinatura(chave_publica, hash_adulterado, assinatura)
    if valida_apos:
        print("[7] RSA adulterado: verificação VÁLIDA (INESPERADO — revisar implementação)")
    else:
        print("[7] RSA adulterado: verificação INVÁLIDA ✗ (proteção funcionando)")

    print("=" * 54)
    print("Fim da demonstração")
    print("=" * 54)
    print()


if __name__ == "__main__":
    main()
