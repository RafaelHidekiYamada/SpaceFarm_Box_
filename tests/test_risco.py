import pytest

from spacefarm_box.risco import (
    classificar_pressao,
    classificar_risco_estufa,
    classificar_risco_terrestre,
    classificar_temperatura,
    classificar_umidade_ar,
    classificar_umidade_solo,
    maior_risco,
    normalizar_leitura,
)


@pytest.mark.parametrize(
    ("valor", "esperado"),
    [(14.99, "CRITICO"), (15, "ATENCAO"), (18, "NORMAL"), (28, "NORMAL"), (34, "ATENCAO"), (34.01, "CRITICO")],
)
def test_limites_temperatura(valor, esperado):
    assert classificar_temperatura(valor) == esperado


@pytest.mark.parametrize(
    ("funcao", "normal", "atencao", "critico"),
    [
        (classificar_umidade_ar, 55, 75, 90),
        (classificar_umidade_solo, 55, 75, 90),
        (classificar_pressao, 1000, 925, 850),
    ],
)
def test_classificadores_por_variavel(funcao, normal, atencao, critico):
    assert funcao(normal) == "NORMAL"
    assert funcao(atencao) == "ATENCAO"
    assert funcao(critico) == "CRITICO"


def test_duas_variaveis_em_atencao_resultam_em_critico():
    assert classificar_risco_estufa(30, 75, 55, 1000) == "CRITICO"


def test_guardrail_terrestre_prioriza_condicao_critica():
    assert classificar_risco_terrestre(36, 55, 930, 0) == "CRITICO"
    assert maior_risco("NORMAL", "CRITICO") == "CRITICO"


def test_normalizar_leitura_recalcula_risco():
    leitura = normalizar_leitura(
        {
            "id": "7",
            "modo": "estufa_lunar",
            "temperatura": "36",
            "umidade_ar": 55,
            "umidade_solo": 50,
            "pressao": 1013,
        },
        exigir_id=True,
    )
    assert leitura["id"] == 7
    assert leitura["modo"] == "ESTUFA_LUNAR"
    assert leitura["risco"] == "CRITICO"


def test_normalizar_leitura_rejeita_valor_fora_da_faixa():
    with pytest.raises(ValueError, match="umidade_ar"):
        normalizar_leitura(
            {
                "modo": "ESTUFA_LUNAR",
                "temperatura": 24,
                "umidade_ar": 101,
                "umidade_solo": 50,
                "pressao": 1013,
            }
        )


@pytest.mark.parametrize(
    "campo",
    ["temperatura", "umidade_ar", "umidade_solo", "pressao"],
)
def test_normalizar_leitura_rejeita_booleano_como_medicao(campo):
    leitura = {
        "modo": "ESTUFA_LUNAR",
        "temperatura": 24,
        "umidade_ar": 55,
        "umidade_solo": 50,
        "pressao": 1013,
    }
    leitura[campo] = True
    with pytest.raises(ValueError, match=campo):
        normalizar_leitura(leitura)


def test_normalizar_leitura_rejeita_risco_adulterado():
    with pytest.raises(ValueError, match="difere do calculado"):
        normalizar_leitura(
            {
                "modo": "ESTUFA_LUNAR",
                "temperatura": 36,
                "umidade_ar": 55,
                "umidade_solo": 50,
                "pressao": 1013,
                "risco": "NORMAL",
            }
        )
