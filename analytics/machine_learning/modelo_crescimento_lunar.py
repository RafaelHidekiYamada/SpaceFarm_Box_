"""Treina o modelo temporal de crescimento de Arabidopsis em regolito lunar."""

import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import (
    ExtraTreesRegressor,
    GradientBoostingRegressor,
    RandomForestRegressor,
)
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GridSearchCV, GroupKFold, LeaveOneGroupOut
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

RAIZ = Path(__file__).resolve().parents[2]
DADOS = RAIZ / "data" / "agricultura_espacial"
ARQUIVO_DADOS = DADOS / "crescimento_arabidopsis_lunar.csv"
SAIDA = Path(__file__).resolve().parent / "resultados_crescimento_lunar"
ARQUIVO_MODELO = SAIDA / "modelo_crescimento_lunar.pkl"
ARQUIVO_METADADOS = SAIDA / "metadados_modelo_crescimento.json"
OXIDOS = [
    "sio2_pct",
    "tio2_pct",
    "al2o3_pct",
    "cr2o3_pct",
    "feo_pct",
    "mno_pct",
    "mgo_pct",
    "cao_pct",
    "na2o_pct",
    "k2o_pct",
    "p2o5_pct",
]
NUMERICAS = [
    "dia_experimento",
    "dia_quadrado",
    "dia_cubico",
    "maturidade_ordem",
    "hidrofobico_inicial",
] + OXIDOS
CATEGORICAS = ["substrato_id"]
FEATURES = CATEGORICAS + NUMERICAS


def carregar_dados():
    df = pd.read_csv(ARQUIVO_DADOS)
    df["hidrofobico_inicial"] = df["hidrofobico_inicial"].astype(int)
    df["dia_quadrado"] = df["dia_experimento"] ** 2
    df["dia_cubico"] = df["dia_experimento"] ** 3
    if len(df) != 256 or sorted(df["placa"].unique()) != [1, 2, 3, 4]:
        raise ValueError("O dataset integrado nao possui as 256 observacoes esperadas.")
    return df


def criar_pipeline():
    preprocessador = ColumnTransformer(
        [
            (
                "numericas",
                Pipeline([("imputar", SimpleImputer(strategy="median"))]),
                NUMERICAS,
            ),
            (
                "categoricas",
                OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                CATEGORICAS,
            ),
        ]
    )
    return Pipeline(
        [
            ("preprocessar", preprocessador),
            ("modelo", GradientBoostingRegressor(random_state=42)),
        ]
    )


def grade_modelos():
    return [
        {
            "modelo": [GradientBoostingRegressor(random_state=42)],
            "modelo__n_estimators": [80, 160],
            "modelo__learning_rate": [0.03, 0.05],
            "modelo__max_depth": [2, 3],
            "modelo__min_samples_leaf": [2, 4],
        },
        {
            "modelo": [RandomForestRegressor(n_estimators=300, random_state=42, n_jobs=-1)],
            "modelo__max_depth": [4, None],
            "modelo__min_samples_leaf": [1, 2],
        },
        {
            "modelo": [ExtraTreesRegressor(n_estimators=300, random_state=42, n_jobs=-1)],
            "modelo__max_depth": [4, None],
            "modelo__min_samples_leaf": [1, 2],
        },
    ]


def treinar_validacao_aninhada(df):
    x = df[FEATURES]
    y = df["diametro_roseta_mm"]
    grupos = df["placa"]
    previsoes = np.zeros(len(df))
    selecoes = []

    for treino, teste in LeaveOneGroupOut().split(x, y, grupos):
        busca = GridSearchCV(
            criar_pipeline(),
            grade_modelos(),
            scoring="neg_mean_absolute_error",
            cv=GroupKFold(n_splits=3),
            n_jobs=-1,
            refit=True,
        )
        busca.fit(x.iloc[treino], y.iloc[treino], groups=grupos.iloc[treino])
        previsoes[teste] = busca.predict(x.iloc[teste])
        selecoes.append(
            {
                "placa_teste": int(grupos.iloc[teste].iloc[0]),
                "modelo": type(busca.best_estimator_["modelo"]).__name__,
                "mae_validacao_interna": -float(busca.best_score_),
            }
        )

    busca_final = GridSearchCV(
        criar_pipeline(),
        grade_modelos(),
        scoring="neg_mean_absolute_error",
        cv=GroupKFold(n_splits=4),
        n_jobs=-1,
        refit=True,
    )
    busca_final.fit(x, y, groups=grupos)
    return busca_final.best_estimator_, previsoes, selecoes, busca_final


