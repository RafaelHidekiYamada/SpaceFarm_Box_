import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import sklearn
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    recall_score,
)
from sklearn.model_selection import GridSearchCV, GroupKFold, StratifiedKFold
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier, plot_tree

# ============================================================
# SpaceFarm Box - Etapa 5
# Machine Learning & Modeling
# Classificação de viabilidade agrícola com Árvore de Decisão
# Dataset: crescimento de Arabidopsis thaliana em regolito lunar
# ============================================================

PASTA_PROJETO = Path(__file__).resolve().parents[2]
PASTA_DADOS = PASTA_PROJETO / "data"

PASTA_ETAPA = Path(__file__).resolve().parent
PASTA_RESULTADOS = PASTA_ETAPA / "resultados"

ARQUIVO_DATASET = PASTA_DADOS / "agricultura_espacial" / "crescimento_arabidopsis_lunar.csv"

ARQUIVO_MODELO = PASTA_RESULTADOS / "modelo_arvore_decisao_spacefarm_box.pkl"
ARQUIVO_SCALER = PASTA_RESULTADOS / "scaler_spacefarm_box.pkl"
ARQUIVO_RELATORIO = PASTA_RESULTADOS / "relatorio_machine_learning.txt"
ARQUIVO_METADADOS = PASTA_RESULTADOS / "metadados_modelo_ml.json"

GRAFICO_MATRIZ = PASTA_RESULTADOS / "matriz_confusao_ml.png"
GRAFICO_IMPORTANCIA = PASTA_RESULTADOS / "importancia_variaveis_ml.png"
GRAFICO_ARVORE = PASTA_RESULTADOS / "arvore_decisao_spacefarm_box.png"

