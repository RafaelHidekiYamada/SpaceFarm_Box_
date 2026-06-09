import io
import json
from decimal import Decimal

import pytest


@pytest.fixture
def cloud(carregar_modulo):
    return carregar_modulo("lambda_spacefarm_box", "infrastructure/cloud_telemetry/lambda_function.py")


def test_validar_leitura_normaliza_e_recalcula_risco(cloud):
    leitura = cloud.validar_leitura(
        {
            "modo": "estufa_lunar",
            "temperatura": 36,
            "umidade_ar": 55,
            "umidade_solo": 50,
            "pressao": 1013,
        }
    )
    assert leitura["modo"] == "ESTUFA_LUNAR"
    assert leitura["temperatura"] == Decimal("36.00")
    assert leitura["risco"] == "CRITICO"


def test_validar_leitura_rejeita_risco_adulterado(cloud):
    with pytest.raises(ValueError, match="difere do calculado"):
        cloud.validar_leitura(
            {
                "modo": "ESTUFA_LUNAR",
                "temperatura": 36,
                "umidade_ar": 55,
                "umidade_solo": 50,
                "pressao": 1013,
                "risco": "NORMAL",
            }
        )


def test_normalizar_dados_aplica_limites(cloud, monkeypatch):
    monkeypatch.setattr(cloud, "MAX_LEITURAS_POR_ARQUIVO", 1)
    with pytest.raises(ValueError, match="excede"):
        cloud.normalizar_dados([{}, {}])


def test_evento_sem_records_nao_abre_conexao(cloud, monkeypatch):
    monkeypatch.setattr(
        cloud,
        "conectar_banco",
        lambda: pytest.fail("não deveria conectar ao banco"),
    )
    resposta = cloud.lambda_handler({}, None)
    assert resposta["statusCode"] == 200


def test_fluxo_s3_insere_leitura_validada(cloud, monkeypatch):
    class Cursor:
        rowcount = 0

        def __init__(self):
            self.parametros = []

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def execute(self, sql, parametros):
            self.parametros.append(parametros)
            self.rowcount = 1

    class Conexao:
        def __init__(self):
            self.cursor_instancia = Cursor()
            self.commits = 0
            self.rollbacks = 0
            self.fechada = False

        def cursor(self):
            return self.cursor_instancia

        def commit(self):
            self.commits += 1

        def rollback(self):
            self.rollbacks += 1

        def close(self):
            self.fechada = True

    class S3:
        def get_object(self, **kwargs):
            conteudo = json.dumps(
                {
                    "modo": "ESTUFA_LUNAR",
                    "temperatura": 24,
                    "umidade_ar": 55,
                    "umidade_solo": 50,
                    "pressao": 1013,
                    "risco": "NORMAL",
                }
            ).encode()
            return {"ContentLength": len(conteudo), "Body": io.BytesIO(conteudo)}

    conexao = Conexao()
    monkeypatch.setattr(cloud, "_s3_client", S3())
    monkeypatch.setattr(cloud, "conectar_banco", lambda: conexao)
    evento = {
        "Records": [
            {
                "eventSource": "aws:s3",
                "s3": {
                    "bucket": {"name": "spacefarm_box"},
                    "object": {"key": "entrada%2Fleituras.json", "eTag": "abc"},
                },
            }
        ]
    }

    resposta = cloud.lambda_handler(evento, None)
    corpo = json.loads(resposta["body"])
    assert corpo["registros_inseridos"] == 1
    assert conexao.commits == 1
    assert conexao.rollbacks == 0
    assert conexao.fechada is True
    assert conexao.cursor_instancia.parametros[0][4] == "ESTUFA_LUNAR"
