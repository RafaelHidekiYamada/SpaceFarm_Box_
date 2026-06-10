import csv
import hashlib
import json
import math
import re
import shutil
import subprocess
from html.parser import HTMLParser
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
SIMULADOR = RAIZ / "apps/web_simulator"
ARQUIVOS_JAVASCRIPT = (
    "spacefarm-core.js",
    "spacefarm-3d.js",
    "script.js",
)


class ReferenciasHtml(HTMLParser):
    def __init__(self):
        super().__init__()
        self.caminhos = []

    def handle_starttag(self, tag, attrs):
        atributos = dict(attrs)
        if tag == "script" and atributos.get("src"):
            self.caminhos.append(atributos["src"])
        if tag == "link" and atributos.get("href"):
            self.caminhos.append(atributos["href"])
        if tag == "img" and atributos.get("src"):
            self.caminhos.append(atributos["src"])


def test_referencias_locais_do_simulador_existem():
    html = (SIMULADOR / "index.html").read_text(encoding="utf-8")
    referencias = ReferenciasHtml()
    referencias.feed(html)

    textos = [html]
    textos.extend(
        (SIMULADOR / nome).read_text(encoding="utf-8")
        for nome in ("style.css", *ARQUIVOS_JAVASCRIPT)
    )
    referencias.caminhos.extend(
        re.findall(r"""["'](assets/[^"')]+)""", "\n".join(textos))
    )

    ausentes = sorted(
        {
            caminho
            for caminho in referencias.caminhos
            if not caminho.startswith(("http://", "https://", "#"))
            and not (SIMULADOR / caminho.split("?", 1)[0]).is_file()
        }
    )
    assert ausentes == []


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js nao instalado")
@pytest.mark.parametrize("arquivo", ARQUIVOS_JAVASCRIPT)
def test_javascript_tem_sintaxe_valida(arquivo):
    resultado = subprocess.run(
        ["node", "--check", arquivo],
        cwd=SIMULADOR,
        capture_output=True,
        text=True,
        check=False,
    )
    assert resultado.returncode == 0, resultado.stderr


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js nao instalado")
def test_motor_de_decisao_aprova_cenarios_embutidos():
    comando = (
        "const core=require('./spacefarm-core.js');"
        "process.stdout.write(JSON.stringify(core.validateDecisionEngine()));"
    )
    resultado = subprocess.run(
        ["node", "-e", comando],
        cwd=SIMULADOR,
        capture_output=True,
        text=True,
        check=False,
    )
    assert resultado.returncode == 0, resultado.stderr
    validacao = json.loads(resultado.stdout)
    assert validacao["allPassed"] is True
    assert validacao["passed"] == validacao["total"] == 5


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js nao instalado")
def test_ponte_serial_separa_ack_de_telemetria():
    comando = (
        "const core=require('./spacefarm-core.js');"
        "const eventos=[];"
        "const bridge=new core.EspSerialBridge({"
        "onTelemetry:(p)=>eventos.push(['telemetria',p]),"
        "onCommandAck:(p)=>eventos.push(['ack',p])"
        "});"
        "bridge.consumeLine('{\"tipo\":\"ACK_COMANDO\",\"comando\":\"PULSO_BOMBA=12\"}');"
        "bridge.consumeLine('{\"temperatura\":24}');"
        "process.stdout.write(JSON.stringify(eventos));"
    )
    resultado = subprocess.run(
        ["node", "-e", comando],
        cwd=SIMULADOR,
        capture_output=True,
        text=True,
        check=False,
    )
    assert resultado.returncode == 0, resultado.stderr
    eventos = json.loads(resultado.stdout)
    assert [evento[0] for evento in eventos] == ["ack", "telemetria"]


def test_comandos_de_pulso_do_frontend_existem_no_firmware():
    core = (SIMULADOR / "spacefarm-core.js").read_text(encoding="utf-8")
    firmware = (
        RAIZ / "firmware/esp32/src/spacefarm_box_esp32.ino"
    ).read_text(encoding="utf-8")
    comandos = set(re.findall(r'hardwareCommand: "(PULSO_[A-Z]+)=\d+"', core))
    assert comandos == {"PULSO_BOMBA", "PULSO_LUZ", "PULSO_VENT"}
    for comando in comandos:
        assert f'comandoPulso(comando, "{comando}"' in firmware


