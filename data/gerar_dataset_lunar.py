import hashlib
import json
import math
import random
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

# ============================================================
# SpaceFarm Box - Dataset de Simulação Lunar
# Simula uma estufa lunar pressurizada com variáveis ambientais
# internas e externas.
# ============================================================

PASTA_ATUAL = Path(__file__).resolve().parent
ARQUIVO_SAIDA = PASTA_ATUAL / "dataset_simulacao_lunar.csv"
ARQUIVO_METADADOS = PASTA_ATUAL / "dataset_simulacao_lunar.metadata.json"


def classificar_risco_lunar(
    temperatura_interna,
    umidade_ar,
    umidade_solo,
    pressao_interna,
    radiacao
):
    """
    Classifica o risco ambiental da estufa lunar.
    """

    pontos_risco = 0

    # Temperatura interna ideal da estufa
    if temperatura_interna < 15 or temperatura_interna > 34:
        pontos_risco += 2
    elif temperatura_interna < 18 or temperatura_interna > 28:
        pontos_risco += 1

    # Umidade do ar ideal para cultivo controlado
    if umidade_ar < 30 or umidade_ar > 85:
        pontos_risco += 2
    elif umidade_ar < 40 or umidade_ar > 75:
        pontos_risco += 1

    # Umidade do solo/regolito tratado
    if umidade_solo < 25 or umidade_solo > 85:
        pontos_risco += 2
    elif umidade_solo < 40 or umidade_solo > 70:
        pontos_risco += 1

    # Pressão interna simulada da estufa
    if pressao_interna < 850 or pressao_interna > 1100:
        pontos_risco += 2
    elif pressao_interna < 900 or pressao_interna > 1050:
        pontos_risco += 1

    # Radiação simulada
    if radiacao > 85:
        pontos_risco += 2
    elif radiacao > 65:
        pontos_risco += 1

    if pontos_risco >= 3:
        return "CRITICO", 2
    elif pontos_risco >= 1:
        return "ATENCAO", 1
    else:
        return "NORMAL", 0


def gerar_dataset(total_dias=120, seed=42):
    if total_dias <= 0:
        raise ValueError("total_dias deve ser maior que zero.")

    gerador = random.Random(seed)
    linhas = []

    for dia in range(1, total_dias + 1):
        # Ciclo lunar aproximado de 29,5 dias
        fase_ciclo = (dia % 30) / 30

        if fase_ciclo < 0.5:
            periodo_lunar = "DIA_LUNAR"
        else:
            periodo_lunar = "NOITE_LUNAR"

        # Temperatura externa lunar simulada:
        # valor muito alto no dia lunar e muito baixo na noite lunar
        temperatura_externa = 20 + 120 * math.sin(2 * math.pi * fase_ciclo)

        # Limita extremos para representar ambiente lunar externo
        if temperatura_externa > 110:
            temperatura_externa = gerador.uniform(90, 120)
        elif temperatura_externa < -90:
            temperatura_externa = gerador.uniform(-150, -90)

        # Sistema de controle interno da estufa tenta manter condições estáveis
        temperatura_interna = gerador.normalvariate(24, 4)
        umidade_ar = gerador.normalvariate(58, 12)
        umidade_solo = gerador.normalvariate(55, 15)
        pressao_interna = gerador.normalvariate(1010, 45)

        # Radiação simulada maior durante o dia lunar
        if periodo_lunar == "DIA_LUNAR":
            radiacao = gerador.normalvariate(70, 18)
        else:
            radiacao = gerador.normalvariate(45, 15)

        # Garante limites coerentes
        temperatura_interna = round(max(5, min(45, temperatura_interna)), 2)
        umidade_ar = round(max(10, min(100, umidade_ar)), 2)
        umidade_solo = round(max(5, min(100, umidade_solo)), 2)
        pressao_interna = round(max(700, min(1200, pressao_interna)), 2)
        radiacao = round(max(0, min(100, radiacao)), 2)
        temperatura_externa = round(temperatura_externa, 2)

        risco, risco_codigo = classificar_risco_lunar(
            temperatura_interna,
            umidade_ar,
            umidade_solo,
            pressao_interna,
            radiacao
        )

        linhas.append({
            "dia_missao": dia,
            "periodo_lunar": periodo_lunar,
            "temperatura_externa_lunar": temperatura_externa,
            "temperatura_interna_estufa": temperatura_interna,
            "umidade_ar_estufa": umidade_ar,
            "umidade_solo_regolito": umidade_solo,
            "pressao_interna_hpa": pressao_interna,
            "nivel_radiacao": radiacao,
            "risco_ambiental": risco,
            "risco_codigo": risco_codigo
        })

    df = pd.DataFrame(linhas)
    return df


def salvar_dataset(df, seed=42):
    df.to_csv(ARQUIVO_SAIDA, index=False, encoding="utf-8")
    metadados = {
        "tipo": "simulacao_lunar_sintetica",
        "seed": seed,
        "registros": len(df),
        "gerado_em_utc": datetime.now(timezone.utc).isoformat(),
        "arquivo": ARQUIVO_SAIDA.name,
        "sha256": hashlib.sha256(ARQUIVO_SAIDA.read_bytes()).hexdigest(),
        "observacao": "Dados sintéticos; não representam medições de uma missão lunar real.",
    }
    ARQUIVO_METADADOS.write_text(
        json.dumps(metadados, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def main():
    df = gerar_dataset()

    salvar_dataset(df)

    print("Dataset de simulação lunar criado com sucesso!")
    print(f"Arquivo salvo em: {ARQUIVO_SAIDA}")

    print("\nPrimeiras linhas:")
    print(df.head())

    print("\nResumo por risco:")
    print(df["risco_ambiental"].value_counts())

    print("\nResumo por período lunar:")
    print(df["periodo_lunar"].value_counts())


if __name__ == "__main__":
    main()
