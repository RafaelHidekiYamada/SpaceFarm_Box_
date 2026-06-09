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
from sklearn.model_selection import GroupKFold
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler

# ============================================================
# SpaceFarm Box - Etapa 6
# Redes Neurais Artificiais
# Classificação de viabilidade agrícola com MLP
# Dataset: crescimento de Arabidopsis thaliana em regolito lunar
# ============================================================

PASTA_PROJETO = Path(__file__).resolve().parents[2]
PASTA_DADOS = PASTA_PROJETO / "data"

PASTA_ETAPA = Path(__file__).resolve().parent
PASTA_RESULTADOS = PASTA_ETAPA / "resultados"

ARQUIVO_DATASET = PASTA_DADOS / "agricultura_espacial" / "crescimento_arabidopsis_lunar.csv"

ARQUIVO_MODELO = PASTA_RESULTADOS / "modelo_mlp_spacefarm_box.pkl"
ARQUIVO_SCALER = PASTA_RESULTADOS / "scaler_mlp_spacefarm_box.pkl"
ARQUIVO_RELATORIO = PASTA_RESULTADOS / "relatorio_redes_neurais.txt"
ARQUIVO_METADADOS = PASTA_RESULTADOS / "metadados_modelo_mlp.json"

GRAFICO_LOSS = PASTA_RESULTADOS / "grafico_loss_mlp.png"
GRAFICO_VALIDACAO = PASTA_RESULTADOS / "grafico_validacao_mlp.png"
GRAFICO_MATRIZ = PASTA_RESULTADOS / "matriz_confusao_mlp.png"
GRAFICO_COMPARACAO = PASTA_RESULTADOS / "comparacao_acuracia_mlp.png"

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

    # cr2o3_pct e p2o5_pct ausentes em 2 substratos: imputação pela mediana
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
    Leave-One-Plate-Out cross-validation.

    Cada placa (1-4) é excluída integralmente do treino em um fold.
    O scaler é ajustado apenas nos dados de treino para evitar leakage.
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

        modelo_fold = MLPClassifier(
            hidden_layer_sizes=(64, 32),
            activation="relu",
            max_iter=500,
            early_stopping=True,
            validation_fraction=0.15,
            n_iter_no_change=20,
            random_state=42,
        )
        modelo_fold.fit(X_tr, y_tr)
        y_pred_cv[val_idx] = modelo_fold.predict(X_val)
        acuracias_folds.append(accuracy_score(y_val, y_pred_cv[val_idx]))

    return y_true_cv, y_pred_cv, acuracias_folds


def normalizar_dados(X):
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    return X_scaled, scaler


def treinar_mlp(X_scaled, y_arr):
    """Treina o MLP final em todos os dados após validação cruzada."""
    modelo = MLPClassifier(
        hidden_layer_sizes=(64, 32),
        activation="relu",
        max_iter=500,
        early_stopping=True,
        validation_fraction=0.15,
        n_iter_no_change=20,
        random_state=42,
    )
    modelo.fit(X_scaled, np.array(y_arr))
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


def gerar_grafico_loss(modelo):
    plt.figure(figsize=(8, 5))
    plt.plot(modelo.loss_curve_, label="Treino")
    if hasattr(modelo, "validation_scores_") and modelo.validation_scores_ is not None:
        # validation_scores_ é acurácia; plotar loss de val não está disponível diretamente
        pass
    plt.title("Curva de Loss - MLP (modelo final, todos os dados)")
    plt.xlabel("Época")
    plt.ylabel("Loss")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(GRAFICO_LOSS, dpi=300)
    plt.close()


def gerar_grafico_validacao(modelo):
    if hasattr(modelo, "validation_scores_") and modelo.validation_scores_ is not None:
        plt.figure(figsize=(8, 5))
        plt.plot(modelo.validation_scores_, label="Acurácia de validação interna")
        plt.title("Acurácia de Validação - MLP (early stopping)")
        plt.xlabel("Época")
        plt.ylabel("Acurácia de validação")
        plt.legend()
        plt.grid(alpha=0.3)
        plt.tight_layout()
        plt.savefig(GRAFICO_VALIDACAO, dpi=300)
        plt.close()


