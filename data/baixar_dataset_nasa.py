import hashlib
import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode

import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

import spacefarm_box as nucleo

# ============================================================
# SpaceFarm Box - Dataset Real NASA POWER
# Baixa dados meteorológicos reais para análise estatística,
# Machine Learning e Redes Neurais.
# ============================================================

# Pasta onde o CSV será salvo
PASTA_ATUAL = Path(__file__).resolve().parent
ARQUIVO_SAIDA = PASTA_ATUAL / "dataset_real_nasa_power.csv"
ARQUIVO_METADADOS = PASTA_ATUAL / "dataset_real_nasa_power.metadata.json"

# Coordenadas aproximadas de Guarulhos/SP
LATITUDE = -23.4538
LONGITUDE = -46.5333

# Período da análise
DATA_INICIO = "20250101"
DATA_FIM = "20251231"

# Variáveis da NASA POWER:
# T2M = Temperatura a 2 metros
# RH2M = Umidade relativa a 2 metros
# PS = Pressão atmosférica na superfície
# PRECTOTCORR = Precipitação corrigida
PARAMETROS = "T2M,RH2M,PS,PRECTOTCORR"

URL_BASE = "https://power.larc.nasa.gov/api/temporal/daily/point"
PARAMETROS_API = {
    "parameters": PARAMETROS,
    "community": "AG",
    "longitude": LONGITUDE,
    "latitude": LATITUDE,
    "start": DATA_INICIO,
    "end": DATA_FIM,
    "format": "JSON",
}
URL = f"{URL_BASE}?{urlencode(PARAMETROS_API)}"


def classificar_temperatura(temperatura):
    return nucleo.classificar_temperatura(temperatura)


def classificar_umidade_ar(umidade_ar):
    """
    Regra ajustada para dataset real terrestre.
    Em regiões úmidas como Guarulhos, valores até 80% ainda podem ser considerados normais.
    """
    return nucleo.classificar_umidade_ar_terrestre(umidade_ar)

def classificar_pressao(pressao_hpa):
    """
    Regra ajustada para Guarulhos/SP.
    Como a cidade está acima do nível do mar, a pressão normal fica abaixo de 1013 hPa.
    """
    return nucleo.classificar_pressao_terrestre(pressao_hpa)


def classificar_precipitacao(precipitacao):
    """
    Regra auxiliar para chuva.
    A precipitação não estava no ESP32, mas ajuda a enriquecer
    a análise ambiental com dado real.
    """
    return nucleo.classificar_precipitacao(precipitacao)


def classificar_risco_final(temperatura, umidade_ar, pressao_hpa, precipitacao):
    """
    Regra final ajustada para o dataset real.

    NORMAL:
    - Todas as variáveis estão dentro da faixa normal.

    ATENCAO:
    - Uma ou duas variáveis estão em atenção.

    CRITICO:
    - Existe pelo menos uma variável crítica;
    - Ou três ou mais variáveis estão em atenção.
    """
    return nucleo.classificar_risco_terrestre(
        temperatura,
        umidade_ar,
        pressao_hpa,
        precipitacao,
    )


def criar_sessao_http():
    """Cria um cliente HTTP com retentativas para falhas transitórias."""
    retry = Retry(
        total=4,
        backoff_factor=0.8,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=("GET",),
        raise_on_status=False,
    )
    sessao = requests.Session()
    sessao.headers["User-Agent"] = "SpaceFarm-Box/1.0"
    sessao.mount("https://", HTTPAdapter(max_retries=retry))
    return sessao


