import json
import re
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent


def test_referencia_cientifica_principal_esta_correta():
    descricao = (RAIZ / "docs/descricao_projeto.txt").read_text(encoding="utf-8")
    assert "Communications Biology" in descricao
    assert "10.1038/s42003-022-03334-8" in descricao
    assert "10.1038/s41467-022-33241-3" not in descricao


def test_tabela_discreta_usa_variavel_quantitativa():
    tabela = pd.read_csv(
        RAIZ / "analytics/statistics" / "resultados" / "tabela_frequencia_discreta_risco.csv"
    )
    assert tabela["risco_codigo"].tolist() == [0, 1, 2]
    assert tabela["risco_ambiental"].tolist() == ["NORMAL", "ATENCAO", "CRITICO"]
    assert tabela["frequencia_absoluta"].sum() == 365


def test_notebooks_obrigatorios_sao_validos_e_substantivos():
    caminhos = [
        RAIZ / "analytics/machine_learning" / "spacefarm_machine_learning.ipynb",
        RAIZ / "analytics/neural_networks" / "spacefarm_redes_neurais.ipynb",
    ]
    for caminho in caminhos:
        notebook = json.loads(caminho.read_text(encoding="utf-8"))
        assert notebook["nbformat"] == 4
        assert len(notebook["cells"]) >= 8
        codigo = "\n".join(
            "".join(celula["source"])
            for celula in notebook["cells"]
            if celula["cell_type"] == "code"
        )
        assert "carregar_dataset" in codigo
        assert "validar_lopo" in codigo


def test_pdfs_obrigatorios_foram_gerados():
    caminhos = [
        "apps/cli/RELATORIO_PYTHON.pdf",
        "analytics/statistics/resultados/relatorio_estatistico_spacefarm_box.pdf",
        "security/RELATORIO_COGNITIVE_SECURITY.pdf",
        "deliverables/oracle/RELATORIO_COGNITIVE_DATA_SCIENCE.pdf",
        "deliverables/pitch/SLIDES_SPACEFARM_BOX.pdf",
        "docs/RELATORIO_AUDITORIA_GLOBAL_SOLUTION.pdf",
    ]
    for caminho_relativo in caminhos:
        caminho = RAIZ / caminho_relativo
        assert caminho.stat().st_size > 10_000
        assert caminho.read_bytes().startswith(b"%PDF")


def test_schema_oracle_atende_minimos_da_disciplina():
    sql = (RAIZ / "deliverables/oracle" / "spacefarm_schema.sql").read_text(encoding="utf-8")
    assert len(re.findall(r"\bCREATE TABLE\b", sql, flags=re.I)) == 5
    assert len(re.findall(r"\bPRIMARY KEY\b", sql, flags=re.I)) >= 5
    assert len(re.findall(r"\bFOREIGN KEY\b", sql, flags=re.I)) >= 4
    for tabela in ("SUBSTRATO", "PLANTA", "EXPERIMENTO", "MEDICAO", "PREDICAO_ML"):
        assert len(
            re.findall(rf"\bINSERT INTO {tabela}\b", sql, flags=re.I)
        ) >= 5
    assert "diametro_roseta_mm" in sql
    assert "massa_fresca_mg" not in sql


def test_quimica_do_oracle_corresponde_ao_dataset_canonico():
    sql = (RAIZ / "deliverables/oracle/spacefarm_schema.sql").read_text(encoding="utf-8")
    composicao = pd.read_csv(
        RAIZ / "data/agricultura_espacial/composicao_substratos.csv"
    ).set_index("substrato_id")
    ids = {1: "APOLLO_11", 2: "APOLLO_12", 3: "APOLLO_17", 4: "JSC1A"}

    for identificador, substrato in ids.items():
        correspondencia = re.search(
            rf"INSERT INTO SUBSTRATO VALUES \({identificador},.*?, "
            rf"'(?:LUNAR_REAL|SIMULANTE)', ([\d.]+), ([\d.]+)\);",
            sql,
        )
        assert correspondencia is not None
        feo, sio2 = map(float, correspondencia.groups())
        assert feo == composicao.loc[substrato, "feo_pct"]
        assert sio2 == composicao.loc[substrato, "sio2_pct"]


def test_cloud_documenta_evidencias_de_producao_pendentes():
    readme = (RAIZ / "deliverables/cloud" / "README.md").read_text(encoding="utf-8")
    for evidencia in ("S3", "Lambda", "CloudWatch", "RDS", "MySQL Workbench"):
        assert evidencia in readme
