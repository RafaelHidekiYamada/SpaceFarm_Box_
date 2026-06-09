#!/usr/bin/env python3
"""
SpaceFarm Box — AWS Lambda: S3 → RDS MySQL
Pipeline: S3 recebe JSON de simulação → Lambda parseia e insere no RDS.
Idempotência: UNIQUE (arquivo_s3) garante que reprocessamento não duplica dados.

Variáveis de ambiente obrigatórias no Lambda console:
    RDS_HOST        hostname do RDS MySQL
    RDS_DB          nome do banco (ex: spacefarm)
    RDS_USER        usuário do banco
    RDS_PASSWORD    senha do banco
    RDS_PORT        porta (padrão: 3306)

Global Solution 2026.1 — Bloco 5 — Cloud AWS
Grupo:
    Arthur Lins Ocanha       RM 570110
    Lethícia Dias Pereira    RM 571431
    Rafael Hideki Yamada     RM 571041
"""

import json
import logging
import os
import urllib.parse
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

import boto3
import pymysql

# ── Configuração de logging (CloudWatch captura automaticamente) ──────────────
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# ── Variáveis de ambiente ─────────────────────────────────────────────────────
RDS_HOST = os.environ.get("RDS_HOST")
RDS_PORT = int(os.environ.get("RDS_PORT", "3306"))
RDS_DB = os.environ.get("RDS_DB")
RDS_USER = os.environ.get("RDS_USER")
RDS_PASS = os.environ.get("RDS_PASSWORD")
MAX_S3_OBJECT_BYTES = int(
    os.environ.get("MAX_S3_OBJECT_BYTES", str(5 * 1024 * 1024))
)

# Código de erro MySQL para violação de chave única (duplicata)
MYSQL_DUPLICATE_KEY = 1062

# Campos obrigatórios no payload JSON
CAMPOS_OBRIGATORIOS = [
    "substrato",
    "dias_simulados",
    "diametro_roseta_previsto_mm",
    "crescimento_relativo_controle_pct",
    "rotulo_viabilidade",
    "probabilidade_viabilidade",
    "timestamp_simulacao",
]

ROTULOS_VALIDOS = {"VIAVEL", "NAO_VIAVEL"}


def _decimal(nome, valor, minimo=None, maximo=None, obrigatorio=True):
    if valor is None and not obrigatorio:
        return None
    if isinstance(valor, bool):
        raise ValueError(f"{nome} deve ser numérico.")
    try:
        numero = Decimal(str(valor))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError(f"{nome} deve ser numérico.") from exc
    if not numero.is_finite():
        raise ValueError(f"{nome} deve ser finito.")
    if minimo is not None and numero < Decimal(str(minimo)):
        raise ValueError(f"{nome} deve ser maior ou igual a {minimo}.")
    if maximo is not None and numero > Decimal(str(maximo)):
        raise ValueError(f"{nome} deve ser menor ou igual a {maximo}.")
    return float(numero)


def _normalizar_contrato_simulador(data):
    try:
        solicitacao = data["solicitacao"]
        resultado = data["resultado_no_dia_solicitado"]
        rastreabilidade = data["rastreabilidade_classificador"]
    except (KeyError, TypeError) as exc:
        raise KeyError(f"Contrato do simulador incompleto: {exc}") from exc

    return {
        "substrato": solicitacao["substrato"],
        "dias_simulados": solicitacao["dias"],
        "diametro_roseta_previsto_mm": resultado["diametro_roseta_previsto_mm"],
        "crescimento_relativo_controle_pct": resultado[
            "crescimento_relativo_controle_pct"
        ],
        "rotulo_viabilidade": resultado["rotulo_viabilidade"],
        "probabilidade_viabilidade": resultado["probabilidade_viabilidade"],
        "timestamp_simulacao": data.get("gerado_em_utc")
        or datetime.now(timezone.utc).isoformat(),
        "versao_modelo": data.get("versao_contrato"),
        "sha256_dataset": rastreabilidade["dataset_sha256"],
    }


