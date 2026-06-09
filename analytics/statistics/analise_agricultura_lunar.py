"""Analise estatistica dos dados de agricultura em regolito lunar."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
DADOS = RAIZ / "data" / "agricultura_espacial"
SAIDA = Path(__file__).resolve().parent / "resultados_agricultura_lunar"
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
CORES = {
    "JSC1A": "#455a64",
    "APOLLO_11": "#d84315",
    "APOLLO_12": "#f9a825",
    "APOLLO_17": "#1565c0",
}
OXIDOS_APOLLO = [
    "SiO2",
    "TiO2",
    "Al2O3",
    "Cr2O3",
    "FeO",
    "MnO",
    "MgO",
    "CaO",
    "Na2O",
    "K2O",
    "P2O5",
]


def carregar_dados():
    crescimento = pd.read_csv(DADOS / "crescimento_arabidopsis_lunar.csv")
    composicao = pd.read_csv(DADOS / "composicao_substratos.csv")
    apollo17 = pd.read_csv(DADOS / "apollo17_geoquimica_normalizada.csv")
    genes = pd.read_csv(DADOS / "resumo_genes_morfologia.csv")
    return crescimento, composicao, apollo17, genes


def calcular_crescimento(crescimento):
    resumo = (
        crescimento.groupby(["substrato_id", "dia_experimento"])["diametro_roseta_mm"]
        .agg(media_mm="mean", dp_mm="std", minimo_mm="min", maximo_mm="max", n="size")
        .reset_index()
    )
    resumo["cv_pct"] = 100 * resumo["dp_mm"] / resumo["media_mm"]

    trajetorias = []
    for (substrato, placa), grupo in crescimento.groupby(["substrato_id", "placa"]):
        serie = grupo.set_index("dia_experimento")["diametro_roseta_mm"].sort_index()
        serie = serie.reindex(range(4, 21)).interpolate()
        trajetorias.append(
            {
                "substrato_id": substrato,
                "placa": placa,
                "area_sob_curva_mm_dia": np.trapezoid(serie.values, serie.index),
                "diametro_dia20_mm": serie.loc[20],
                "crescimento_dia4_dia20_mm": serie.loc[20] - serie.loc[4],
            }
        )
    auc = pd.DataFrame(trajetorias)
    return resumo, auc


def resumir_apollo17(apollo17):
    amostras = apollo17[apollo17["registro_amostra_apollo17"]].copy()
    registros = []
    for oxido in OXIDOS_APOLLO:
        serie = pd.to_numeric(amostras[oxido], errors="coerce").dropna()
        registros.append(
            {
                "oxido": oxido,
                "n": len(serie),
                "media_pct": serie.mean(),
                "dp_pct": serie.std(),
                "mediana_pct": serie.median(),
                "minimo_pct": serie.min(),
                "maximo_pct": serie.max(),
            }
        )
    return pd.DataFrame(registros)


def gerar_graficos(crescimento, resumo, composicao, genes):
    plt.figure(figsize=(10, 6))
    for substrato, grupo in resumo.groupby("substrato_id"):
        plt.plot(
            grupo["dia_experimento"],
            grupo["media_mm"],
            marker="o",
            color=CORES[substrato],
            label=substrato,
        )
        plt.fill_between(
            grupo["dia_experimento"],
            grupo["media_mm"] - grupo["dp_mm"],
            grupo["media_mm"] + grupo["dp_mm"],
            color=CORES[substrato],
            alpha=0.15,
        )
    plt.title("Desenvolvimento da roseta de Arabidopsis")
    plt.xlabel("Dia do experimento")
    plt.ylabel("Diametro medio da roseta (mm)")
    plt.legend()
    plt.grid(alpha=0.25)
    plt.tight_layout()
    plt.savefig(SAIDA / "curvas_crescimento.png", dpi=220)
    plt.close()

    final = crescimento[crescimento["dia_experimento"].eq(20)]
    ordem = ["JSC1A", "APOLLO_11", "APOLLO_12", "APOLLO_17"]
    dados = [final.loc[final["substrato_id"].eq(item), "diametro_roseta_mm"] for item in ordem]
    plt.figure(figsize=(9, 5))
    plt.boxplot(dados, tick_labels=ordem)
    plt.ylabel("Diametro no dia 20 (mm)")
    plt.title("Variabilidade final por substrato")
    plt.grid(axis="y", alpha=0.25)
    plt.tight_layout()
    plt.savefig(SAIDA / "diametro_dia20_boxplot.png", dpi=220)
    plt.close()

    matriz = composicao.set_index("substrato_id")[OXIDOS]
    normalizada = (matriz - matriz.min()) / (matriz.max() - matriz.min())
    plt.figure(figsize=(11, 4.5))
    plt.imshow(normalizada.fillna(0), aspect="auto", cmap="viridis")
    plt.colorbar(label="Escala relativa entre substratos")
    plt.xticks(range(len(OXIDOS)), [item[:-4].upper() for item in OXIDOS], rotation=45)
    plt.yticks(range(len(matriz)), matriz.index)
    plt.title("Assinatura quimica dos substratos")
    plt.tight_layout()
    plt.savefig(SAIDA / "composicao_substratos.png", dpi=220)
    plt.close()

    plt.figure(figsize=(8, 5))
    x = np.arange(len(genes))
    base = np.zeros(len(genes))
    for coluna, rotulo in (
        ("genes_ros", "ROS"),
        ("genes_sal", "Sal"),
        ("genes_metal", "Metal"),
        ("genes_calor", "Calor"),
    ):
        plt.bar(x, genes[coluna], bottom=base, label=rotulo)
        base += genes[coluna].to_numpy()
    plt.xticks(x, genes["fenotipo"])
    plt.ylabel("Anotacoes de genes de estresse")
    plt.title("Resposta molecular por severidade morfologica")
    plt.legend()
    plt.tight_layout()
    plt.savefig(SAIDA / "genes_estresse.png", dpi=220)
    plt.close()


def gerar_relatorio(crescimento, auc, apollo_resumo, genes):
    final = (
        crescimento[crescimento["dia_experimento"].eq(20)]
        .groupby("substrato_id")["diametro_roseta_mm"]
        .agg(["mean", "std"])
    )
    controle = final.loc["JSC1A", "mean"]
    auc_resumo = auc.groupby("substrato_id")["area_sob_curva_mm_dia"].mean()
    texto = f"""RELATORIO ESTATISTICO - AGRICULTURA LUNAR
