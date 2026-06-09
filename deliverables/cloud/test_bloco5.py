import json
import os
import sys
from unittest.mock import MagicMock, patch

import pytest

sys.path.insert(
    0,
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
)

import deliverables.cloud.lambda_function as cloud_module
from deliverables.cloud.lambda_function import (
    MYSQL_DUPLICATE_KEY,
    conectar_rds,
    extrair_s3_info,
    handler,
    inserir_simulacao,
    montar_insert,
    parsear_payload,
)

# ─── Fixtures compartilhados ──────────────────────────────────────────────────

PAYLOAD_VALIDO = {
    "substrato":                     "APOLLO_17",
    "dias_simulados":                20,
    "diametro_roseta_previsto_mm":   7.24,
    "crescimento_relativo_controle_pct": 36.71,
    "rotulo_viabilidade":            "NAO_VIAVEL",
    "probabilidade_viabilidade":     0.87,
    "timestamp_simulacao":           "2026-06-09T10:00:00",
    "versao_modelo":                 "1.0",
    "sha256_dataset": (
        "9a5a86746b27388d723bb7ef92ee2233ba456803697a957ed58effb60cc443b4"
    ),
}

EVENTO_S3 = {
    "Records": [{
        "s3": {
            "bucket": {"name": "spacefarm-simulacoes"},
            "object": {"key": "resultados/apollo17_20260609.json"},
        }
    }]
}


def _mock_s3_com_payload(payload_dict):
    """Retorna um mock boto3 S3 client que devolve payload_dict como body."""
    mock_s3 = MagicMock()
    mock_s3.get_object.return_value = {
        "Body": MagicMock(read=MagicMock(return_value=json.dumps(payload_dict).encode()))
    }
    return mock_s3


def _mock_conn_sucesso():
    """Retorna mock de conexão pymysql que executa sem erros."""
    mock_conn  = MagicMock()
    mock_cursor = mock_conn.cursor.return_value.__enter__.return_value
    return mock_conn, mock_cursor


# ─── extrair_s3_info ──────────────────────────────────────────────────────────

def test_extrair_s3_info_retorna_bucket_correto():
    bucket, _ = extrair_s3_info(EVENTO_S3)
    assert bucket == "spacefarm-simulacoes"


def test_extrair_s3_info_retorna_key_correto():
    _, key = extrair_s3_info(EVENTO_S3)
    assert key == "resultados/apollo17_20260609.json"


def test_extrair_s3_info_decodifica_url_encoding():
    evento = {
        "Records": [{"s3": {
            "bucket": {"name": "bucket"},
            "object": {"key": "pasta/arquivo+com+espacos.json"},
        }}]
    }
    _, key = extrair_s3_info(evento)
    assert " " in key


def test_extrair_s3_info_levanta_key_error_para_evento_vazio():
    with pytest.raises(KeyError):
        extrair_s3_info({})


# ─── parsear_payload ──────────────────────────────────────────────────────────

def test_parsear_payload_aceita_payload_completo():
    resultado = parsear_payload(json.dumps(PAYLOAD_VALIDO))
    assert resultado["substrato"] == "APOLLO_17"


def test_parsear_payload_levanta_value_error_para_json_invalido():
    with pytest.raises(ValueError, match="JSON inválido"):
        parsear_payload("isso nao e json {{{")


def test_parsear_payload_levanta_key_error_para_campo_ausente():
    payload_incompleto = {k: v for k, v in PAYLOAD_VALIDO.items()
                          if k != "rotulo_viabilidade"}
    with pytest.raises(KeyError, match="rotulo_viabilidade"):
        parsear_payload(json.dumps(payload_incompleto))


def test_parsear_payload_levanta_value_error_para_rotulo_invalido():
    payload = {**PAYLOAD_VALIDO, "rotulo_viabilidade": "TALVEZ"}
    with pytest.raises(ValueError, match="Rótulo inválido"):
        parsear_payload(json.dumps(payload))


def test_parsear_payload_aceita_rotulo_viavel():
    payload = {**PAYLOAD_VALIDO, "rotulo_viabilidade": "VIAVEL"}
    resultado = parsear_payload(json.dumps(payload))
    assert resultado["rotulo_viabilidade"] == "VIAVEL"


def test_parsear_payload_aceita_rotulo_nao_viavel():
    resultado = parsear_payload(json.dumps(PAYLOAD_VALIDO))
    assert resultado["rotulo_viabilidade"] == "NAO_VIAVEL"