def _validar_payload(data):
    for campo in CAMPOS_OBRIGATORIOS:
        if campo not in data:
            raise KeyError(f"Campo obrigatório ausente: '{campo}'")

    data = dict(data)
    data["substrato"] = str(data["substrato"]).strip().upper()
    if not data["substrato"]:
        raise ValueError("substrato não pode ser vazio.")

    dias_simulados = _decimal("dias_simulados", data["dias_simulados"], 0, 20)
    if not dias_simulados.is_integer():
        raise ValueError("dias_simulados deve ser um inteiro entre 0 e 20.")
    data["dias_simulados"] = int(dias_simulados)
    data["diametro_roseta_previsto_mm"] = _decimal(
        "diametro_roseta_previsto_mm",
        data["diametro_roseta_previsto_mm"],
        0,
        obrigatorio=False,
    )
    data["crescimento_relativo_controle_pct"] = _decimal(
        "crescimento_relativo_controle_pct",
        data["crescimento_relativo_controle_pct"],
        0,
        obrigatorio=False,
    )
    data["probabilidade_viabilidade"] = _decimal(
        "probabilidade_viabilidade",
        data["probabilidade_viabilidade"],
        0,
        1,
        obrigatorio=False,
    )

    rotulo = data["rotulo_viabilidade"]
    if rotulo is None and data["dias_simulados"] < 4:
        data["rotulo_viabilidade"] = None
    else:
        data["rotulo_viabilidade"] = str(rotulo).strip().upper()
        if data["rotulo_viabilidade"] not in ROTULOS_VALIDOS:
            raise ValueError(
                f"Rótulo inválido: '{data['rotulo_viabilidade']}'. "
                f"Esperado: {ROTULOS_VALIDOS}"
            )

    sha256 = data.get("sha256_dataset")
    if sha256 is not None:
        sha256 = str(sha256).lower()
        if len(sha256) != 64 or any(
            caractere not in "0123456789abcdef" for caractere in sha256
        ):
            raise ValueError("sha256_dataset deve conter 64 caracteres hexadecimais.")
        data["sha256_dataset"] = sha256
    return data


# ─────────────────────────────────────────────────────────────────────────────
# FUNÇÕES DE NEGÓCIO (testáveis individualmente)
# ─────────────────────────────────────────────────────────────────────────────

def extrair_s3_info(event):
    """Extrai nome do bucket e chave do objeto a partir do evento S3.

    Args:
        event (dict): evento Lambda gerado pelo trigger S3

    Returns:
        tuple[str, str]: (bucket, key) com key URL-decoded

    Raises:
        KeyError: se o evento não tiver a estrutura esperada de S3
    """
    record = event["Records"][0]["s3"]
    bucket = record["bucket"]["name"]
    key    = urllib.parse.unquote_plus(record["object"]["key"])
    return bucket, key


def parsear_payload(body):
    """Parseia o corpo JSON e valida campos obrigatórios.

    Args:
        body (str | bytes): conteúdo do arquivo JSON lido do S3

    Returns:
        dict: payload validado

    Raises:
        ValueError: se o JSON for inválido ou o rótulo não for reconhecido
        KeyError: se algum campo obrigatório estiver ausente
    """
    try:
        data = json.loads(body)
    except (json.JSONDecodeError, TypeError) as exc:
        raise ValueError(f"JSON inválido: {exc}") from exc

    if not isinstance(data, dict):
        raise ValueError("O arquivo JSON deve conter um objeto.")
    if "versao_contrato" in data:
        data = _normalizar_contrato_simulador(data)
    return _validar_payload(data)


