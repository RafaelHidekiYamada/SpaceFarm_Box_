"""Contrato de simulacao do desenvolvimento vegetal para o frontend."""

import hashlib
import json
from functools import lru_cache
from pathlib import Path

import joblib
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
DADOS = RAIZ / "data" / "agricultura_espacial"
RESULTADOS = RAIZ / "analytics/machine_learning" / "resultados_crescimento_lunar"
RESULTADOS_CLASSIFICACAO = RAIZ / "analytics/machine_learning" / "resultados"
SEMENTE_SUPORTADA = "ARABIDOPSIS_THALIANA_COL0"
SUBSTRATOS_SUPORTADOS = {"JSC1A", "APOLLO_11", "APOLLO_12", "APOLLO_17"}
NOMES_OXIDOS = {
    "sio2_pct": "SiO2",
    "tio2_pct": "TiO2",
    "al2o3_pct": "Al2O3",
    "cr2o3_pct": "Cr2O3",
    "feo_pct": "FeO",
    "mno_pct": "MnO",
    "mgo_pct": "MgO",
    "cao_pct": "CaO",
    "na2o_pct": "Na2O",
    "k2o_pct": "K2O",
    "p2o5_pct": "P2O5",
}


@lru_cache(maxsize=1)
def obter_catalogo():
    return json.loads((DADOS / "catalogo_frontend.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _carregar_curvas():
    return pd.read_csv(RESULTADOS / "curvas_previstas_frontend.csv")


@lru_cache(maxsize=1)
def _carregar_perfis():
    return pd.read_csv(DADOS / "perfis_substratos.csv").set_index("substrato_id")


@lru_cache(maxsize=1)
def _carregar_composicao():
    return pd.read_csv(DADOS / "composicao_substratos.csv").set_index("substrato_id")


def _hashes_csv_compativeis(caminho):
    conteudo = caminho.read_bytes()
    conteudo_lf = conteudo.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    return {
        hashlib.sha256(conteudo).hexdigest(),
        hashlib.sha256(conteudo_lf).hexdigest(),
        hashlib.sha256(conteudo_lf.replace(b"\n", b"\r\n")).hexdigest(),
    }


@lru_cache(maxsize=1)
def _carregar_classificador():
    metadados = json.loads(
        (RESULTADOS_CLASSIFICACAO / "metadados_modelo_ml.json").read_text(
            encoding="utf-8"
        )
    )
    caminho_modelo = RESULTADOS_CLASSIFICACAO / "modelo_arvore_decisao_spacefarm_box.pkl"
    caminho_scaler = RESULTADOS_CLASSIFICACAO / "scaler_spacefarm_box.pkl"
    caminho_dataset = DADOS / "crescimento_arabidopsis_lunar.csv"

    if hashlib.sha256(caminho_modelo.read_bytes()).hexdigest() != metadados["modelo_sha256"]:
        raise RuntimeError("Hash do classificador de viabilidade nao corresponde aos metadados.")
    if hashlib.sha256(caminho_scaler.read_bytes()).hexdigest() != metadados["scaler_sha256"]:
        raise RuntimeError("Hash do scaler de viabilidade nao corresponde aos metadados.")
    if metadados["dataset_sha256"] not in _hashes_csv_compativeis(caminho_dataset):
        raise RuntimeError("Dataset do classificador nao corresponde aos metadados.")

    dataset = pd.read_csv(caminho_dataset)
    medianas = {
        coluna: float(dataset[coluna].median())
        for coluna in metadados["features"]
        if dataset[coluna].isna().any()
    }
    return {
        "modelo": joblib.load(caminho_modelo),
        "scaler": joblib.load(caminho_scaler),
        "metadados": metadados,
        "medianas": medianas,
    }


def _classificar_viabilidade(dia, perfil, composicao):
    if dia < 4:
        return {
            "rotulo_viabilidade": None,
            "probabilidade_viabilidade": None,
            "origem_classificacao": "FORA_DA_JANELA_QUANTITATIVA",
        }

    classificador = _carregar_classificador()
    metadados = classificador["metadados"]
    valores = {
        "dia_experimento": dia,
        "maturidade_ordem": int(perfil["maturidade_ordem"]),
        "hidrofobico_inicial": int(bool(perfil["hidrofobico_inicial"])),
        **{coluna: composicao[coluna] for coluna in NOMES_OXIDOS},
    }
    for coluna, mediana in classificador["medianas"].items():
        if pd.isna(valores[coluna]):
            valores[coluna] = mediana

    entrada = pd.DataFrame(
        [[valores[coluna] for coluna in metadados["features"]]],
        columns=metadados["features"],
    )
    entrada_normalizada = classificador["scaler"].transform(entrada)
    classe = int(classificador["modelo"].predict(entrada_normalizada)[0])
    probabilidades = classificador["modelo"].predict_proba(entrada_normalizada)[0]
    indice_classe = list(classificador["modelo"].classes_).index(classe)
    return {
        "rotulo_viabilidade": metadados["classes"][str(classe)],
        "probabilidade_viabilidade": round(float(probabilidades[indice_classe]), 4),
        "origem_classificacao": "DECISION_TREE_LOPO",
    }


def _fase(dia):
    if dia == 0:
        return "PLANTIO"
    if dia == 1:
        return "IMBIBICAO"
    if dia <= 3:
        return "GERMINACAO"
    if dia <= 7:
        return "ESTABELECIMENTO_DA_PLANTULA"
    if dia <= 14:
        return "EXPANSAO_FOLIAR"
    return "ROSETA_E_RESPOSTA_A_ESTRESSE"


def _valor_ou_none(valor):
    return None if pd.isna(valor) else round(float(valor), 4)


def simular_desenvolvimento(
    corpo_celeste,
    semente,
    substrato,
    dias,
):
    corpo_celeste = str(corpo_celeste).strip().upper()
    semente = str(semente).strip().upper()
    substrato = str(substrato).strip().upper()
    if corpo_celeste != "LUA":
        raise ValueError("Somente LUA possui modelo validado nos datasets fornecidos.")
    if semente != SEMENTE_SUPORTADA:
        raise ValueError("Somente ARABIDOPSIS_THALIANA_COL0 possui dados de crescimento.")
    if substrato not in SUBSTRATOS_SUPORTADOS:
        raise ValueError("Substrato invalido: " + substrato)
    if isinstance(dias, bool) or not isinstance(dias, int) or not 0 <= dias <= 20:
        raise ValueError("dias deve ser um inteiro entre 0 e 20.")

    curvas = _carregar_curvas()
    perfil = _carregar_perfis().loc[substrato]
    composicao = _carregar_composicao().loc[substrato]
    curva = curvas[curvas["substrato_id"].eq(substrato)].set_index("dia_experimento")
    controle = curvas[curvas["substrato_id"].eq("JSC1A")].set_index("dia_experimento")
    linha_tempo = []

    for dia in range(dias + 1):
        classificacao = _classificar_viabilidade(dia, perfil, composicao)
        registro = {
            "dia": dia,
            "fase": _fase(dia),
            "diametro_roseta_previsto_mm": None,
            "intervalo_observado_mm": None,
            "crescimento_relativo_controle_pct": None,
            "origem": "FASE_BIOLOGICA_DO_PROTOCOLO",
            **classificacao,
        }
        if dia >= 4:
            previsao = max(0.0, float(curva.loc[dia, "diametro_previsto_mm"]))
            previsao_controle = float(controle.loc[dia, "diametro_previsto_mm"])
            minimo = curva.loc[dia, "observado_min_mm"]
            maximo = curva.loc[dia, "observado_max_mm"]
            registro.update(
                {
                    "diametro_roseta_previsto_mm": round(previsao, 3),
                    "intervalo_observado_mm": (
                        None
                        if pd.isna(minimo) or pd.isna(maximo)
                        else [round(float(minimo), 3), round(float(maximo), 3)]
                    ),
                    "crescimento_relativo_controle_pct": round(
                        100 * previsao / previsao_controle,
                        2,
                    ),
                    "origem": "MODELO_VALIDADO_POR_PLACA",
                }
            )
        linha_tempo.append(registro)

    catalogo = obter_catalogo()
    lua = next(item for item in catalogo["corpos_celestes"] if item["id"] == "LUA")
    oxidos = {
        NOMES_OXIDOS[coluna]: _valor_ou_none(valor)
        for coluna, valor in composicao.items()
    }
    return {
        "versao_contrato": "1.0.0",
        "solicitacao": {
            "corpo_celeste": corpo_celeste,
            "semente": semente,
            "substrato": substrato,
            "dias": dias,
        },
        "resultado_no_dia_solicitado": linha_tempo[-1],
        "desenvolvimento": linha_tempo,
        "substrato": {
            "nome": perfil["nome"],
            "amostra": perfil["amostra"],
            "maturidade": perfil["maturidade"],
            "composicao_oxidos_pct": oxidos,
            "degs_sitio_dia20": int(perfil["degs_sitio_dia20"]),
            "indice_estresse_dia20_0_100": round(
                float(perfil["indice_estresse_integrado_0_100"]),
                2,
            ),
        },
        "ambiente": {
            "externo_referencia": lua,
            "habitat_esp_simulado": catalogo["habitat_esp_simulado"],
        },
        "qualidade_modelo": json.loads(
            (RESULTADOS / "metadados_modelo_crescimento.json").read_text(
                encoding="utf-8"
            )
        )["metricas_validacao_externa"],
        "rastreabilidade_classificador": {
            "modelo": _carregar_classificador()["metadados"]["modelo"],
            "dataset_sha256": _carregar_classificador()["metadados"]["dataset_sha256"],
            "modelo_sha256": _carregar_classificador()["metadados"]["modelo_sha256"],
            "f1_macro_lopo": _carregar_classificador()["metadados"]["metricas_lopo"][
                "f1_macro"
            ],
        },
        "limitacoes": [
            "Valido apenas para Arabidopsis thaliana Col-0 e dias 0 a 20.",
            "Diametros quantitativos existem somente do dia 4 ao dia 20.",
            "O cultivo original ocorreu na Terra em habitat controlado.",
            "Condicoes lunares externas nao substituem as leituras internas da box ESP.",
        ],
    }