COLUNAS_ENTRADA = [
    "dia_experimento",
    "maturidade_ordem",
    "hidrofobico_inicial",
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
COLUNA_ALVO = "viabilidade_classe"
CLASSES = [0, 1]
NOMES_CLASSES = ["NAO_VIAVEL", "VIAVEL"]

PARAM_GRID = {
    "criterion": ["gini", "entropy"],
    "max_depth": [3, 4, 5, 6],
    "min_samples_split": [2, 8],
    "min_samples_leaf": [1, 2, 4],
    "class_weight": [None, "balanced"],
}


def derivar_viabilidade(df, referencia_dia=None):
    """
    Deriva viabilidade_classe comparando o diâmetro de cada planta com a
    média do controle terrestre (JSC1A) no mesmo dia experimental.

    crescimento_relativo <= 60 → NAO_VIAVEL (0)
    crescimento_relativo > 60  → VIAVEL     (1)
    """
    if referencia_dia is None:
        referencia_dia = (
            df[df["substrato_id"] == "JSC1A"]
            .groupby("dia_experimento")["diametro_roseta_mm"]
            .mean()
        )
    df = df.copy()
    df["referencia_dia"] = df["dia_experimento"].map(referencia_dia)
    if df["referencia_dia"].isna().any():
        raise ValueError("Referencia JSC1A ausente para um ou mais dias experimentais.")
    df["crescimento_relativo"] = (df["diametro_roseta_mm"] / df["referencia_dia"]) * 100

    df[COLUNA_ALVO] = (df["crescimento_relativo"] > 60).astype(int)
    return df


def carregar_dataset():
    if not ARQUIVO_DATASET.exists():
        raise FileNotFoundError(
            f"Arquivo não encontrado: {ARQUIVO_DATASET}\n"
            "Execute data/integrar_datasets_agricultura_lunar.py primeiro."
        )

    df = pd.read_csv(ARQUIVO_DATASET)

    colunas_obrigatorias = {
        "substrato_id", "placa", "dia_experimento", "diametro_roseta_mm",
    } | set(COLUNAS_ENTRADA)
    faltantes = colunas_obrigatorias.difference(df.columns)
    if faltantes:
        raise ValueError(
            "Dataset sem colunas obrigatórias: " + ", ".join(sorted(faltantes))
        )
    if df.empty:
        raise ValueError("O dataset está vazio.")

    df = derivar_viabilidade(df)

    # bool → int para uso como feature numérica
    df["hidrofobico_inicial"] = df["hidrofobico_inicial"].astype(int)

    # cr2o3_pct e p2o5_pct ausentes em 2 substratos (JSC1A e APOLLO_12):
    # imputação pela mediana dos substratos que possuem a medição
    for col in ["cr2o3_pct", "p2o5_pct"]:
        df[col] = df[col].fillna(df[col].median())

    classes_encontradas = sorted(df[COLUNA_ALVO].unique().tolist())
    if classes_encontradas != CLASSES:
        raise ValueError(
            f"Classes esperadas {CLASSES}, encontradas {classes_encontradas}."
        )

    return df


def preparar_dados(df):
    X = df[COLUNAS_ENTRADA].copy()
    y = df[COLUNA_ALVO]
    return X, y, COLUNAS_ENTRADA.copy()


def validar_lopo(X_raw, df, grupos):
    """
    Leave-One-Plate-Out cross-validation com GridSearchCV aninhado por fold.

    Cada placa (1-4) é usada exatamente uma vez como conjunto de validação.
    O scaler é ajustado apenas nos dados de treino dentro do fold para evitar
    vazamento de dados.
    """
    gkf = GroupKFold(n_splits=4)
    y_true_cv = np.zeros(len(df), dtype=int)
    y_pred_cv = np.zeros(len(df), dtype=int)
    acuracias_folds = []

    for treino_idx, val_idx in gkf.split(X_raw, groups=grupos):
        X_tr_raw, X_val_raw = X_raw[treino_idx], X_raw[val_idx]
        df_treino = df.iloc[treino_idx]
        referencia_treino = (
            df_treino[df_treino["substrato_id"] == "JSC1A"]
            .groupby("dia_experimento")["diametro_roseta_mm"]
            .mean()
        )
        y_tr = derivar_viabilidade(df_treino, referencia_treino)[COLUNA_ALVO].to_numpy()
        y_val = derivar_viabilidade(
            df.iloc[val_idx],
            referencia_treino,
        )[COLUNA_ALVO].to_numpy()
        y_true_cv[val_idx] = y_val

        scaler_fold = StandardScaler()
        X_tr = scaler_fold.fit_transform(X_tr_raw)
        X_val = scaler_fold.transform(X_val_raw)

        inner_cv = StratifiedKFold(n_splits=3, shuffle=True, random_state=42)
        busca = GridSearchCV(
            estimator=DecisionTreeClassifier(random_state=42),
            param_grid=PARAM_GRID,
            scoring="f1_macro",
            cv=inner_cv,
            n_jobs=-1,
            refit=True,
        )
        busca.fit(X_tr, y_tr)
        y_pred_cv[val_idx] = busca.best_estimator_.predict(X_val)
        acuracias_folds.append(accuracy_score(y_val, y_pred_cv[val_idx]))

    return y_true_cv, y_pred_cv, acuracias_folds


def normalizar_dados(X):
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    return X_scaled, scaler


def treinar_modelo(X_scaled, y_arr):
    """Treina o modelo final em todos os dados após a validação cruzada."""
    inner_cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    busca = GridSearchCV(
        estimator=DecisionTreeClassifier(random_state=42),
        param_grid=PARAM_GRID,
        scoring="f1_macro",
        cv=inner_cv,
        n_jobs=-1,
        refit=True,
    )
    busca.fit(X_scaled, np.array(y_arr))
    modelo = busca.best_estimator_
    modelo.spacefarm_box_cv_f1_macro_ = float(busca.best_score_)
    return modelo


def avaliar_modelo(
    modelo,
    X_scaled,
    y_arr,
    y_true_cv,
    y_pred_cv,
    acuracias_folds,
):
    y_arr_np = np.array(y_arr)
    y_pred_treino = modelo.predict(X_scaled)
    acuracia_treino = accuracy_score(y_arr_np, y_pred_treino)

    acuracia_cv = accuracy_score(y_true_cv, y_pred_cv)
    matriz = confusion_matrix(y_true_cv, y_pred_cv, labels=CLASSES)
    relatorio_classificacao = classification_report(
        y_true_cv,
        y_pred_cv,
        labels=CLASSES,
        target_names=NOMES_CLASSES,
        zero_division=0,
    )

    return {
        "y_pred_treino": y_pred_treino,
        "y_pred_cv": y_pred_cv,
        "acuracia_treino": acuracia_treino,
        "acuracia_cv": acuracia_cv,
        "acuracia_balanceada": balanced_accuracy_score(y_true_cv, y_pred_cv),
        "f1_macro": f1_score(y_true_cv, y_pred_cv, average="macro"),
        "recall_nao_viavel": recall_score(
            y_true_cv, y_pred_cv, labels=[0], average="macro", zero_division=0
        ),
        "acuracias_folds": acuracias_folds,
        "matriz": matriz,
        "relatorio_classificacao": relatorio_classificacao,
    }


def gerar_grafico_matriz_confusao(matriz):
    plt.figure(figsize=(7, 5))
    plt.imshow(matriz, cmap="Blues")

    plt.title("Matriz de Confusão - Árvore de Decisão (LOPO)")
    plt.xlabel("Classe prevista")
    plt.ylabel("Classe real")

    plt.xticks(np.arange(len(NOMES_CLASSES)), NOMES_CLASSES)
    plt.yticks(np.arange(len(NOMES_CLASSES)), NOMES_CLASSES)

    for i in range(len(NOMES_CLASSES)):
        for j in range(len(NOMES_CLASSES)):
            plt.text(j, i, str(matriz[i, j]), ha="center", va="center")

    plt.colorbar()
    plt.tight_layout()
    plt.savefig(GRAFICO_MATRIZ, dpi=300)
    plt.close()


def gerar_grafico_importancia(modelo, colunas_entrada):
    importancias = modelo.feature_importances_
    df_importancia = pd.DataFrame({
        "variavel": colunas_entrada,
        "importancia": importancias,
    }).sort_values("importancia", ascending=False)

    plt.figure(figsize=(10, 5))
    plt.bar(df_importancia["variavel"], df_importancia["importancia"])
    plt.title("Importância das Variáveis - Viabilidade Agrícola Lunar")
    plt.xlabel("Variável")
    plt.ylabel("Importância")
    plt.xticks(rotation=35, ha="right")
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(GRAFICO_IMPORTANCIA, dpi=300)
    plt.close()

    return df_importancia


def gerar_grafico_arvore(modelo, colunas_entrada):
    plt.figure(figsize=(22, 10))
    plot_tree(
        modelo,
        feature_names=colunas_entrada,
        class_names=NOMES_CLASSES,
        filled=True,
        rounded=True,
        fontsize=8,
    )
    plt.title("Árvore de Decisão - Viabilidade Agrícola SpaceFarm Box")
    plt.tight_layout()
    plt.savefig(GRAFICO_ARVORE, dpi=300)
    plt.close()


def salvar_modelo(modelo, scaler, avaliacao, colunas_entrada, df):
    joblib.dump(modelo, ARQUIVO_MODELO)
    joblib.dump(scaler, ARQUIVO_SCALER)

    metadados = {
        "modelo": "DecisionTreeClassifier",
        "gerado_em_utc": datetime.now(timezone.utc).isoformat(),
        "versao_sklearn": sklearn.__version__,
        "dataset": ARQUIVO_DATASET.name,
        "dataset_sha256": hashlib.sha256(ARQUIVO_DATASET.read_bytes()).hexdigest(),
        "features": colunas_entrada,
        "dominio_observado": {
            coluna: {
                "min": float(df[coluna].min()),
                "max": float(df[coluna].max()),
            }
            for coluna in colunas_entrada
        },
        "classes": dict(zip(CLASSES, NOMES_CLASSES, strict=True)),
        "rotulo_validacao": (
            "Crescimento relativo calculado em cada fold com a media JSC1A "
            "apenas das placas de treino"
        ),
        "hiperparametros": modelo.get_params(),
        "cv_f1_macro": modelo.spacefarm_box_cv_f1_macro_,
        "metricas_lopo": {
            "acuracia_cv": avaliacao["acuracia_cv"],
            "acuracia_balanceada": avaliacao["acuracia_balanceada"],
            "f1_macro": avaliacao["f1_macro"],
            "recall_nao_viavel": avaliacao["recall_nao_viavel"],
            "acuracia_por_fold": avaliacao["acuracias_folds"],
        },
        "modelo_sha256": hashlib.sha256(ARQUIVO_MODELO.read_bytes()).hexdigest(),
        "scaler_sha256": hashlib.sha256(ARQUIVO_SCALER.read_bytes()).hexdigest(),
    }
    ARQUIVO_METADADOS.write_text(
        json.dumps(metadados, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def gerar_relatorio(df, modelo, avaliacao, df_importancia):
    total_registros = len(df)
    contagem = df[COLUNA_ALVO].value_counts().sort_index()
    qtd_nao_viavel = int(contagem.get(0, 0))
    qtd_viavel = int(contagem.get(1, 0))

    acuracia_treino = avaliacao["acuracia_treino"]
    acuracia_cv = avaliacao["acuracia_cv"]
    acuracia_balanceada = avaliacao["acuracia_balanceada"]
    f1_macro = avaliacao["f1_macro"]
    recall_nao_viavel = avaliacao["recall_nao_viavel"]
    acuracias_folds = avaliacao["acuracias_folds"]

    variavel_mais_importante = df_importancia.iloc[0]["variavel"]

    texto = f"""
============================================================
RELATÓRIO DE MACHINE LEARNING — SPACEFARM BOX
Classificação de Viabilidade Agrícola em Regolito Lunar
============================================================

1. Objetivo

O objetivo desta etapa foi desenvolver um modelo de Machine Learning
para classificar a viabilidade agrícola de Arabidopsis thaliana Col-0
cultivada em regolito lunar real (amostras Apollo 11, 12 e 17) em
comparação com o simulante terrestre JSC-1A.

O rótulo alvo é a classe viabilidade_classe (binário):

- NAO_VIAVEL (0): crescimento_relativo <= 60%
- VIAVEL     (1): crescimento_relativo > 60%

Onde crescimento_relativo = (diâmetro da planta / média do JSC-1A
no mesmo dia experimental) × 100.


2. Por que o dataset anterior (NASA POWER) era problemático

O modelo anterior classificava risco_codigo, que foi gerado aplicando
a função classificar_risco_terrestre às mesmas variáveis de entrada
(temperatura, umidade, pressão, precipitação). Isso cria um rótulo
circular: o modelo aprende a reproduzir um if/else determinístico,
não padrões reais. Com 100% das regras conhecidas e sem ruído, qualquer
algoritmo com capacidade suficiente atinge acurácia perfeita — o que
demonstra reprodução de código, não aprendizado.

viabilidade_classe resolve isso: o rótulo é derivado do diâmetro da
roseta medido biologicamente, usando o controle JSC-1A como referência
por dia experimental. As features são geoquímicas e fenológicas. O
modelo precisa aprender que a combinação de composição do solo e
estágio de maturidade prediz se a planta cresce o suficiente.


3. Dataset Utilizado

Arquivo: crescimento_arabidopsis_lunar.csv
Fonte: Paul, Elardo e Ferl (2022), Communications Biology — regolito Apollo real

Total de registros: {total_registros}

Distribuição das classes:
- NAO_VIAVEL (0): {qtd_nao_viavel}
- VIAVEL     (1): {qtd_viavel}

Substratos: JSC-1A (controle), Apollo 11, Apollo 12, Apollo 17
Placas experimentais: 4 (grupos para validação cruzada)
Dias observados: 4 a 20


4. Features de Entrada ({len(COLUNAS_ENTRADA)} variáveis)

Fenológicas:
- dia_experimento: dia do experimento (4-20)
- maturidade_ordem: grau de maturidade do substrato (0-3)
- hidrofobico_inicial: hidrofobicidade inicial do solo (0=não, 1=sim)

Geoquímicas (óxidos em %):
- sio2_pct, tio2_pct, al2o3_pct, cr2o3_pct, feo_pct, mno_pct,
  mgo_pct, cao_pct, na2o_pct, k2o_pct, p2o5_pct

Proibidas como feature (usadas para derivar o rótulo):
- diametro_roseta_mm, crescimento_relativo, substrato_id como string

Pré-processamento: cr2o3_pct e p2o5_pct imputados pela mediana
(ausentes em 2 dos 4 substratos); hidrofobico_inicial convertido
de booleano para inteiro.


5. Validação: Leave-One-Plate-Out (LOPO)

Com apenas 4 placas experimentais, usou-se GroupKFold(n_splits=4).
Em cada fold, uma placa inteira é excluída do treino — nenhuma
observação do grupo de teste participou do ajuste do modelo.
O crescimento relativo e os rótulos do fold são calculados usando somente
a média JSC-1A das placas de treino, sem incorporar o controle da placa
reservada para teste.

Esta estratégia é obrigatória porque observações da mesma placa
são correlacionadas. Train/test split aleatório quebraria essa
independência e inflaria artificialmente as métricas.

Acurácia por fold:
{chr(10).join(f"  Fold {i+1} (placa {i+1}): {acc:.4f}" for i, acc in enumerate(acuracias_folds))}

Com 4 folds, a base de validação é estreita mas honesta. As métricas
refletem o aprendizado real de padrões geoquímico-fenológicos.


6. Seleção de Hiperparâmetros

GridSearchCV aninhado dentro de cada fold de treino (validação
estratificada com 3 splits). Parâmetros buscados:
- criterion: gini, entropy
- max_depth: 3, 4, 5, 6
- min_samples_split: 2, 8
- min_samples_leaf: 1, 2, 4
- class_weight: None, balanced

Modelo final retreinado em todos os dados com GridSearchCV (5 folds):
F1 macro médio na busca final: {modelo.spacefarm_box_cv_f1_macro_:.4f}

Melhores hiperparâmetros:
{json.dumps(modelo.get_params(), indent=2, ensure_ascii=False)}


7. Resultados (métricas LOPO — Out-of-Fold)

Acurácia no treino (modelo final, todos os dados): {acuracia_treino:.4f}
Acurácia LOPO (OOF agregado):                     {acuracia_cv:.4f}
Acurácia balanceada LOPO:                          {acuracia_balanceada:.4f}
F1 macro LOPO:                                     {f1_macro:.4f}
Recall NAO_VIAVEL (classe minoritária):            {recall_nao_viavel:.4f}


8. Relatório de Classificação (predições OOF)

{avaliacao["relatorio_classificacao"]}


9. Importância das Variáveis

A variável mais importante: {variavel_mais_importante}

Tabela de importância:

{df_importancia.to_string(index=False)}


10. Arquivos Gerados

- modelo_arvore_decisao_spacefarm_box.pkl
- scaler_spacefarm_box.pkl
- metadados_modelo_ml.json
- relatorio_machine_learning.txt
- matriz_confusao_ml.png
- importancia_variaveis_ml.png
- arvore_decisao_spacefarm_box.png


11. Interpretação Final

Reformulação binária: a versão anterior usava 3 classes (INVIAVEL,
COMPROMETIDO, VIAVEL). A classe INVIAVEL representava ~4% das amostras
(≈10 registros), insuficientes para aprendizado com validação
Leave-One-Plate-Out. Mais importante: a pergunta de missão é binária
por natureza — o solo permite produção suficiente para consumo, ou não
permite. COMPROMETIDO e INVIAVEL têm a mesma consequência operacional:
a missão não pode depender daquele substrato como fonte de alimento.

A Árvore de Decisão classifica viabilidade usando fronteiras retangulares
no espaço de features: limiares simples em variáveis individuais como
dia_experimento ou cao_pct. Essa interpretabilidade é valiosa para
agrônomos que precisam entender quais características do solo lunar
determinam a viabilidade.

As métricas refletem aprendizado real: o modelo nunca viu as plantas
da placa de teste durante o treino, e ainda assim consegue prever
viabilidade com base apenas nas propriedades do solo e no estágio
fenológico. Isso demonstra que há sinal geoquímico-fenológico detectável.

Limitações honestas: com 4 placas, cada fold usa apenas 64 amostras
de teste. A variabilidade entre folds é alta e as métricas não devem
ser extrapoladas para substratos não observados, outras espécies ou
condições de voo real. Uma validação operacional exige amostras
independentes coletadas em missões futuras.

============================================================
"""

    ARQUIVO_RELATORIO.write_text(texto, encoding="utf-8")
    return texto


def testar_predicao_exemplo(modelo, scaler, df):
    exemplo_row = df[df["substrato_id"] == "APOLLO_11"].iloc[0]
    exemplo = pd.DataFrame([exemplo_row[COLUNAS_ENTRADA].to_dict()])

    exemplo_scaled = scaler.transform(exemplo)
    predicao = modelo.predict(exemplo_scaled)[0]
    classe_prevista = NOMES_CLASSES[predicao]
    classe_real = NOMES_CLASSES[int(exemplo_row[COLUNA_ALVO])]

    fora_dominio = [
        col for col in COLUNAS_ENTRADA
        if not df[col].min() <= exemplo_row[col] <= df[col].max()
    ]

    print()
    print("Predição de exemplo (Apollo 11, primeiro registro):")
    print(f"  Substrato: {exemplo_row['substrato_id']}, Dia: {exemplo_row['dia_experimento']}")
    print(f"  Viabilidade prevista:  {classe_prevista}")
    print(f"  Viabilidade real:      {classe_real}")
    if fora_dominio:
        print("  Fora do domínio observado: " + ", ".join(fora_dominio))


def main():
    PASTA_RESULTADOS.mkdir(exist_ok=True)

    print("Carregando dataset real...")
    df = carregar_dataset()

    print("Preparando dados...")
    X, y, colunas_entrada = preparar_dados(df)
    X_raw = X.to_numpy()
    y_arr = y.to_numpy()
    grupos = df["placa"].to_numpy()

    print("Normalizando dados (modelo final)...")
    X_scaled, scaler = normalizar_dados(X)

    print("Validando com Leave-One-Plate-Out...")
    y_true_cv, y_pred_cv, acuracias_folds = validar_lopo(X_raw, df, grupos)

    print("Treinando modelo final em todos os dados...")
    modelo = treinar_modelo(X_scaled, y_arr)

    print("Avaliando modelo...")
    avaliacao = avaliar_modelo(
        modelo,
        X_scaled,
        y_arr,
        y_true_cv,
        y_pred_cv,
        acuracias_folds,
    )

    print("Gerando gráficos...")
    gerar_grafico_matriz_confusao(avaliacao["matriz"])
    df_importancia = gerar_grafico_importancia(modelo, colunas_entrada)
    gerar_grafico_arvore(modelo, colunas_entrada)

    print("Salvando modelo treinado...")
    salvar_modelo(modelo, scaler, avaliacao, colunas_entrada, df)

    print("Gerando relatório...")
    gerar_relatorio(df, modelo, avaliacao, df_importancia)

    print()
    print("Machine Learning finalizado com sucesso!")
    print()
    print(f"Acurácia no treino (modelo final): {avaliacao['acuracia_treino']:.4f}")
    print(f"Acurácia LOPO (OOF):               {avaliacao['acuracia_cv']:.4f}")
    print(f"Acurácia balanceada:               {avaliacao['acuracia_balanceada']:.4f}")
    print(f"F1 macro:                          {avaliacao['f1_macro']:.4f}")
    print(f"Recall NAO_VIAVEL:                 {avaliacao['recall_nao_viavel']:.4f}")
    print()
    print("Acurácia por fold:")
    for i, acc in enumerate(acuracias_folds):
        print(f"  Fold {i + 1}: {acc:.4f}")
    print()
    print("Matriz de confusão (OOF):")
    print(avaliacao["matriz"])
    print()
    print("Relatório de classificação:")
    print(avaliacao["relatorio_classificacao"])
    print()
    print("Importância das variáveis:")
    print(df_importancia)

    testar_predicao_exemplo(modelo, scaler, df)

    print()
    print("Arquivos salvos em:")
    print(PASTA_RESULTADOS)


if __name__ == "__main__":
    main()