def test_parsear_payload_aceita_contrato_real_do_simulador():
    raiz = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    caminho = os.path.join(
        raiz,
        "examples/agriculture_space",
        "exemplo_apollo17_dia20.json",
    )
    with open(caminho, encoding="utf-8") as arquivo:
        resultado = parsear_payload(arquivo.read())

    assert resultado["substrato"] == "APOLLO_17"
    assert resultado["dias_simulados"] == 20
    assert resultado["rotulo_viabilidade"] == "NAO_VIAVEL"


def test_parsear_payload_aceita_fase_sem_classificacao():
    from spacefarm_box import simular_desenvolvimento

    payload = simular_desenvolvimento(
        "LUA",
        "ARABIDOPSIS_THALIANA_COL0",
        "APOLLO_17",
        3,
    )
    resultado = parsear_payload(json.dumps(payload))

    assert resultado["dias_simulados"] == 3
    assert resultado["diametro_roseta_previsto_mm"] is None
    assert resultado["rotulo_viabilidade"] is None


@pytest.mark.parametrize("dias", [3.1, 3.9, "3.5"])
def test_parsear_payload_rejeita_dias_fracionarios(dias):
    payload = {**PAYLOAD_VALIDO, "dias_simulados": dias}
    with pytest.raises(ValueError, match="inteiro"):
        parsear_payload(json.dumps(payload))


def test_parsear_payload_rejeita_booleano_como_numero():
    payload = {**PAYLOAD_VALIDO, "probabilidade_viabilidade": True}
    with pytest.raises(ValueError, match="numérico"):
        parsear_payload(json.dumps(payload))


# ─── montar_insert ────────────────────────────────────────────────────────────

def test_montar_insert_retorna_tupla_sql_valores():
    sql, valores = montar_insert(PAYLOAD_VALIDO, "arquivo.json")
    assert isinstance(sql, str)
    assert isinstance(valores, tuple)


def test_montar_insert_sql_contem_insert_into_simulacao():
    sql, _ = montar_insert(PAYLOAD_VALIDO, "arquivo.json")
    assert "INSERT INTO" in sql.upper()
    assert "simulacao" in sql.lower()


def test_montar_insert_valores_tem_10_campos():
    _, valores = montar_insert(PAYLOAD_VALIDO, "arquivo.json")
    assert len(valores) == 10


def test_montar_insert_arquivo_s3_incluido_nos_valores():
    _, valores = montar_insert(PAYLOAD_VALIDO, "meu/arquivo.json")
    assert "meu/arquivo.json" in valores


# ─── inserir_simulacao ────────────────────────────────────────────────────────

def test_inserir_simulacao_retorna_inserted_em_sucesso():
    mock_conn, _ = _mock_conn_sucesso()
    resultado = inserir_simulacao(mock_conn, PAYLOAD_VALIDO, "arquivo.json")
    assert resultado == "inserted"


def test_inserir_simulacao_chama_commit_apos_execute():
    mock_conn, _ = _mock_conn_sucesso()
    inserir_simulacao(mock_conn, PAYLOAD_VALIDO, "arquivo.json")
    mock_conn.commit.assert_called_once()


def test_inserir_simulacao_retorna_duplicate_para_erro_1062():
    mock_conn, mock_cursor = _mock_conn_sucesso()
    mock_cursor.execute.side_effect = Exception(MYSQL_DUPLICATE_KEY, "Duplicate entry")
    resultado = inserir_simulacao(mock_conn, PAYLOAD_VALIDO, "arquivo.json")
    assert resultado == "duplicate"


def test_inserir_simulacao_chama_rollback_em_duplicate():
    mock_conn, mock_cursor = _mock_conn_sucesso()
    mock_cursor.execute.side_effect = Exception(MYSQL_DUPLICATE_KEY, "Duplicate entry")
    inserir_simulacao(mock_conn, PAYLOAD_VALIDO, "arquivo.json")
    mock_conn.rollback.assert_called_once()


def test_inserir_simulacao_propaga_excecao_nao_duplicate():
    mock_conn, mock_cursor = _mock_conn_sucesso()
    mock_cursor.execute.side_effect = Exception(9999, "Outro erro MySQL")
    with pytest.raises(Exception):
        inserir_simulacao(mock_conn, PAYLOAD_VALIDO, "arquivo.json")


# ─── conectar_rds ─────────────────────────────────────────────────────────────

def configurar_rds(monkeypatch):
    monkeypatch.setattr(cloud_module, "RDS_HOST", "rds.example")
    monkeypatch.setattr(cloud_module, "RDS_DB", "spacefarm")
    monkeypatch.setattr(cloud_module, "RDS_USER", "lambda")
    monkeypatch.setattr(cloud_module, "RDS_PASS", "segredo")
    monkeypatch.setattr(cloud_module, "RDS_PORT", 3306)