def montar_insert(data, arquivo_s3):
    """Monta o SQL INSERT e a tupla de valores correspondente.

    Args:
        data (dict): payload validado por parsear_payload()
        arquivo_s3 (str): chave do arquivo no S3 (usada como identificador único)

    Returns:
        tuple[str, tuple]: (sql_com_placeholders, valores)
    """
    sql = """
        INSERT INTO simulacao
            (substrato, dias_simulados, diametro_previsto_mm,
             crescimento_relativo_pct, rotulo_viabilidade,
             probabilidade, timestamp_simulacao, arquivo_s3,
             versao_modelo, sha256_dataset)
        VALUES
            (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    valores = (
        data["substrato"],
        data["dias_simulados"],
        data["diametro_roseta_previsto_mm"],
        data["crescimento_relativo_controle_pct"],
        data["rotulo_viabilidade"],
        data["probabilidade_viabilidade"],
        data["timestamp_simulacao"],
        arquivo_s3,
        data.get("versao_modelo"),
        data.get("sha256_dataset"),
    )
    return sql, valores


def inserir_simulacao(conn, data, arquivo_s3):
    """Insere dados no RDS. Detecta duplicatas pelo código MySQL 1062.

    Args:
        conn: conexão pymysql ativa
        data (dict): payload validado
        arquivo_s3 (str): chave S3 usada como chave única

    Returns:
        str: "inserted" em inserção nova, "duplicate" em arquivo já processado

    Raises:
        Exception: qualquer erro MySQL que não seja duplicata
    """
    sql, valores = montar_insert(data, arquivo_s3)
    try:
        with conn.cursor() as cursor:
            cursor.execute(sql, valores)
        conn.commit()
        return "inserted"
    except Exception as exc:
        # Verificar se é violação de chave única (error code 1062)
        codigo = exc.args[0] if exc.args else None
        if codigo == MYSQL_DUPLICATE_KEY:
            conn.rollback()
            return "duplicate"
        raise


def conectar_rds():
    """Cria e retorna uma conexão pymysql ao RDS MySQL.

    Returns:
        pymysql.Connection: conexão ativa

    Raises:
        pymysql.err.OperationalError: se o banco não estiver acessível
    """
    configuracao = {
        "RDS_HOST": RDS_HOST,
        "RDS_DB": RDS_DB,
        "RDS_USER": RDS_USER,
        "RDS_PASSWORD": RDS_PASS,
    }
    ausentes = [nome for nome, valor in configuracao.items() if not valor]
    if ausentes:
        raise RuntimeError(
            "Variáveis de ambiente obrigatórias ausentes: " + ", ".join(ausentes)
        )

    configuracao_conexao = {
        "host": RDS_HOST,
        "port": RDS_PORT,
        "db": RDS_DB,
        "user": RDS_USER,
        "password": RDS_PASS,
        "cursorclass": pymysql.cursors.DictCursor,
        "connect_timeout": 5,
        "read_timeout": 20,
        "write_timeout": 20,
        "autocommit": False,
    }
    ssl_ca = os.environ.get("RDS_SSL_CA")
    if ssl_ca:
        configuracao_conexao["ssl"] = {"ca": ssl_ca}

    return pymysql.connect(**configuracao_conexao)


# ─────────────────────────────────────────────────────────────────────────────
# HANDLER PRINCIPAL
# ─────────────────────────────────────────────────────────────────────────────

def handler(event, context):
    """Ponto de entrada do Lambda. Orquestra leitura S3, parsing e inserção RDS.

    Args:
        event (dict): evento S3 (gerado automaticamente pelo trigger)
        context: objeto de contexto Lambda (não utilizado)

    Returns:
        dict: resposta HTTP-like com statusCode e body JSON
    """
    # 1. Extrair localização do arquivo no S3
    try:
        bucket, key = extrair_s3_info(event)
    except (KeyError, IndexError) as exc:
        logger.error("Evento S3 inválido: %s", exc)
        return {"statusCode": 400, "body": json.dumps({"erro": str(exc)})}

    logger.info("Processando: s3://%s/%s", bucket, key)
    if not key.lower().endswith(".json"):
        return {
            "statusCode": 400,
            "body": json.dumps({"erro": "Somente objetos .json são aceitos."}),
        }

    # 2. Ler o arquivo do S3
    s3 = boto3.client("s3")
    try:
        obj = s3.get_object(Bucket=bucket, Key=key)
        tamanho = int(obj.get("ContentLength", 0))
        if tamanho > MAX_S3_OBJECT_BYTES:
            raise ValueError(
                f"Objeto S3 excede o limite de {MAX_S3_OBJECT_BYTES} bytes."
            )
        conteudo = obj["Body"].read(MAX_S3_OBJECT_BYTES + 1)
        if len(conteudo) > MAX_S3_OBJECT_BYTES:
            raise ValueError(
                f"Objeto S3 excede o limite de {MAX_S3_OBJECT_BYTES} bytes."
            )
        body = conteudo.decode("utf-8-sig")
    except Exception as exc:
        logger.error("Falha ao ler S3 [s3://%s/%s]: %s", bucket, key, exc)
        raise

    # 3. Parsear e validar o payload
    try:
        data = parsear_payload(body)
    except (ValueError, KeyError) as exc:
        logger.error("Payload inválido [%s]: %s", key, exc)
        return {"statusCode": 400, "body": json.dumps({"erro": str(exc)})}

    diametro = data["diametro_roseta_previsto_mm"]
    logger.info(
        "Substrato: %s | Rótulo: %s | Diâmetro: %s",
        data["substrato"],
        data["rotulo_viabilidade"],
        "N/D" if diametro is None else f"{diametro:.2f}mm",
    )

    # 4. Inserir no RDS
    conn = conectar_rds()
    try:
        resultado = inserir_simulacao(conn, data, key)
    finally:
        conn.close()

    if resultado == "duplicate":
        logger.warning("Arquivo já processado (ignorado): %s", key)
        return {
            "statusCode": 200,
            "body": json.dumps({"status": "skipped", "arquivo": key}),
        }

    logger.info("Inserido com sucesso: %s", key)
    return {
        "statusCode": 200,
        "body": json.dumps({"status": "ok", "arquivo": key}),
    }
