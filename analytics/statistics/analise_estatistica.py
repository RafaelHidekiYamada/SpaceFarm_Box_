import textwrap
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages

# ============================================================
# SpaceFarm Box - Etapa 4
# Statistical Computing with Python
# Análise estatística do dataset real NASA POWER
# ============================================================

PASTA_PROJETO = Path(__file__).resolve().parents[2]
PASTA_DADOS = PASTA_PROJETO / "data"
PASTA_RESULTADOS = Path(__file__).resolve().parent / "resultados"

ARQUIVO_DATASET = PASTA_DADOS / "dataset_real_nasa_power.csv"

ARQUIVO_FREQ_DISCRETA = PASTA_RESULTADOS / "tabela_frequencia_discreta_risco.csv"
ARQUIVO_FREQ_CONTINUA = PASTA_RESULTADOS / "tabela_frequencia_continua_temperatura.csv"
ARQUIVO_ESTATISTICAS = PASTA_RESULTADOS / "medidas_estatisticas.csv"
ARQUIVO_RELATORIO = PASTA_RESULTADOS / "relatorio_estatistico_spacefarm_box.txt"
ARQUIVO_RELATORIO_PDF = PASTA_RESULTADOS / "relatorio_estatistico_spacefarm_box.pdf"

GRAFICO_RISCO = PASTA_RESULTADOS / "grafico_distribuicao_risco.png"
GRAFICO_TEMPERATURA = PASTA_RESULTADOS / "grafico_histograma_temperatura.png"

COLUNAS_OBRIGATORIAS = {
    "data",
    "temperatura",
    "umidade_ar",
    "pressao_hpa",
    "precipitacao",
    "risco_ambiental",
    "risco_codigo",
}
ORDEM_RISCO = ["NORMAL", "ATENCAO", "CRITICO"]


def carregar_dataset():
    """
    Carrega o dataset real da NASA POWER.
    """
    if not ARQUIVO_DATASET.exists():
        raise FileNotFoundError(
            f"Arquivo não encontrado: {ARQUIVO_DATASET}\n"
            "Verifique se o dataset_real_nasa_power.csv está dentro da pasta data."
        )

    df = pd.read_csv(ARQUIVO_DATASET)
    faltantes = COLUNAS_OBRIGATORIAS.difference(df.columns)
    if faltantes:
        raise ValueError(
            "Dataset sem colunas obrigatórias: " + ", ".join(sorted(faltantes))
        )
    if df.empty:
        raise ValueError("O dataset está vazio.")
    if df[list(COLUNAS_OBRIGATORIAS)].isna().any().any():
        raise ValueError("O dataset contém valores ausentes em colunas obrigatórias.")

    df["data"] = pd.to_datetime(df["data"], errors="raise")
    for coluna in ("temperatura", "umidade_ar", "pressao_hpa", "precipitacao"):
        df[coluna] = pd.to_numeric(df[coluna], errors="raise")

    riscos_invalidos = set(df["risco_ambiental"]).difference(ORDEM_RISCO)
    if riscos_invalidos:
        raise ValueError(
            "Dataset contém riscos inválidos: " + ", ".join(sorted(riscos_invalidos))
        )

    return df


def criar_tabela_frequencia_discreta(df):
    """
    Tabela de frequência para variável quantitativa discreta:
    risco_codigo (0=NORMAL, 1=ATENCAO, 2=CRITICO).
    """
    rotulos = {0: "NORMAL", 1: "ATENCAO", 2: "CRITICO"}
    contagem = df["risco_codigo"].value_counts().reindex(rotulos, fill_value=0)
    tabela = contagem.rename_axis("risco_codigo").reset_index(name="frequencia_absoluta")
    tabela["risco_ambiental"] = tabela["risco_codigo"].map(rotulos)

    tabela["frequencia_relativa"] = tabela["frequencia_absoluta"] / tabela["frequencia_absoluta"].sum()
    tabela["frequencia_percentual"] = tabela["frequencia_relativa"] * 100

    PASTA_RESULTADOS.mkdir(parents=True, exist_ok=True)
    tabela.to_csv(ARQUIVO_FREQ_DISCRETA, index=False, encoding="utf-8")

    return tabela