def test_curva_apollo17_do_frontend_corresponde_ao_modelo():
    javascript = (SIMULADOR / "script.js").read_text(encoding="utf-8")
    bloco = javascript.split("const apollo17Protocol = {", 1)[1].split(
        "\n};",
        1,
    )[0]
    padrao = re.compile(
        r"\{ day: (?P<dia>\d+), phase: \"[^\"]+\", "
        r"predicted: (?P<previsto>null|[\d.]+), "
        r"observed: (?P<observado>null|[\d.]+), "
        r"min: (?P<minimo>null|[\d.]+), max: (?P<maximo>null|[\d.]+) \}"
    )
    curva_frontend = {int(item["dia"]): item for item in padrao.finditer(bloco)}

    caminho_curvas = (
        RAIZ
        / "analytics/machine_learning"
        / "resultados_crescimento_lunar"
        / "curvas_previstas_frontend.csv"
    )
    with caminho_curvas.open(encoding="utf-8", newline="") as stream:
        curva_modelo = {
            int(linha["dia_experimento"]): linha
            for linha in csv.DictReader(stream)
            if linha["substrato_id"] == "APOLLO_17"
        }

    assert set(curva_modelo) == set(range(4, 21))
    for dia, linha in curva_modelo.items():
        item = curva_frontend[dia]
        pares = {
            "previsto": "diametro_previsto_mm",
            "observado": "observado_media_mm",
            "minimo": "observado_min_mm",
            "maximo": "observado_max_mm",
        }
        for campo_frontend, campo_modelo in pares.items():
            valor_frontend = item[campo_frontend]
            valor_modelo = linha[campo_modelo]
            if valor_frontend == "null":
                assert valor_modelo == "" or math.isnan(float(valor_modelo))
            else:
                assert float(valor_frontend) == pytest.approx(
                    round(float(valor_modelo), 3),
                    abs=0.0005,
                )

    metadados = json.loads(
        (
            RAIZ
            / "analytics/machine_learning"
            / "resultados_crescimento_lunar"
            / "metadados_modelo_crescimento.json"
        ).read_text(encoding="utf-8")
    )
    metricas = metadados["metricas_validacao_externa"]
    for chave_js, chave_json in (
        ("r2", "r2"),
        ("mae", "mae_mm"),
        ("rmse", "rmse_mm"),
        ("within2mm", "erro_ate_2mm_pct"),
    ):
        correspondencia = re.search(rf"{chave_js}: ([\d.]+)", bloco)
        assert correspondencia is not None
        assert float(correspondencia.group(1)) == pytest.approx(metricas[chave_json])

    intervalo = metadados["intervalo_conformal"]
    assert float(
        re.search(r"conformal90Mm: ([\d.]+)", bloco).group(1)
    ) == pytest.approx(intervalo["erro_absoluto_mm"])
    assert float(
        re.search(r"conformalCoveragePct: ([\d.]+)", bloco).group(1)
    ) == pytest.approx(intervalo["cobertura_empirica_pct"])


def test_dataset_integrado_esta_disponivel_e_sincronizado():
    canonical = (
        RAIZ
        / "data/integrated_dataset"
        / "spacefarm_dataset_lunar_plant_integrado.json"
    )
    local = SIMULADOR / "data/spacefarm_dataset_lunar_plant_integrado.json"
    for nome in (
        "spacefarm_dataset_lunar_plant_integrado.csv",
        "spacefarm_dataset_lunar_plant_integrado.xlsx",
        "spacefarm_dataset_lunar_plant_integrado.json",
        "README_DATASET_SPACEFARM.txt",
    ):
        assert (RAIZ / "data/integrated_dataset" / nome).is_file()

    assert hashlib.sha256(canonical.read_bytes()).hexdigest() == hashlib.sha256(
        local.read_bytes()
    ).hexdigest()

    registros = json.loads(canonical.read_text(encoding="utf-8"))
    assert len(registros) == 126
    grupos = {}
    for registro in registros:
        grupos[registro["condition_group"]] = grupos.get(
            registro["condition_group"], 0
        ) + 1
    assert grupos == {
        "EARTH_CONTROL_1G": 42,
        "ISS_MICROGRAVITY_ARABIDOPSIS_REFERENCE": 42,
        "LUNAR_HABITAT_0_165G_INTEGRATED": 42,
    }


def test_simulador_expoe_variaveis_e_navegacao_do_dataset_integrado():
    html = (SIMULADOR / "index.html").read_text(encoding="utf-8")
    javascript = (SIMULADOR / "script.js").read_text(encoding="utf-8")
    core = (SIMULADOR / "spacefarm-core.js").read_text(encoding="utf-8")

    for aba in ("Dashboard", "Plantio", "Ambientes", "Mission Control", "Relatórios"):
        assert aba in html

    for identificador in (
        "externalRadiationValue",
        "internalDoseValue",
        "radiationTransmissionValue",
        "dustIndexValue",
        "waterTransportValue",
        "growthComparisonValue",
        "hudGrowth",
        "environmentEvidenceClass",
    ):
        assert f'id="{identificador}"' in html

    assert "INTEGRATED_DATASET_PATHS" in javascript
    assert "syncHabitatFromIntegratedDataset" in javascript
    for metrica in (
        "externalRadiationMsvDay",
        "internalDoseMsvDay",
        "radiationTransmissionPct",
        "oxygenPct",
        "dustIndex",
        "waterTransportIndex",
        "nutrientTransportIndex",
        "growthVsPredictedPct",
    ):
        assert metrica in core