def transformar_resposta_nasa(dados_json):
    """Converte e valida a estrutura retornada pela NASA POWER."""
    try:
        parametros = dados_json["properties"]["parameter"]
        series = {
            "temperatura": parametros["T2M"],
            "umidade": parametros["RH2M"],
            "pressao": parametros["PS"],
            "precipitacao": parametros["PRECTOTCORR"],
        }
    except (KeyError, TypeError) as erro:
        raise ValueError("Resposta da NASA POWER sem as séries esperadas.") from erro

    if not all(isinstance(serie, dict) for serie in series.values()):
        raise ValueError("Séries da NASA POWER estão em formato inválido.")

    datas_comuns = set.intersection(*(set(serie) for serie in series.values()))
    if not datas_comuns:
        raise ValueError("A resposta da NASA POWER não contém datas em comum.")

    linhas = []
    for data in sorted(datas_comuns):
        try:
            temp = float(series["temperatura"][data])
            umi = float(series["umidade"][data])
            ps_kpa = float(series["pressao"][data])
            chuva = float(series["precipitacao"][data])
        except (TypeError, ValueError):
            continue

        if any(valor <= -999 for valor in (temp, umi, ps_kpa, chuva)):
            continue

        pressao_hpa = ps_kpa * 10
        risco = classificar_risco_final(temp, umi, pressao_hpa, chuva)

        linhas.append(
            {
                "data": data,
                "temperatura": temp,
                "umidade_ar": umi,
                "pressao_kpa": ps_kpa,
                "pressao_hpa": pressao_hpa,
                "precipitacao": chuva,
                "risco_ambiental": risco,
                "risco_codigo": {"NORMAL": 0, "ATENCAO": 1, "CRITICO": 2}[risco],
            }
        )

    if not linhas:
        raise ValueError("Nenhuma observação válida foi encontrada na resposta.")

    df = pd.DataFrame(linhas)
    df["data"] = pd.to_datetime(df["data"], format="%Y%m%d", errors="raise")
    df["ano"] = df["data"].dt.year
    df["mes"] = df["data"].dt.month
    df["dia"] = df["data"].dt.day

    return df[
        [
            "data",
            "ano",
            "mes",
            "dia",
            "temperatura",
            "umidade_ar",
            "pressao_kpa",
            "pressao_hpa",
            "precipitacao",
            "risco_ambiental",
            "risco_codigo",
        ]
    ].sort_values("data", ignore_index=True)


def baixar_dados_nasa(sessao=None):
    print("Baixando dados reais da NASA POWER...")
    print(f"URL usada: {URL}")

    cliente = sessao or criar_sessao_http()
    resposta = cliente.get(URL, timeout=(10, 45))
    resposta.raise_for_status()

    try:
        dados_json = resposta.json()
    except requests.exceptions.JSONDecodeError as erro:
        raise ValueError("A NASA POWER retornou conteúdo que não é JSON.") from erro

    return transformar_resposta_nasa(dados_json)


def salvar_dataset(df):
    """Salva o CSV e metadados de proveniência com substituição atômica."""
    temporario = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            newline="",
            encoding="utf-8",
            dir=PASTA_ATUAL,
            prefix=".nasa_power_",
            suffix=".tmp",
            delete=False,
        ) as arquivo:
            temporario = Path(arquivo.name)
            df.to_csv(arquivo, index=False)
        os.replace(temporario, ARQUIVO_SAIDA)
    finally:
        if temporario is not None and temporario.exists():
            temporario.unlink()

    metadados = {
        "fonte": "NASA POWER Daily API",
        "url": URL,
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "periodo_inicio": DATA_INICIO,
        "periodo_fim": DATA_FIM,
        "parametros": PARAMETROS.split(","),
        "registros": len(df),
        "gerado_em_utc": datetime.now(timezone.utc).isoformat(),
        "arquivo": ARQUIVO_SAIDA.name,
        "sha256": hashlib.sha256(ARQUIVO_SAIDA.read_bytes()).hexdigest(),
    }
    ARQUIVO_METADADOS.write_text(
        json.dumps(metadados, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def main():
    try:
        df = baixar_dados_nasa()
        salvar_dataset(df)
    except (OSError, requests.RequestException, ValueError) as erro:
        raise SystemExit(f"Falha ao baixar o dataset NASA POWER: {erro}") from erro

    print()
    print("Dataset real criado com sucesso!")
    print(f"Arquivo salvo em: {ARQUIVO_SAIDA}")
    print()
    print("Primeiras linhas:")
    print(df.head())
    print()
    print("Resumo por risco:")
    print(df["risco_ambiental"].value_counts())


if __name__ == "__main__":
    main()