def criar_tabela_frequencia_continua(df):
    """
    Tabela de frequência para variável quantitativa contínua:
    temperatura.
    """
    temperatura = df["temperatura"]

    minimo = temperatura.min()
    maximo = temperatura.max()

    # Número de classes pela regra da raiz quadrada
    quantidade_classes = max(1, int(np.sqrt(len(df))))

    # Criação das faixas
    intervalos = pd.cut(
        temperatura,
        bins=quantidade_classes,
        include_lowest=True
    )

    tabela = intervalos.value_counts().sort_index().reset_index()
    tabela.columns = ["classe_temperatura", "frequencia_absoluta"]

    tabela["frequencia_relativa"] = tabela["frequencia_absoluta"] / tabela["frequencia_absoluta"].sum()
    tabela["frequencia_percentual"] = tabela["frequencia_relativa"] * 100

    tabela["classe_temperatura"] = tabela["classe_temperatura"].astype(str)

    PASTA_RESULTADOS.mkdir(parents=True, exist_ok=True)
    tabela.to_csv(ARQUIVO_FREQ_CONTINUA, index=False, encoding="utf-8")

    return tabela, minimo, maximo, quantidade_classes


def calcular_moda(serie):
    """
    Calcula a moda.
    Quando há mais de uma moda, retorna a primeira.
    """
    modas = serie.mode()

    if len(modas) == 0:
        return np.nan

    return modas.iloc[0]


def calcular_medidas_estatisticas(df):
    """
    Calcula medidas de tendência central, dispersão e separatrizes.
    """
    variaveis = [
        "temperatura",
        "umidade_ar",
        "pressao_hpa",
        "precipitacao"
    ]

    linhas = []

    for variavel in variaveis:
        serie = df[variavel]

        media = serie.mean()
        mediana = serie.median()
        moda = calcular_moda(serie)

        maximo = serie.max()
        minimo = serie.min()
        amplitude = maximo - minimo

        variancia = serie.var()
        desvio_padrao = serie.std()

        if media != 0:
            coeficiente_variacao = (desvio_padrao / media) * 100
        else:
            coeficiente_variacao = np.nan

        q1 = serie.quantile(0.25)
        q2 = serie.quantile(0.50)
        q3 = serie.quantile(0.75)

        linhas.append({
            "variavel": variavel,
            "media": media,
            "mediana": mediana,
            "moda": moda,
            "maximo": maximo,
            "minimo": minimo,
            "amplitude": amplitude,
            "variancia": variancia,
            "desvio_padrao": desvio_padrao,
            "coeficiente_variacao_percentual": coeficiente_variacao,
            "quartil_1": q1,
            "quartil_2": q2,
            "quartil_3": q3
        })

    tabela = pd.DataFrame(linhas)

    PASTA_RESULTADOS.mkdir(parents=True, exist_ok=True)
    tabela.to_csv(ARQUIVO_ESTATISTICAS, index=False, encoding="utf-8")

    return tabela


def gerar_grafico_distribuicao_risco(tabela_frequencia):
    """
    Gráfico de barras da distribuição dos níveis de risco.
    """
    plt.figure(figsize=(8, 5))
    cores = {"NORMAL": "#2e7d32", "ATENCAO": "#f9a825", "CRITICO": "#c62828"}
    plt.bar(
        tabela_frequencia["risco_ambiental"],
        tabela_frequencia["frequencia_absoluta"],
        color=[cores[risco] for risco in tabela_frequencia["risco_ambiental"]],
    )

    plt.title("Distribuição dos Níveis de Risco Ambiental")
    plt.xlabel("Nível de risco")
    plt.ylabel("Frequência absoluta")
    plt.grid(axis="y", alpha=0.3)

    plt.tight_layout()
    plt.savefig(GRAFICO_RISCO, dpi=300)
    plt.close()


def gerar_grafico_histograma_temperatura(df):
    """
    Histograma da temperatura.
    """
    plt.figure(figsize=(8, 5))
    plt.hist(
        df["temperatura"],
        bins=12,
        edgecolor="black",
        color="#1565c0",
        alpha=0.85,
    )

    plt.title("Distribuição da Temperatura Média Diária")
    plt.xlabel("Temperatura (°C)")
    plt.ylabel("Frequência")
    plt.grid(axis="y", alpha=0.3)

    plt.tight_layout()
    plt.savefig(GRAFICO_TEMPERATURA, dpi=300)
    plt.close()


