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
    tabelas = (
        "TB_CORPO_CELESTE",
        "TB_HABITAT",
        "TB_SEMENTE",
        "TB_SUBSTRATO",
        "TB_CULTIVO",
        "TB_SENSOR",
        "TB_LEITURA_SENSOR",
        "TB_MODELO_IA",
        "TB_PREDICAO_RISCO",
        "TB_ALERTA",
    )
    assert len(re.findall(r"\bCREATE TABLE\b", sql, flags=re.I)) == len(tabelas)
    assert len(re.findall(r"\bPRIMARY KEY\b", sql, flags=re.I)) >= len(tabelas)
    assert len(re.findall(r"\bFOREIGN KEY\b", sql, flags=re.I)) >= 9
    for tabela in tabelas:
        assert len(
            re.findall(rf"\bINSERT INTO {tabela}\b", sql, flags=re.I)
        ) >= 5
    for campo in (
        "GRAVIDADE_RELATIVA",
        "PRESSAO_ALVO_KPA",
        "RADIACAO_CATEGORIA",
        "CRESCIMENTO_PCT",
        "RISCO_PREVISTO",
    ):
        assert campo in sql


def test_oracle_representa_cenario_lunar_e_arabidopsis():
    sql = (RAIZ / "deliverables/oracle/spacefarm_schema.sql").read_text(encoding="utf-8")
    assert re.search(
        r"INSERT INTO TB_CORPO_CELESTE VALUES\s*"
        r"\(1, 'Lua', 'LUA', 0\.16, -150, 110, 'ALTA'",
        sql,
        flags=re.I,
    )
    assert "'Arabidopsis lunar', 'Arabidopsis thaliana'" in sql
    assert "'Regolito lunar tratado', 'REGOLITO_TRATADO'" in sql
    assert "'NORMAL', 'ATENCAO', 'CRITICO'" in sql


def test_cloud_documenta_evidencias_de_producao_pendentes():
    readme = (RAIZ / "deliverables/cloud" / "README.md").read_text(encoding="utf-8")
    for evidencia in ("S3", "Lambda", "CloudWatch", "RDS", "MySQL Workbench"):
        assert evidencia in readme