def calcular_metricas(df, previsoes):
    real = df["diametro_roseta_mm"].to_numpy()
    previsoes = np.maximum(0, previsoes)
    metricas = {
        "mae_mm": float(mean_absolute_error(real, previsoes)),
        "rmse_mm": float(mean_squared_error(real, previsoes) ** 0.5),
        "r2": float(r2_score(real, previsoes)),
        "erro_ate_2mm_pct": float(100 * np.mean(np.abs(real - previsoes) <= 2)),
    }
    por_substrato = {}
    for substrato, grupo in df.assign(previsao=previsoes).groupby("substrato_id"):
        por_substrato[substrato] = {
            "mae_mm": float(
                mean_absolute_error(grupo["diametro_roseta_mm"], grupo["previsao"])
            ),
            "r2": float(r2_score(grupo["diametro_roseta_mm"], grupo["previsao"])),
        }
    return metricas, por_substrato


def calcular_intervalo_conformal(
    df,
    previsoes,
    *,
    substrato="APOLLO_17",
    cobertura_alvo=0.90,
):
    mascara = df["substrato_id"].eq(substrato).to_numpy()
    residuos = np.abs(
        df.loc[mascara, "diametro_roseta_mm"].to_numpy()
        - np.maximum(0, previsoes[mascara])
    )
    if len(residuos) == 0:
        raise ValueError(f"Nao ha residuos para o substrato {substrato}.")

    posto = min(math.ceil((len(residuos) + 1) * cobertura_alvo), len(residuos))
    erro_mm = float(np.sort(residuos)[posto - 1])
    cobertura_empirica = float(100 * np.mean(residuos <= erro_mm))
    return {
        "substrato": substrato,
        "cobertura_alvo_pct": 100 * cobertura_alvo,
        "erro_absoluto_mm": erro_mm,
        "cobertura_empirica_pct": cobertura_empirica,
        "amostras_calibracao": int(len(residuos)),
        "origem": "Residuos Leave-One-Plate-Out",
    }


def criar_curvas(modelo, df):
    perfis = df.sort_values("dia_experimento").groupby("substrato_id").first()
    linhas = []
    for substrato, perfil in perfis.iterrows():
        for dia in range(4, 21):
            registro = {coluna: perfil[coluna] for coluna in NUMERICAS}
            registro["substrato_id"] = substrato
            registro["dia_experimento"] = dia
            registro["dia_quadrado"] = dia**2
            registro["dia_cubico"] = dia**3
            linhas.append(registro)
    curvas = pd.DataFrame(linhas)
    curvas["diametro_previsto_mm"] = np.maximum(0, modelo.predict(curvas[FEATURES]))

    limites = (
        df.groupby(["substrato_id", "dia_experimento"])["diametro_roseta_mm"]
        .agg(observado_media_mm="mean", observado_min_mm="min", observado_max_mm="max")
        .reset_index()
    )
    return curvas.merge(limites, on=["substrato_id", "dia_experimento"], how="left")