def interpretar_resultados(df, tabela_freq_discreta, tabela_estatisticas):
    """
    Gera texto interpretativo para o relatório.
    """
    total_registros = len(df)

    risco_mais_frequente = tabela_freq_discreta.sort_values(
        "frequencia_absoluta",
        ascending=False
    ).iloc[0]["risco_ambiental"]

    qtd_critico = df[df["risco_ambiental"] == "CRITICO"].shape[0]
    percentual_critico = (qtd_critico / total_registros) * 100

    temp_media = df["temperatura"].mean()
    temp_min = df["temperatura"].min()
    temp_max = df["temperatura"].max()

    umidade_media = df["umidade_ar"].mean()
    pressao_media = df["pressao_hpa"].mean()
    precipitacao_media = df["precipitacao"].mean()

    texto = f"""
============================================================
RELATÓRIO ESTATÍSTICO — SPACEFARM BOX
============================================================

1. Base de Dados Utilizada

Foi utilizado o dataset real da NASA POWER, contendo dados ambientais diários da região de Guarulhos/SP. A base contém variáveis relacionadas à temperatura, umidade relativa do ar, pressão atmosférica e precipitação.

O objetivo da análise é compreender o comportamento das variáveis ambientais e transformar esses dados em informações úteis para o projeto SpaceFarm Box, que simula uma solução cognitiva de monitoramento ambiental para estufa lunar e regiões remotas da Terra.

Esta análise estatística disciplinar permanece vinculada à fonte real NASA POWER. Ela é complementar ao dataset lunar integrado do simulador, que combina referências reais com variáveis explicitamente modeladas. O dataset integrado não representa medições de uma estufa lunar real em operação.

Total de registros analisados: {total_registros}


2. Variável Quantitativa Discreta Analisada

A variável quantitativa discreta analisada foi risco_codigo, com os valores
inteiros 0 (NORMAL), 1 (ATENÇÃO) e 2 (CRÍTICO). O rótulo risco_ambiental foi
mantido na tabela apenas para facilitar a interpretação das categorias.

O risco mais frequente na base foi: {risco_mais_frequente}.

Quantidade de registros críticos: {qtd_critico}
Percentual de registros críticos: {percentual_critico:.2f}%

Essa informação é importante porque mostra a frequência de situações ambientais que poderiam exigir atenção ou intervenção do sistema SpaceFarm Box.


3. Variável Contínua Analisada

A variável contínua utilizada para tabela de frequência foi a temperatura.

Temperatura média: {temp_media:.2f} °C
Temperatura mínima: {temp_min:.2f} °C
Temperatura máxima: {temp_max:.2f} °C

A análise da temperatura permite observar a variação térmica da região e avaliar como mudanças ambientais poderiam afetar um sistema de monitoramento automatizado.


4. Medidas Descritivas

Foram calculadas medidas de tendência central, dispersão e separatrizes para as variáveis:

- Temperatura;
- Umidade relativa do ar;
- Pressão atmosférica;
- Precipitação.

Resumo geral:

Temperatura média: {temp_media:.2f} °C
Umidade média do ar: {umidade_media:.2f} %
Pressão média: {pressao_media:.2f} hPa
Precipitação média: {precipitacao_media:.2f} mm/dia


5. Interpretação Geral

A análise estatística mostra que os dados ambientais reais apresentam variações relevantes ao longo do período analisado. Essas variações justificam o uso de sistemas inteligentes de monitoramento, principalmente em ambientes onde a estabilidade ambiental é essencial.

No contexto do SpaceFarm Box, esses resultados ajudam a demonstrar como dados ambientais podem ser organizados, analisados e convertidos em inteligência acionável. Embora a base seja terrestre, ela funciona como referência real para validar a lógica do sistema e preparar os modelos de Machine Learning e Redes Neurais.

A classificação de risco permite identificar padrões ambientais e apoiar decisões preventivas. Registros classificados como ATENÇÃO indicam condições próximas aos limites definidos, enquanto registros CRÍTICOS representam situações que exigiriam alerta e possível acionamento de protocolos de segurança.


6. Arquivos Gerados

Foram gerados os seguintes arquivos:

- tabela_frequencia_discreta_risco.csv;
- tabela_frequencia_continua_temperatura.csv;
- medidas_estatisticas.csv;
- grafico_distribuicao_risco.png;
- grafico_histograma_temperatura.png;
- relatorio_estatistico_spacefarm_box.txt;
- relatorio_estatistico_spacefarm_box.pdf.

============================================================
"""

    return texto


def salvar_relatorio(texto):
    PASTA_RESULTADOS.mkdir(parents=True, exist_ok=True)
    ARQUIVO_RELATORIO.write_text(texto, encoding="utf-8")


