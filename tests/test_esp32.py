import importlib.util
import json
import re
from pathlib import Path

import pandas as pd
import pytest

RAIZ = Path(__file__).resolve().parent.parent
PASTA_ESP32 = RAIZ / "firmware/esp32"


def carregar_validador():
    caminho = PASTA_ESP32 / "validar_diagrama.py"
    spec = importlib.util.spec_from_file_location("validar_diagrama_esp32", caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def test_diagrama_esp32_corresponde_ao_firmware():
    resultado = carregar_validador().validar()

    assert resultado["componentes"] == 23
    assert resultado["conexoes"] == 53
    assert resultado["pinos_controlados_validados"] == 15
    assert resultado["conexoes_de_pinos_validadas"] == 17


def test_workspace_esp32_aponta_para_projeto_platformio():
    workspace = json.loads(
        (RAIZ / "SpaceFarm_Box_ESP32.code-workspace").read_text(encoding="utf-8")
    )

    assert workspace["folders"] == [{"name": "SpaceFarm Box ESP32", "path": "firmware/esp32"}]
    assert (PASTA_ESP32 / "platformio.ini").is_file()
    assert (PASTA_ESP32 / "src" / "spacefarm_box_esp32.ino").is_file()


def test_curvas_embarcadas_correspondem_ao_modelo():
    firmware = (PASTA_ESP32 / "src/spacefarm_box_esp32.ino").read_text(
        encoding="utf-8"
    )
    bloco = firmware.split("const float CURVAS_DIAMETRO_MM[4][17] = {", 1)[1].split(
        "};",
        1,
    )[0]
    numeros = [
        float(valor)
        for valor in re.findall(r"(?<![A-Za-z_])\d+\.\d+", bloco)
    ]
    curvas_firmware = [
        numeros[indice : indice + 17]
        for indice in range(0, len(numeros), 17)
    ]
    curvas_modelo = pd.read_csv(
        RAIZ
        / "analytics/machine_learning/resultados_crescimento_lunar"
        / "curvas_previstas_frontend.csv"
    )

    for indice, substrato in enumerate(
        ["JSC1A", "APOLLO_11", "APOLLO_12", "APOLLO_17"]
    ):
        esperada = curvas_modelo.loc[
            curvas_modelo["substrato_id"].eq(substrato),
            "diametro_previsto_mm",
        ].tolist()
        assert curvas_firmware[indice] == pytest.approx(esperada, abs=0.0005)
