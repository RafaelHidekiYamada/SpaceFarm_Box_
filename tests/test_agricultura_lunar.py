import json
from pathlib import Path

import pandas as pd
import pytest

from spacefarm_box import simular_desenvolvimento

RAIZ = Path(__file__).resolve().parent.parent
DADOS = RAIZ / "data" / "agricultura_espacial"
MODELO = RAIZ / "analytics/machine_learning" / "resultados_crescimento_lunar"


def test_integracao_preserva_dimensoes_e_quimica():
    crescimento = pd.read_csv(DADOS / "crescimento_arabidopsis_lunar.csv")
    composicao = pd.read_csv(DADOS / "composicao_substratos.csv").set_index(
        "substrato_id"
    )
    genes = pd.read_csv(DADOS / "genes_morfologia_estresse.csv")

    assert crescimento.shape == (256, 29)
    assert set(crescimento["dia_experimento"]) == set(range(4, 21)) - {13}
    assert composicao.loc["APOLLO_17", "tio2_pct"] == pytest.approx(5.09)
    assert genes["severe_log2fc"].notna().sum() == 1323


def test_simulacao_entrega_linha_do_tempo_pronta_para_frontend():
    resposta = simular_desenvolvimento(
        "LUA",
        "ARABIDOPSIS_THALIANA_COL0",
        "APOLLO_17",
        20,
    )

    assert len(resposta["desenvolvimento"]) == 21
    assert resposta["desenvolvimento"][3]["diametro_roseta_previsto_mm"] is None
    assert resposta["resultado_no_dia_solicitado"]["diametro_roseta_previsto_mm"] == (
        pytest.approx(7.24, abs=0.01)
    )
    assert resposta["resultado_no_dia_solicitado"]["rotulo_viabilidade"] == "NAO_VIAVEL"
    assert resposta["resultado_no_dia_solicitado"]["probabilidade_viabilidade"] == (
        pytest.approx(0.7727)
    )
    assert resposta["substrato"]["composicao_oxidos_pct"]["TiO2"] == pytest.approx(5.09)
    assert len(resposta["rastreabilidade_classificador"]["dataset_sha256"]) == 64


@pytest.mark.parametrize(
    ("corpo", "semente", "substrato", "dias"),
    [
        ("MARTE", "ARABIDOPSIS_THALIANA_COL0", "APOLLO_17", 10),
        ("LUA", "TRIGO", "APOLLO_17", 10),
        ("LUA", "ARABIDOPSIS_THALIANA_COL0", "DESCONHECIDO", 10),
        ("LUA", "ARABIDOPSIS_THALIANA_COL0", "APOLLO_17", 21),
    ],
)
def test_simulacao_rejeita_extrapolacao(corpo, semente, substrato, dias):
    with pytest.raises(ValueError):
        simular_desenvolvimento(corpo, semente, substrato, dias)


def test_metricas_do_modelo_superam_baseline_minimo():
    metadados = json.loads(
        (MODELO / "metadados_modelo_crescimento.json").read_text(encoding="utf-8")
    )
    metricas = metadados["metricas_validacao_externa"]

    assert metricas["r2"] >= 0.70
    assert metricas["mae_mm"] <= 2.0


def test_modelos_nao_usam_atributo_futuro_do_dia20():
    caminhos = [
        RAIZ / "analytics/machine_learning/resultados/metadados_modelo_ml.json",
        RAIZ / "analytics/neural_networks/resultados/metadados_modelo_mlp.json",
        MODELO / "metadados_modelo_crescimento.json",
    ]
    for caminho in caminhos:
        metadados = json.loads(caminho.read_text(encoding="utf-8"))
        assert "degs_sitio_dia20" not in metadados["features"]