def salvar_resultados(
    df,
    modelo,
    previsoes,
    selecoes,
    busca,
    metricas,
    por_substrato,
    intervalo_conformal,
):
    SAIDA.mkdir(parents=True, exist_ok=True)
    joblib.dump(modelo, ARQUIVO_MODELO)
    curvas = criar_curvas(modelo, df)
    curvas.to_csv(SAIDA / "curvas_previstas_frontend.csv", index=False)
    validacao = df[
        ["placa", "substrato_id", "dia_experimento", "diametro_roseta_mm"]
    ].copy()
    validacao["diametro_previsto_validacao_mm"] = np.maximum(0, previsoes)
    validacao.to_csv(SAIDA / "previsoes_validacao_placa.csv", index=False)

    parametros = {
        chave: (type(valor).__name__ if chave == "modelo" else valor)
        for chave, valor in busca.best_params_.items()
    }
    metadados = {
        "modelo": type(modelo["modelo"]).__name__,
        "gerado_em_utc": datetime.now(timezone.utc).isoformat(),
        "versao_sklearn": sklearn.__version__,
        "dataset": str(ARQUIVO_DADOS.relative_to(RAIZ)).replace("\\", "/"),
        "dataset_sha256": hashlib.sha256(ARQUIVO_DADOS.read_bytes()).hexdigest(),
        "modelo_sha256": hashlib.sha256(ARQUIVO_MODELO.read_bytes()).hexdigest(),
        "alvo": "diametro_roseta_mm",
        "features": FEATURES,
        "validacao": "LeaveOneGroupOut por placa, com selecao interna GroupKFold",
        "metricas_validacao_externa": metricas,
        "metricas_por_substrato": por_substrato,
        "intervalo_conformal": intervalo_conformal,
        "selecoes_por_dobra": selecoes,
        "melhores_hiperparametros_finais": parametros,
        "dominio": {
            "corpo_celeste": ["LUA"],
            "semente": ["ARABIDOPSIS_THALIANA_COL0"],
            "substratos": sorted(df["substrato_id"].unique()),
            "dias_quantitativos": [4, 20],
        },
        "restricoes": [
            "Nao extrapolar alem do dia 20.",
            "Dias 0 a 3 possuem apenas fases biologicas, sem diametro observado.",
            "O modelo nao usa atributos medidos somente no dia 20 para prever dias anteriores.",
            "O experimento ocorreu em habitat terrestre controlado.",
            "A planilha geoquimica ampla Apollo 17 nao foi usada como join da amostra 70051.",
        ],
    }
    ARQUIVO_METADADOS.write_text(
        json.dumps(metadados, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    plt.figure(figsize=(10, 6))
    for substrato, grupo in curvas.groupby("substrato_id"):
        plt.plot(
            grupo["dia_experimento"],
            grupo["diametro_previsto_mm"],
            marker="o",
            label=substrato,
        )
    plt.xlabel("Dia do experimento")
    plt.ylabel("Diametro previsto da roseta (mm)")
    plt.title("Curvas do modelo de crescimento lunar")
    plt.legend()
    plt.grid(alpha=0.25)
    plt.tight_layout()
    plt.savefig(SAIDA / "curvas_modelo_crescimento.png", dpi=220)
    plt.close()

    relatorio = f"""MODELO DE CRESCIMENTO LUNAR
=============================

Modelo final: {metadados["modelo"]}
Validacao: Leave-One-Plate-Out com selecao interna por grupos.
MAE: {metricas["mae_mm"]:.3f} mm
RMSE: {metricas["rmse_mm"]:.3f} mm
R2: {metricas["r2"]:.3f}
Predicoes com erro absoluto ate 2 mm: {metricas["erro_ate_2mm_pct"]:.1f}%

Para regressao, MAE, RMSE e R2 sao as metricas adequadas; "accuracy" e uma
metrica de classificacao e nao foi usada para inflar a avaliacao.

O modelo cobre somente Arabidopsis thaliana Col-0, Lua, quatro substratos e
dias 4 a 20. Ele reproduz o experimento em habitat controlado e nao simula
diretamente vacuo, radiacao ou gravidade lunar.
"""
    (SAIDA / "relatorio_modelo_crescimento.txt").write_text(relatorio, encoding="utf-8")


def main():
    df = carregar_dados()
    modelo, previsoes, selecoes, busca = treinar_validacao_aninhada(df)
    metricas, por_substrato = calcular_metricas(df, previsoes)
    intervalo_conformal = calcular_intervalo_conformal(df, previsoes)
    salvar_resultados(
        df,
        modelo,
        previsoes,
        selecoes,
        busca,
        metricas,
        por_substrato,
        intervalo_conformal,
    )
    print(json.dumps(metricas, indent=2, ensure_ascii=False))
    print(f"Modelo e resultados salvos em: {SAIDA}")


if __name__ == "__main__":
    main()
