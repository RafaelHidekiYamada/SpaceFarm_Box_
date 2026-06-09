import hashlib
import json
from pathlib import Path

import pytest
import sklearn

RAIZ = Path(__file__).resolve().parent.parent


def hashes_sha256_compativeis(caminho):
    conteudo = caminho.read_bytes()
    hashes = {hashlib.sha256(conteudo).hexdigest()}
    if caminho.suffix.lower() == ".csv":
        conteudo_lf = conteudo.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
        conteudo_crlf = conteudo_lf.replace(b"\n", b"\r\n")
        hashes.add(hashlib.sha256(conteudo_lf).hexdigest())
        hashes.add(hashlib.sha256(conteudo_crlf).hexdigest())
    return hashes


@pytest.mark.parametrize(
    ("metadados_relativo", "pares"),
    [
        (
            "data/dataset_real_nasa_power.metadata.json",
            {"sha256": "data/dataset_real_nasa_power.csv"},
        ),
        (
            "data/dataset_simulacao_lunar.metadata.json",
            {"sha256": "data/dataset_simulacao_lunar.csv"},
        ),
        (
            "analytics/machine_learning/resultados/metadados_modelo_ml.json",
            {
                "dataset_sha256": (
                    "data/agricultura_espacial/crescimento_arabidopsis_lunar.csv"
                ),
                "modelo_sha256": (
                    "analytics/machine_learning/resultados/modelo_arvore_decisao_spacefarm_box.pkl"
                ),
                "scaler_sha256": "analytics/machine_learning/resultados/scaler_spacefarm_box.pkl",
            },
        ),
        (
            "analytics/neural_networks/resultados/metadados_modelo_mlp.json",
            {
                "dataset_sha256": (
                    "data/agricultura_espacial/crescimento_arabidopsis_lunar.csv"
                ),
                "modelo_sha256": "analytics/neural_networks/resultados/modelo_mlp_spacefarm_box.pkl",
                "scaler_sha256": "analytics/neural_networks/resultados/scaler_mlp_spacefarm_box.pkl",
            },
        ),
        (
            "analytics/machine_learning/resultados_crescimento_lunar/"
            "metadados_modelo_crescimento.json",
            {
                "dataset_sha256": (
                    "data/agricultura_espacial/crescimento_arabidopsis_lunar.csv"
                ),
                "modelo_sha256": (
                    "analytics/machine_learning/resultados_crescimento_lunar/"
                    "modelo_crescimento_lunar.pkl"
                ),
            },
        ),
    ],
)
def test_hashes_dos_artefatos_correspondem_aos_metadados(
    metadados_relativo,
    pares,
):
    metadados = json.loads((RAIZ / metadados_relativo).read_text(encoding="utf-8"))
    for chave, caminho_relativo in pares.items():
        assert metadados[chave] in hashes_sha256_compativeis(RAIZ / caminho_relativo)


@pytest.mark.parametrize(
    "metadados_relativo",
    [
        "analytics/machine_learning/resultados/metadados_modelo_ml.json",
        "analytics/neural_networks/resultados/metadados_modelo_mlp.json",
        (
            "analytics/machine_learning/resultados_crescimento_lunar/"
            "metadados_modelo_crescimento.json"
        ),
    ],
)
def test_artefatos_registram_versao_atual_do_sklearn(metadados_relativo):
    metadados = json.loads((RAIZ / metadados_relativo).read_text(encoding="utf-8"))
    assert metadados["versao_sklearn"] == sklearn.__version__