def test_conectar_rds_chama_pymysql_connect(monkeypatch):
    configurar_rds(monkeypatch)
    with patch("deliverables.cloud.lambda_function.pymysql") as mock_pymysql:
        mock_pymysql.cursors = MagicMock()
        conectar_rds()
        mock_pymysql.connect.assert_called_once()


def test_conectar_rds_usa_rds_host_do_ambiente(monkeypatch):
    configurar_rds(monkeypatch)
    with patch("deliverables.cloud.lambda_function.pymysql") as mock_pymysql:
        mock_pymysql.cursors = MagicMock()
        conectar_rds()
        kwargs = mock_pymysql.connect.call_args[1]
        assert kwargs["host"] == "rds.example"


def test_conectar_rds_usa_porta_3306_por_padrao(monkeypatch):
    configurar_rds(monkeypatch)
    with patch("deliverables.cloud.lambda_function.pymysql") as mock_pymysql:
        mock_pymysql.cursors = MagicMock()
        conectar_rds()
        kwargs = mock_pymysql.connect.call_args[1]
        assert kwargs["port"] == 3306


def test_conectar_rds_habilita_tls_quando_ca_configurada(monkeypatch):
    configurar_rds(monkeypatch)
    monkeypatch.setenv("RDS_SSL_CA", "/opt/certs/rds-ca.pem")
    with patch("deliverables.cloud.lambda_function.pymysql") as mock_pymysql:
        mock_pymysql.cursors = MagicMock()
        conectar_rds()
        kwargs = mock_pymysql.connect.call_args[1]
        assert kwargs["ssl"] == {"ca": "/opt/certs/rds-ca.pem"}


def test_conectar_rds_rejeita_credenciais_ausentes(monkeypatch):
    monkeypatch.setattr(cloud_module, "RDS_HOST", None)
    monkeypatch.setattr(cloud_module, "RDS_DB", None)
    monkeypatch.setattr(cloud_module, "RDS_USER", None)
    monkeypatch.setattr(cloud_module, "RDS_PASS", None)
    with pytest.raises(RuntimeError, match="obrigatórias ausentes"):
        conectar_rds()


# ─── handler ──────────────────────────────────────────────────────────────────

def test_handler_retorna_200_em_sucesso():
    with patch("deliverables.cloud.lambda_function.boto3") as mock_boto3, \
         patch("deliverables.cloud.lambda_function.conectar_rds") as mock_conectar:

        mock_boto3.client.return_value = _mock_s3_com_payload(PAYLOAD_VALIDO)
        mock_conn, _ = _mock_conn_sucesso()
        mock_conectar.return_value = mock_conn

        resp = handler(EVENTO_S3, None)
        assert resp["statusCode"] == 200


def test_handler_retorna_corpo_json_com_status_ok():
    with patch("deliverables.cloud.lambda_function.boto3") as mock_boto3, \
         patch("deliverables.cloud.lambda_function.conectar_rds") as mock_conectar:

        mock_boto3.client.return_value = _mock_s3_com_payload(PAYLOAD_VALIDO)
        mock_conn, _ = _mock_conn_sucesso()
        mock_conectar.return_value = mock_conn

        resp = handler(EVENTO_S3, None)
        corpo = json.loads(resp["body"])
        assert corpo["status"] == "ok"


def test_handler_aceita_fase_sem_diametro():
    from spacefarm_box import simular_desenvolvimento

    payload = simular_desenvolvimento(
        "LUA",
        "ARABIDOPSIS_THALIANA_COL0",
        "APOLLO_17",
        3,
    )
    with patch("deliverables.cloud.lambda_function.boto3") as mock_boto3, \
         patch("deliverables.cloud.lambda_function.conectar_rds") as mock_conectar:
        mock_boto3.client.return_value = _mock_s3_com_payload(payload)
        mock_conn, _ = _mock_conn_sucesso()
        mock_conectar.return_value = mock_conn

        resp = handler(EVENTO_S3, None)

    assert resp["statusCode"] == 200


def test_handler_chama_s3_get_object_com_bucket_e_key():
    with patch("deliverables.cloud.lambda_function.boto3") as mock_boto3, \
         patch("deliverables.cloud.lambda_function.conectar_rds") as mock_conectar:

        mock_s3 = _mock_s3_com_payload(PAYLOAD_VALIDO)
        mock_boto3.client.return_value = mock_s3
        mock_conn, _ = _mock_conn_sucesso()
        mock_conectar.return_value = mock_conn

        handler(EVENTO_S3, None)

        mock_s3.get_object.assert_called_once_with(
            Bucket="spacefarm-simulacoes",
            Key="resultados/apollo17_20260609.json",
        )


