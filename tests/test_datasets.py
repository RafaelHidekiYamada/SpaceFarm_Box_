import pandas as pd
import pytest


def test_transformar_resposta_nasa_descarta_sentinela(carregar_modulo):
    nasa = carregar_modulo("dados_nasa", "data/baixar_dataset_nasa.py")
    resposta = {
        "properties": {
            "parameter": {
                "T2M": {"20250101": 24, "20250102": -999},
                "RH2M": {"20250101": 55, "20250102": 60},
                "PS": {"20250101": 93.2, "20250102": 93.3},
                "PRECTOTCORR": {"20250101": 0, "20250102": 1},
            }
        }
    }

    df = nasa.transformar_resposta_nasa(resposta)
    assert len(df) == 1
    assert df.iloc[0]["pressao_hpa"] == pytest.approx(932)
    assert df.iloc[0]["risco_ambiental"] == "NORMAL"


def test_transformar_resposta_nasa_rejeita_schema_invalido(carregar_modulo):
    nasa = carregar_modulo("dados_nasa_invalido", "data/baixar_dataset_nasa.py")
    with pytest.raises(ValueError, match="séries esperadas"):
        nasa.transformar_resposta_nasa({})


def test_simulacao_lunar_e_reprodutivel(carregar_modulo):
    lunar = carregar_modulo("dados_lunares", "data/gerar_dataset_lunar.py")
    primeiro = lunar.gerar_dataset(total_dias=10, seed=7)
    segundo = lunar.gerar_dataset(total_dias=10, seed=7)

    pd.testing.assert_frame_equal(primeiro, segundo)
    assert set(primeiro["risco_codigo"]).issubset({0, 1, 2})

