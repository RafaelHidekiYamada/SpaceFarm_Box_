import hashlib
import json
import logging
import os
from decimal import Decimal, InvalidOperation
from urllib.parse import unquote_plus

import boto3
import pymysql

# Lambda de ingestao: S3 -> validacao -> RDS MySQL -> CloudWatch

LOGGER = logging.getLogger()
LOGGER.setLevel(os.environ.get("LOG_LEVEL", "INFO").upper())

MAX_ARQUIVO_BYTES = int(os.environ.get("MAX_ARQUIVO_BYTES", str(5 * 1024 * 1024)))
MAX_LEITURAS_POR_ARQUIVO = int(os.environ.get("MAX_LEITURAS_POR_ARQUIVO", "1000"))
MODOS_VALIDOS = {"ESTUFA_LUNAR", "BASE_REMOTA_TERRA", "MODULO_TESTE"}
LIMITES = {
    "temperatura": (Decimal("-50"), Decimal("80")),
    "umidade_ar": (Decimal("0"), Decimal("100")),
    "umidade_solo": (Decimal("0"), Decimal("100")),
    "pressao": (Decimal("500"), Decimal("1300")),
}

_s3_client = None


def obter_s3_client():
    global _s3_client
    if _s3_client is None:
        _s3_client = boto3.client("s3")
    return _s3_client


def conectar_banco():
    """Conecta ao RDS usando apenas configuracao externa."""
    obrigatorias = ("DB_HOST", "DB_USER", "DB_PASSWORD", "DB_NAME")
    ausentes = [nome for nome in obrigatorias if not os.environ.get(nome)]
    if ausentes:
        raise RuntimeError(
            "Variáveis de ambiente obrigatórias ausentes: " + ", ".join(ausentes)
        )

    configuracao = {
        "host": os.environ["DB_HOST"],
        "user": os.environ["DB_USER"],
        "password": os.environ["DB_PASSWORD"],
        "database": os.environ["DB_NAME"],
        "port": int(os.environ.get("DB_PORT", "3306")),
        "connect_timeout": 10,
        "read_timeout": 20,
        "write_timeout": 20,
        "charset": "utf8mb4",
        "autocommit": False,
        "cursorclass": pymysql.cursors.DictCursor,
    }

    ssl_ca = os.environ.get("DB_SSL_CA")
    if ssl_ca:
        configuracao["ssl"] = {"ca": ssl_ca}

    return pymysql.connect(**configuracao)


def normalizar_dados(conteudo_json):
    """Aceita um objeto ou uma lista nao vazia, dentro do limite configurado."""
    if isinstance(conteudo_json, dict):
        leituras = [conteudo_json]
    elif isinstance(conteudo_json, list):
        leituras = conteudo_json
    else:
        raise ValueError("O JSON deve conter um objeto ou uma lista de objetos.")

    if not leituras:
        raise ValueError("O arquivo JSON não contém leituras.")
    if len(leituras) > MAX_LEITURAS_POR_ARQUIVO:
        raise ValueError(
            f"O arquivo excede o limite de {MAX_LEITURAS_POR_ARQUIVO} leituras."
        )
    return leituras


def _decimal_no_intervalo(nome, valor):
    try:
        numero = Decimal(str(valor))
    except (InvalidOperation, TypeError, ValueError) as erro:
        raise ValueError(f"{nome} deve ser numérico.") from erro

    minimo, maximo = LIMITES[nome]
    if not numero.is_finite() or not minimo <= numero <= maximo:
        raise ValueError(f"{nome} deve estar entre {minimo} e {maximo}.")
    return numero.quantize(Decimal("0.01"))


def _classificar_risco(temperatura, umidade_ar, umidade_solo, pressao):
    niveis = []

    niveis.append(
        "CRITICO"
        if temperatura < 15 or temperatura > 34
        else "ATENCAO"
        if temperatura < 18 or temperatura > 28
        else "NORMAL"
    )
    niveis.append(
        "CRITICO"
        if umidade_ar < 30 or umidade_ar > 80
        else "ATENCAO"
        if umidade_ar < 40 or umidade_ar > 70
        else "NORMAL"
    )
    niveis.append(
        "CRITICO"
        if umidade_solo < 25 or umidade_solo > 85
        else "ATENCAO"
        if umidade_solo < 40 or umidade_solo > 70
        else "NORMAL"
    )
    niveis.append(
        "CRITICO"
        if pressao < 900 or pressao > 1100
        else "ATENCAO"
        if pressao < 950 or pressao > 1050
        else "NORMAL"
    )

    atencoes = niveis.count("ATENCAO")
    if "CRITICO" in niveis or atencoes >= 2:
        return "CRITICO"
    if atencoes == 1:
        return "ATENCAO"
    return "NORMAL"