def test_handler_fecha_conexao_apos_insercao():
    with patch("deliverables.cloud.lambda_function.boto3") as mock_boto3, \
         patch("deliverables.cloud.lambda_function.conectar_rds") as mock_conectar:

        mock_boto3.client.return_value = _mock_s3_com_payload(PAYLOAD_VALIDO)
        mock_conn, _ = _mock_conn_sucesso()
        mock_conectar.return_value = mock_conn

        handler(EVENTO_S3, None)
        mock_conn.close.assert_called_once()


def test_handler_retorna_400_para_json_invalido():
    with patch("deliverables.cloud.lambda_function.boto3") as mock_boto3, \
         patch("deliverables.cloud.lambda_function.conectar_rds"):

        mock_s3 = MagicMock()
        mock_s3.get_object.return_value = {
            "Body": MagicMock(read=MagicMock(return_value=b"nao e json {{{"))
        }
        mock_boto3.client.return_value = mock_s3

        resp = handler(EVENTO_S3, None)
        assert resp["statusCode"] == 400


def test_handler_retorna_400_para_campo_ausente():
    payload_ruim = {k: v for k, v in PAYLOAD_VALIDO.items()
                    if k != "substrato"}
    with patch("deliverables.cloud.lambda_function.boto3") as mock_boto3, \
         patch("deliverables.cloud.lambda_function.conectar_rds"):

        mock_boto3.client.return_value = _mock_s3_com_payload(payload_ruim)

        resp = handler(EVENTO_S3, None)
        assert resp["statusCode"] == 400


def test_handler_retorna_200_para_arquivo_duplicado():
    with patch("deliverables.cloud.lambda_function.boto3") as mock_boto3, \
         patch("deliverables.cloud.lambda_function.conectar_rds") as mock_conectar:

        mock_boto3.client.return_value = _mock_s3_com_payload(PAYLOAD_VALIDO)
        mock_conn, mock_cursor = _mock_conn_sucesso()
        mock_cursor.execute.side_effect = Exception(MYSQL_DUPLICATE_KEY, "Duplicate")
        mock_conectar.return_value = mock_conn

        resp = handler(EVENTO_S3, None)
        assert resp["statusCode"] == 200
        corpo = json.loads(resp["body"])
        assert corpo["status"] == "skipped"


def test_handler_retorna_400_para_evento_s3_invalido():
    resp = handler({}, None)
    assert resp["statusCode"] == 400


def test_handler_retorna_400_para_extensao_nao_json():
    evento = {
        "Records": [{
            "s3": {
                "bucket": {"name": "spacefarm-simulacoes"},
                "object": {"key": "resultados/leitura.txt"},
            }
        }]
    }
    resp = handler(evento, None)
    assert resp["statusCode"] == 400


def test_handler_rejeita_objeto_acima_do_limite(monkeypatch):
    monkeypatch.setattr(cloud_module, "MAX_S3_OBJECT_BYTES", 4)
    with patch("deliverables.cloud.lambda_function.boto3") as mock_boto3:
        mock_s3 = MagicMock()
        mock_s3.get_object.return_value = {
            "ContentLength": 5,
            "Body": MagicMock(),
        }
        mock_boto3.client.return_value = mock_s3
        with pytest.raises(ValueError, match="excede"):
            handler(EVENTO_S3, None)


def test_handler_propaga_excecao_s3_inesperada():
    with patch("deliverables.cloud.lambda_function.boto3") as mock_boto3:
        mock_s3 = MagicMock()
        mock_s3.get_object.side_effect = Exception("S3 NoSuchKey")
        mock_boto3.client.return_value = mock_s3

        with pytest.raises(Exception, match="S3 NoSuchKey"):
            handler(EVENTO_S3, None)


def test_handler_fecha_conexao_mesmo_em_excecao_pos_insercao():
    """finally: conn.close() deve ser chamado mesmo se inserir_simulacao falhar."""
    with patch("deliverables.cloud.lambda_function.boto3") as mock_boto3, \
         patch("deliverables.cloud.lambda_function.conectar_rds") as mock_conectar, \
         patch("deliverables.cloud.lambda_function.inserir_simulacao") as mock_ins:

        mock_boto3.client.return_value = _mock_s3_com_payload(PAYLOAD_VALIDO)
        mock_conn = MagicMock()
        mock_conectar.return_value = mock_conn
        mock_ins.side_effect = Exception("Erro de banco inesperado")

        with pytest.raises(Exception):
            handler(EVENTO_S3, None)

        mock_conn.close.assert_called_once()