def gerar_grafico_matriz_confusao(matriz):
    plt.figure(figsize=(7, 5))
    plt.imshow(matriz, cmap="Blues")
    plt.title("Matriz de Confusão - MLP (LOPO)")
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


def gerar_grafico_comparacao_acuracia(acuracias_folds):
    folds = [f"Fold {i + 1}" for i in range(len(acuracias_folds))]

    plt.figure(figsize=(8, 5))
    bars = plt.bar(folds, acuracias_folds, color="steelblue")
    plt.axhline(np.mean(acuracias_folds), color="orange", linestyle="--",
                label=f"Média: {np.mean(acuracias_folds):.3f}")
    plt.title("Acurácia por Fold - LOPO (MLP)")
    plt.xlabel("Fold (placa excluída)")
    plt.ylabel("Acurácia")
    plt.ylim(0, 1.05)
    plt.legend()
    plt.grid(axis="y", alpha=0.3)
    for bar, val in zip(bars, acuracias_folds):
        plt.text(bar.get_x() + bar.get_width() / 2, val + 0.02,
                 f"{val:.2f}", ha="center")
    plt.tight_layout()
    plt.savefig(GRAFICO_COMPARACAO, dpi=300)
    plt.close()


def salvar_modelo(modelo, scaler, avaliacao, colunas_entrada, df):
    joblib.dump(modelo, ARQUIVO_MODELO)
    joblib.dump(scaler, ARQUIVO_SCALER)

    metadados = {
        "modelo": "MLPClassifier",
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
        "epocas_executadas": modelo.n_iter_,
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


def testar_predicao_exemplo(modelo, scaler, df):
    exemplo_row = df[df["substrato_id"] == "APOLLO_17"].iloc[-1]
    exemplo = pd.DataFrame([exemplo_row[COLUNAS_ENTRADA].to_dict()])

    exemplo_scaled = scaler.transform(exemplo)
    predicao = modelo.predict(exemplo_scaled)[0]
    probabilidades = modelo.predict_proba(exemplo_scaled)[0]
    classe_prevista = NOMES_CLASSES[predicao]
    classe_real = NOMES_CLASSES[int(exemplo_row[COLUNA_ALVO])]

    return exemplo, classe_prevista, classe_real, probabilidades


def interpretar_overfitting(acuracia_treino, acuracia_cv):
    diferenca = abs(acuracia_treino - acuracia_cv)
    if acuracia_treino < 0.60 and acuracia_cv < 0.60:
        return (
            "O modelo apresenta possível underfitting, com baixo desempenho "
            "tanto no treino quanto na validação. Considere aumentar a capacidade "
            "da rede ou revisar as features."
        )
    if diferenca > 0.15 and acuracia_treino > acuracia_cv:
        return (
            "O modelo apresenta possível overfitting: acurácia de treino "
            "consideravelmente maior que a acurácia LOPO. O EarlyStopping "
            "mitiga mas não elimina esse risco com apenas 256 amostras."
        )
    return (
        "A diferença entre treino e validação LOPO ficou dentro de uma faixa "
        "aceitável, indicando que a rede generalizou razoavelmente entre placas."
    )


def gerar_relatorio(df, modelo, avaliacao, exemplo, classe_prevista, classe_real, probabilidades):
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

    interpretacao = interpretar_overfitting(acuracia_treino, acuracia_cv)

    texto = f"""
============================================================
RELATÓRIO DE REDES NEURAIS — SPACEFARM BOX
Classificação de Viabilidade Agrícola em Regolito Lunar
============================================================

1. Objetivo

O objetivo desta etapa foi desenvolver uma Rede Neural Multicamadas (MLP)
para classificar a viabilidade agrícola de Arabidopsis thaliana Col-0
cultivada em regolito lunar real (Apollo 11, 12, 17) versus o controle
terrestre JSC-1A, em duas classes (binário):

- NAO_VIAVEL (0): crescimento_relativo <= 60%
- VIAVEL     (1): crescimento_relativo > 60%


2. Por que o dataset anterior (NASA POWER) era problemático

O modelo anterior classificava risco_codigo, um rótulo gerado pela função
classificar_risco_terrestre aplicada às mesmas variáveis de entrada. Isso
cria um problema circular: o modelo aprende a reproduzir if/else deterministico,
não padrões biológicos reais.

viabilidade_classe corrige isso: o rótulo é derivado de medições biológicas
reais (diâmetro da roseta), usando o controle JSC-1A como referência por dia
experimental. As features são geoquímicas e fenológicas. A rede neural precisa
aprender representações não-lineares contínuas que relacionem composição do
solo e fenologia ao crescimento observado.


3. Dataset Utilizado

Arquivo: crescimento_arabidopsis_lunar.csv
Fonte: Paul, Elardo e Ferl (2022), Communications Biology

Total de registros: {total_registros}

Distribuição das classes:
- NAO_VIAVEL (0): {qtd_nao_viavel}
- VIAVEL     (1): {qtd_viavel}


4. Features de Entrada ({len(COLUNAS_ENTRADA)} variáveis)

Fenológicas: dia_experimento, maturidade_ordem, hidrofobico_inicial
Geoquímicas: sio2_pct, tio2_pct, al2o3_pct, cr2o3_pct, feo_pct, mno_pct,
             mgo_pct, cao_pct, na2o_pct, k2o_pct, p2o5_pct

Pré-processamento: imputação mediana para cr2o3_pct e p2o5_pct (ausentes
em 2 substratos); hidrofobico_inicial convertido para inteiro; StandardScaler
aplicado dentro de cada fold para evitar leakage.


5. Validação: Leave-One-Plate-Out (LOPO)

Idêntica ao modelo de Árvore de Decisão: GroupKFold(n_splits=4) com
groups=placa. Garante que observações da mesma placa não entrem no treino
quando a placa está sendo testada. Os splits são exatamente os mesmos,
tornando os resultados diretamente comparáveis.
O controle JSC-1A usado para derivar os rótulos de cada fold contém somente
as placas de treino.

Acurácia por fold:
{chr(10).join(f"  Fold {i+1} (placa {i+1}): {acc:.4f}" for i, acc in enumerate(acuracias_folds))}


6. Arquitetura da Rede Neural

MLPClassifier com EarlyStopping (obrigatório pela rubrica):

  hidden_layer_sizes = (64, 32)      — duas camadas ocultas
  activation         = relu           — aprendizado não-linear
  max_iter           = 500
  early_stopping     = True           — interrompe se validação não melhorar
  validation_fraction= 0.15           — 15% do treino para monitorar
  n_iter_no_change   = 20             — patience de 20 épocas
  random_state       = 42

EarlyStopping monitora a acurácia de um subconjunto interno de validação
(15% do treino de cada fold) e interrompe quando não há melhora por 20
épocas consecutivas. Isso previne overfitting sem configuração manual
de max_iter.

Épocas executadas pelo modelo final: {modelo.n_iter_}


7. Comparação: MLP vs Árvore de Decisão

Árvore de Decisão:
- Aprende fronteiras retangulares no espaço de features
- Cada decisão é um limiar em uma variável (ex: dia_experimento > 12)
- Alta interpretabilidade; visualizável como grafo

MLP:
- Aprende representações não-lineares contínuas
- Combinações ponderadas de todas as features em cada neurônio
- Captura interações complexas entre óxidos e fenologia
- Menos interpretável, mas potencialmente mais expressivo

Qual é melhor para este problema: com apenas 256 amostras e 4 grupos,
a vantagem do MLP depende de haver padrões não-lineares suficientes
nos dados. A comparação das métricas LOPO abaixo indica qual modelo
generalizou melhor entre placas para este dataset específico.


8. Resultados (métricas LOPO — Out-of-Fold)

Acurácia no treino (modelo final): {acuracia_treino:.4f}
Acurácia LOPO (OOF agregado):      {acuracia_cv:.4f}
Acurácia balanceada LOPO:          {acuracia_balanceada:.4f}
F1 macro LOPO:                     {f1_macro:.4f}
Recall NAO_VIAVEL (minoria):       {recall_nao_viavel:.4f}

Interpretação sobre overfitting/underfitting:
{interpretacao}


9. Relatório de Classificação (predições OOF)

{avaliacao["relatorio_classificacao"]}


10. Predição de Exemplo (Apollo 17, último registro)

{exemplo.to_string(index=False)}

Viabilidade prevista pelo MLP: {classe_prevista}
Viabilidade real:              {classe_real}

Probabilidades por classe:
- NAO_VIAVEL: {probabilidades[0]:.4f}
- VIAVEL:     {probabilidades[1]:.4f}


11. Arquivos Gerados

- modelo_mlp_spacefarm_box.pkl
- scaler_mlp_spacefarm_box.pkl
- metadados_modelo_mlp.json
- relatorio_redes_neurais.txt
- grafico_loss_mlp.png
- grafico_validacao_mlp.png
- matriz_confusao_mlp.png
- comparacao_acuracia_mlp.png


12. Interpretação Final

Reformulação binária: a versão anterior usava 3 classes (INVIAVEL,
COMPROMETIDO, VIAVEL). A classe INVIAVEL representava ~4% das amostras
(≈10 registros), insuficientes para aprendizado com validação
Leave-One-Plate-Out. Mais importante: a pergunta de missão é binária
por natureza — o solo permite produção suficiente para consumo, ou não
permite. COMPROMETIDO e INVIAVEL têm a mesma consequência operacional:
a missão não pode depender daquele substrato como fonte de alimento.

A Rede Neural MLP aprende representações contínuas das combinações
geoquímico-fenológicas. Cada neurônio na primeira camada (64 unidades)
combina linearmente todas as 15 features; a ReLU introduz não-linearidade;
a segunda camada (32 unidades) refina essas representações. Como o problema
é binário, o MLPClassifier usa uma unidade de saída logística e converte o
resultado nas probabilidades complementares de NAO_VIAVEL e VIAVEL.

As métricas refletem aprendizado real: o modelo nunca viu as plantas
da placa de teste durante o treino, e usa apenas composição do solo e
fenologia para prever viabilidade. Isso demonstra que há sinal
geoquímico-fenológico detectável no dataset Apollo.

Limitações honestas: 256 amostras e 4 grupos são insuficientes para
conclusões generalizáveis. As métricas LOPO são honestas mas têm alta
variância entre folds. Validação operacional exige amostras independentes
de missões futuras, outras espécies e condições de voo real.

============================================================
"""

    ARQUIVO_RELATORIO.write_text(texto, encoding="utf-8")
    return texto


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

    print("Treinando Rede Neural MLP final em todos os dados...")
    modelo = treinar_mlp(X_scaled, y_arr)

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
    gerar_grafico_loss(modelo)
    gerar_grafico_validacao(modelo)
    gerar_grafico_matriz_confusao(avaliacao["matriz"])
    gerar_grafico_comparacao_acuracia(acuracias_folds)

    print("Salvando modelo e scaler...")
    salvar_modelo(modelo, scaler, avaliacao, colunas_entrada, df)

    print("Realizando predição de exemplo...")
    exemplo, classe_prevista, classe_real, probabilidades = testar_predicao_exemplo(
        modelo, scaler, df
    )

    print("Gerando relatório...")
    gerar_relatorio(
        df, modelo, avaliacao, exemplo, classe_prevista, classe_real, probabilidades
    )

    print()
    print("Redes Neurais finalizadas com sucesso!")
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
    print(f"Épocas executadas (modelo final): {modelo.n_iter_}")
    print()
    print("Predição de exemplo (Apollo 17):")
    print(exemplo)
    print(f"Viabilidade prevista: {classe_prevista}")
    print(f"Viabilidade real:     {classe_real}")
    print()
    print("Probabilidades por classe:")
    print(f"NAO_VIAVEL: {probabilidades[0]:.4f}")
    print(f"VIAVEL:     {probabilidades[1]:.4f}")
    print()
    print("Arquivos salvos em:")
    print(PASTA_RESULTADOS)


if __name__ == "__main__":
    main()