def validar_leitura(leitura):
    """Valida tipos e faixas; o risco confiavel e sempre recalculado."""
    if not isinstance(leitura, dict):
        raise ValueError("Cada leitura deve ser um objeto JSON.")

    modo = str(leitura.get("modo", "")).strip().upper()
    if modo not in MODOS_VALIDOS:
        raise ValueError(f"modo inválido: {modo or '<vazio>'}.")

    valores = {
        campo: _decimal_no_intervalo(campo, leitura.get(campo))
        for campo in LIMITES
    }
    risco = _classificar_risco(**valores)
    risco_informado = str(leitura.get("risco", "")).strip().upper()
    if risco_informado and risco_informado != risco:
        raise ValueError(
            f"risco informado ({risco_informado}) difere do calculado ({risco})."
        )

    return {"modo": modo, **valores, "risco": risco}


def _id_evento(bucket, key, identificador_objeto, indice):
    origem = f"{bucket}\0{key}\0{identificador_objeto}\0{indice}"
    return hashlib.sha256(origem.encode("utf-8")).hexdigest()


def inserir_leituras(
    conexao,
    leituras,
    origem_arquivo,
    *,
    bucket="",
    identificador_objeto="",
):
    """Insere leituras validadas e ignora repeticoes do mesmo evento S3."""
    validadas = [validar_leitura(leitura) for leitura in leituras]
    sql = """
        INSERT INTO leituras_cloud (
            id_evento,
            bucket_origem,
            origem_arquivo,
            indice_registro,
            modo,
            temperatura,
            umidade_ar,
            umidade_solo,
            pressao,
            risco
        ) VALUES (
            %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
        )
        ON DUPLICATE KEY UPDATE id_evento = VALUES(id_evento)
    """

    total_inserido = 0
    with conexao.cursor() as cursor:
        for indice, leitura in enumerate(validadas):
            cursor.execute(
                sql,
                (
                    _id_evento(bucket, origem_arquivo, identificador_objeto, indice),
                    bucket,
                    origem_arquivo,
                    indice,
                    leitura["modo"],
                    leitura["temperatura"],
                    leitura["umidade_ar"],
                    leitura["umidade_solo"],
                    leitura["pressao"],
                    leitura["risco"],
                ),
            )
            total_inserido += max(cursor.rowcount, 0)

    return total_inserido


def _ler_json_s3(bucket, key):
    resposta = obter_s3_client().get_object(Bucket=bucket, Key=key)
    tamanho = int(resposta.get("ContentLength", 0))
    if tamanho > MAX_ARQUIVO_BYTES:
        raise ValueError(f"Arquivo excede o limite de {MAX_ARQUIVO_BYTES} bytes.")

    conteudo = resposta["Body"].read(MAX_ARQUIVO_BYTES + 1)
    if len(conteudo) > MAX_ARQUIVO_BYTES:
        raise ValueError(f"Arquivo excede o limite de {MAX_ARQUIVO_BYTES} bytes.")

    try:
        return json.loads(conteudo.decode("utf-8-sig"))
    except (UnicodeDecodeError, json.JSONDecodeError) as erro:
        raise ValueError("Arquivo S3 não contém JSON UTF-8 válido.") from erro


def lambda_handler(event, context):
    """Processa notificacoes S3 de forma transacional e idempotente."""
    records = event.get("Records") if isinstance(event, dict) else None
    if not records:
        return {
            "statusCode": 200,
            "body": json.dumps(
                {"mensagem": "Evento de teste recebido sem registros do S3."}
            ),
        }
    if not isinstance(records, list):
        raise ValueError("Records deve ser uma lista.")

    total_arquivos = 0
    total_inseridos = 0
    total_duplicados = 0
    conexao = conectar_banco()

    try:
        for record in records:
            if record.get("eventSource") not in (None, "aws:s3"):
                raise ValueError("Evento recebido não é uma notificação do S3.")

            bucket = record["s3"]["bucket"]["name"]
            objeto = record["s3"]["object"]
            key = unquote_plus(objeto["key"])
            if not key.lower().endswith(".json"):
                raise ValueError(f"Extensão não permitida para o objeto: {key}")

            identificador = (
                objeto.get("versionId")
                or objeto.get("eTag")
                or objeto.get("sequencer")
                or "sem-identificador"
            )
            LOGGER.info("Processando s3://%s/%s", bucket, key)

            leituras = normalizar_dados(_ler_json_s3(bucket, key))
            inseridos = inserir_leituras(
                conexao,
                leituras,
                key,
                bucket=bucket,
                identificador_objeto=identificador,
            )
            conexao.commit()

            total_arquivos += 1
            total_inseridos += inseridos
            total_duplicados += len(leituras) - inseridos
            LOGGER.info(
                "Arquivo concluido: registros=%d, novos=%d",
                len(leituras),
                inseridos,
            )
    except Exception:
        conexao.rollback()
        LOGGER.exception("Falha na ingestao; a transacao atual foi revertida.")
        raise
    finally:
        conexao.close()

    return {
        "statusCode": 200,
        "body": json.dumps(
            {
                "mensagem": "Ingestão finalizada com sucesso.",
                "arquivos_processados": total_arquivos,
                "registros_inseridos": total_inseridos,
                "registros_duplicados": total_duplicados,
            },
            ensure_ascii=False,
        ),
    }