================================================

Escopo
------
Especie: Arabidopsis thaliana Columbia-0.
Ambiente: habitat terrestre controlado, com regolito Apollo ou simulante JSC-1A.
Janela observada: dias 4 a 20; o dia 13 nao possui fotografia e foi interpolado
somente para calcular a area sob a curva.

Principais resultados no dia 20
-------------------------------
JSC-1A: {final.loc["JSC1A", "mean"]:.2f} +/- {final.loc["JSC1A", "std"]:.2f} mm.
Apollo 11: {final.loc["APOLLO_11", "mean"]:.2f} +/- {final.loc["APOLLO_11", "std"]:.2f} mm
({100 * final.loc["APOLLO_11", "mean"] / controle:.1f}% do controle).
Apollo 12: {final.loc["APOLLO_12", "mean"]:.2f} +/- {final.loc["APOLLO_12", "std"]:.2f} mm
({100 * final.loc["APOLLO_12", "mean"] / controle:.1f}% do controle).
Apollo 17: {final.loc["APOLLO_17", "mean"]:.2f} +/- {final.loc["APOLLO_17", "std"]:.2f} mm
({100 * final.loc["APOLLO_17", "mean"] / controle:.1f}% do controle).

Area media sob a curva (mm.dia)
-------------------------------
{auc_resumo.to_string()}

Transcriptomica
---------------
{genes.to_string(index=False)}

Referencia geoquimica Apollo 17
-------------------------------
Foram normalizados {len(apollo_resumo)} oxidos. A planilha ampla da missao nao
identifica a amostra de plantio 70051 e, por isso, foi usada somente como
referencia descritiva. A composicao vinculada ao modelo vem da tabela quimica
suplementar especifica dos substratos.

Limites de interpretacao
------------------------
Ha quatro placas experimentais e uma planta por poco de regolito Apollo. O
controle JSC-1A no CSV esta agregado por placa. Os resultados sao associativos,
nao demonstram causalidade entre um oxido isolado e o crescimento. Nao ha dados
para outras especies, outros planetas, dias posteriores ao 20, vacuo lunar,
radiacao, CO2 ou gravidade lunar durante o cultivo.
"""
    (SAIDA / "relatorio_agricultura_lunar.txt").write_text(texto, encoding="utf-8")


def main():
    SAIDA.mkdir(parents=True, exist_ok=True)
    crescimento, composicao, apollo17, genes = carregar_dados()
    resumo, auc = calcular_crescimento(crescimento)
    apollo_resumo = resumir_apollo17(apollo17)

    resumo.to_csv(SAIDA / "crescimento_descritivo.csv", index=False)
    auc.to_csv(SAIDA / "trajetorias_area_sob_curva.csv", index=False)
    apollo_resumo.to_csv(SAIDA / "apollo17_geoquimica_descritiva.csv", index=False)
    gerar_graficos(crescimento, resumo, composicao, genes)
    gerar_relatorio(crescimento, auc, apollo_resumo, genes)
    print(f"Analise de agricultura lunar salva em: {SAIDA}")


if __name__ == "__main__":
    main()