def _adicionar_pagina_texto(pdf, titulo, texto):
    figura = plt.figure(figsize=(8.27, 11.69))
    figura.text(0.08, 0.95, titulo, fontsize=16, weight="bold", va="top")
    linhas = []
    for paragrafo in texto.splitlines():
        linhas.extend(textwrap.wrap(paragrafo, width=95) or [""])
    figura.text(
        0.08,
        0.91,
        "\n".join(linhas[:55]),
        fontsize=9,
        family="DejaVu Sans",
        va="top",
        linespacing=1.35,
    )
    figura.text(
        0.08,
        0.035,
        "Arthur Lins Ocanha RM 570110 | Lethícia Dias Pereira RM 571431 | "
        "Rafael Hideki Yamada RM 571041",
        fontsize=7,
    )
    pdf.savefig(figura)
    plt.close(figura)


def _adicionar_pagina_tabela(pdf, titulo, tabela, casas=3):
    exibicao = tabela.copy()
    for coluna in exibicao.select_dtypes(include="number"):
        exibicao[coluna] = exibicao[coluna].map(
            lambda valor: f"{valor:.{casas}f}" if pd.notna(valor) else ""
        )
    figura, eixo = plt.subplots(figsize=(11.69, 8.27))
    eixo.axis("off")
    eixo.set_title(titulo, fontsize=15, weight="bold", pad=18)
    tabela_plot = eixo.table(
        cellText=exibicao.values,
        colLabels=exibicao.columns,
        loc="center",
        cellLoc="center",
    )
    tabela_plot.auto_set_font_size(False)
    tabela_plot.set_fontsize(7)
    tabela_plot.scale(1, 1.35)
    pdf.savefig(figura, bbox_inches="tight")
    plt.close(figura)


def _adicionar_pagina_imagem(pdf, titulo, caminho):
    figura, eixo = plt.subplots(figsize=(11.69, 8.27))
    eixo.imshow(plt.imread(caminho))
    eixo.axis("off")
    eixo.set_title(titulo, fontsize=15, weight="bold", pad=18)
    pdf.savefig(figura, bbox_inches="tight")
    plt.close(figura)


def gerar_relatorio_pdf(
    texto,
    tabela_freq_discreta,
    tabela_freq_continua,
    tabela_estatisticas,
):
    """Gera o PDF exigido pela disciplina com texto, tabelas e gráficos."""
    with PdfPages(ARQUIVO_RELATORIO_PDF) as pdf:
        _adicionar_pagina_texto(
            pdf,
            "SpaceFarm Box - Relatório Estatístico",
            texto,
        )
        _adicionar_pagina_tabela(
            pdf,
            "Distribuição de frequência - risco_codigo",
            tabela_freq_discreta,
        )
        _adicionar_pagina_tabela(
            pdf,
            "Distribuição de frequência - temperatura",
            tabela_freq_continua,
        )
        _adicionar_pagina_tabela(
            pdf,
            "Medidas descritivas",
            tabela_estatisticas,
        )
        _adicionar_pagina_imagem(
            pdf,
            "Distribuição dos níveis de risco",
            GRAFICO_RISCO,
        )
        _adicionar_pagina_imagem(
            pdf,
            "Histograma da temperatura",
            GRAFICO_TEMPERATURA,
        )


def main():
    PASTA_RESULTADOS.mkdir(parents=True, exist_ok=True)

    print("Carregando dataset real da NASA POWER...")
    df = carregar_dataset()

    print("Gerando tabela de frequência discreta...")
    tabela_freq_discreta = criar_tabela_frequencia_discreta(df)

    print("Gerando tabela de frequência contínua...")
    tabela_freq_continua, minimo, maximo, quantidade_classes = criar_tabela_frequencia_continua(df)

    print("Calculando medidas estatísticas...")
    tabela_estatisticas = calcular_medidas_estatisticas(df)

    print("Gerando gráficos...")
    gerar_grafico_distribuicao_risco(tabela_freq_discreta)
    gerar_grafico_histograma_temperatura(df)

    print("Gerando relatório...")
    texto_relatorio = interpretar_resultados(
        df,
        tabela_freq_discreta,
        tabela_estatisticas
    )
    salvar_relatorio(texto_relatorio)
    gerar_relatorio_pdf(
        texto_relatorio,
        tabela_freq_discreta,
        tabela_freq_continua,
        tabela_estatisticas,
    )

    print()
    print("Análise estatística finalizada com sucesso!")
    print()
    print("Arquivos gerados em:")
    print(PASTA_RESULTADOS)
    print()
    print("Tabela de frequência discreta:")
    print(tabela_freq_discreta)
    print()
    print("Tabela de frequência contínua:")
    print(tabela_freq_continua.head())
    print()
    print("Medidas estatísticas:")
    print(tabela_estatisticas)


if __name__ == "__main__":
    main()
