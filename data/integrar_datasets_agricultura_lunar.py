"""Integra os datasets de regolito lunar e crescimento de Arabidopsis."""

import csv
import hashlib
import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

PASTA_PROJETO = Path(__file__).resolve().parent.parent
PASTA_FONTES = PASTA_PROJETO / "data" / "fontes" / "agricultura_lunar"
PASTA_SAIDA = PASTA_PROJETO / "data" / "agricultura_espacial"

ARQUIVO_MEDICOES = PASTA_FONTES / "medicoes_individuos.csv"
ARQUIVO_COMPOSICAO = PASTA_FONTES / "composicao_regolito.csv"
ARQUIVO_GENES_COORDENADOS = PASTA_FONTES / "genes_coordenados_fig3_fig4.csv"
ARQUIVO_GENES_MORFOLOGIA = PASTA_FONTES / "genes_morfologia.csv"
ARQUIVO_APOLLO17 = PASTA_FONTES / "apollo17_geoquimica.xlsx"

COLUNAS_OXIDOS = [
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

SUBSTRATOS = {
    "JSC1A": {
        "nome": "JSC-1A",
        "amostra": "JSC-1A",
        "missao": None,
        "tipo_material": "SIMULANTE_LUNAR_TERRESTRE",
        "maturidade": "NAO_APLICAVEL",
        "maturidade_ordem": 0,
        "hidrofobico_inicial": False,
        "degs_sitio_dia20": 0,
    },
    "APOLLO_11": {
        "nome": "Apollo 11",
        "amostra": "10084",
        "missao": "Apollo 11",
        "tipo_material": "REGOLITO_LUNAR_REAL",
        "maturidade": "MADURO",
        "maturidade_ordem": 3,
        "hidrofobico_inicial": True,
        "degs_sitio_dia20": 465,
    },
    "APOLLO_12": {
        "nome": "Apollo 12",
        "amostra": "12070",
        "missao": "Apollo 12",
        "tipo_material": "REGOLITO_LUNAR_REAL",
        "maturidade": "SUBMADURO",
        "maturidade_ordem": 2,
        "hidrofobico_inicial": True,
        "degs_sitio_dia20": 265,
    },
    "APOLLO_17": {
        "nome": "Apollo 17",
        "amostra": "70051",
        "missao": "Apollo 17",
        "tipo_material": "REGOLITO_LUNAR_REAL",
        "maturidade": "IMATURO",
        "maturidade_ordem": 1,
        "hidrofobico_inicial": False,
        "degs_sitio_dia20": 113,
    },
}

COLUNA_PARA_SUBSTRATO = {
    "JSC1A-4": "JSC1A",
    "A11": "APOLLO_11",
    "A12": "APOLLO_12",
    "A17": "APOLLO_17",
}

# As cores da planilha suplementar original identificam as nove plantas usadas
# na análise transcriptômica por morfologia. A conversão para CSV removeu a cor.
FENOTIPOS_RNASEQ = {
    ("APOLLO_11", 2): "LARGE",
    ("APOLLO_11", 3): "LARGE",
    ("APOLLO_12", 2): "SMALL",
    ("APOLLO_12", 3): "SEVERE",
    ("APOLLO_12", 4): "SMALL",
    ("APOLLO_17", 1): "LARGE",
    ("APOLLO_17", 2): "SMALL",
    ("APOLLO_17", 3): "SEVERE",
    ("APOLLO_17", 4): "SEVERE",
}


def _numero(valor):
    if valor is None:
        return np.nan
    texto = str(valor).strip().replace(",", ".")
    if not texto or texto in {"—", "-", "Nao_Informado", "nan"}:
        return np.nan
    try:
        return float(texto)
    except ValueError:
        return np.nan


def _sha256(caminho):
    return hashlib.sha256(caminho.read_bytes()).hexdigest()


def _salvar_csv_atomico(df, caminho):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    temporario = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="",
            dir=caminho.parent,
            prefix=f".{caminho.stem}_",
            suffix=".tmp",
            delete=False,
        ) as arquivo:
            temporario = Path(arquivo.name)
            df.to_csv(arquivo, index=False)
        os.replace(temporario, caminho)
    finally:
        if temporario is not None and temporario.exists():
            temporario.unlink()


def _salvar_json_atomico(dados, caminho):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    temporario = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=caminho.parent,
            prefix=f".{caminho.stem}_",
            suffix=".tmp",
            delete=False,
        ) as arquivo:
            temporario = Path(arquivo.name)
            json.dump(dados, arquivo, indent=2, ensure_ascii=False)
            arquivo.write("\n")
        os.replace(temporario, caminho)
    finally:
        if temporario is not None and temporario.exists():
            temporario.unlink()


def carregar_composicao_regolito():
    with ARQUIVO_COMPOSICAO.open(encoding="cp1252", newline="") as arquivo:
        linhas = list(csv.reader(arquivo, delimiter=";"))

    substratos_fonte = [celula.strip() for celula in linhas[2][1:5]]
    mapa = {
        "Apollo 11": "APOLLO_11",
        "Apollo 12": "APOLLO_12",
        "Apollo 17": "APOLLO_17",
        "JSC-1A": "JSC1A",
    }
    registros = {mapa[nome]: {"substrato_id": mapa[nome]} for nome in substratos_fonte}

    for linha in linhas[3:]:
        oxido = linha[0].strip()
        if oxido not in COLUNAS_OXIDOS:
            continue
        for indice, nome in enumerate(substratos_fonte, start=1):
            registros[mapa[nome]][f"{oxido.lower()}_pct"] = _numero(linha[indice])

    df = pd.DataFrame(registros.values()).sort_values("substrato_id", ignore_index=True)
    return df


def carregar_medicoes(composicao):
    df = pd.read_csv(
        ARQUIVO_MEDICOES,
        sep=";",
        decimal=",",
        encoding="utf-8-sig",
        usecols=range(6),
    ).dropna(subset=["date"])

    df["data_medicao"] = pd.to_datetime(df["date"], dayfirst=True, errors="raise")
    df["placa"] = pd.to_numeric(df["plate"], errors="raise").astype(int)

    # A última fotografia corresponde ao dia 20, quando ocorreu a colheita.
    data_final = df["data_medicao"].max()
    df["dia_experimento"] = (df["data_medicao"] - data_final).dt.days + 20

    long = df.melt(
        id_vars=["data_medicao", "dia_experimento", "placa"],
        value_vars=list(COLUNA_PARA_SUBSTRATO),
        var_name="substrato_fonte",
        value_name="diametro_roseta_mm",
    )
    long["substrato_id"] = long["substrato_fonte"].map(COLUNA_PARA_SUBSTRATO)
    long["diametro_roseta_mm"] = pd.to_numeric(
        long["diametro_roseta_mm"],
        errors="raise",
    )

    for campo in (
        "nome",
        "amostra",
        "missao",
        "tipo_material",
        "maturidade",
        "maturidade_ordem",
        "hidrofobico_inicial",
        "degs_sitio_dia20",
    ):
        long[campo] = long["substrato_id"].map(
            {chave: valor[campo] for chave, valor in SUBSTRATOS.items()}
        )

    long["corpo_celeste_referencia"] = "LUA"
    long["semente_id"] = "ARABIDOPSIS_THALIANA_COL0"
    long["ambiente_experimental"] = "HABITAT_TERRESTRE_CONTROLADO"
    long["fenotipo_rnaseq"] = [
        FENOTIPOS_RNASEQ.get((substrato, placa))
        for substrato, placa in zip(long["substrato_id"], long["placa"], strict=True)
    ]
    long["controle_jsc_agregado_por_placa"] = long["substrato_id"].eq("JSC1A")

    long = long.merge(composicao, on="substrato_id", how="left", validate="many_to_one")
    if long["diametro_roseta_mm"].isna().any():
        raise ValueError("As medições contêm diâmetros ausentes.")
    if not long["dia_experimento"].between(4, 20).all():
        raise ValueError("O intervalo esperado das medições é do dia 4 ao dia 20.")

    ordem = [
        "data_medicao",
        "dia_experimento",
        "placa",
        "corpo_celeste_referencia",
        "ambiente_experimental",
        "semente_id",
        "substrato_id",
        "nome",
        "amostra",
        "missao",
        "tipo_material",
        "maturidade",
        "maturidade_ordem",
        "hidrofobico_inicial",
        "fenotipo_rnaseq",
        "controle_jsc_agregado_por_placa",
        "diametro_roseta_mm",
        "degs_sitio_dia20",
    ] + [f"{oxido.lower()}_pct" for oxido in COLUNAS_OXIDOS]
    return long[ordem].sort_values(
        ["dia_experimento", "substrato_id", "placa"],
        ignore_index=True,
    )


def carregar_genes_coordenados():
    with ARQUIVO_GENES_COORDENADOS.open(encoding="utf-8-sig", newline="") as arquivo:
        linhas = list(csv.reader(arquivo, delimiter=";"))

    sitio = []
    morfologia = []
    for linha in linhas[3:]:
        if linha[0].startswith("AT"):
            sitio.append(
                {
                    "gene_atg": linha[0].strip(),
                    "apollo_11_log2fc": _numero(linha[1]),
                    "apollo_12_log2fc": _numero(linha[2]),
                    "apollo_17_log2fc": _numero(linha[3]),
                    "descricao": linha[4].strip() or None,
                }
            )
        if linha[5].startswith("AT"):
            morfologia.append(
                {
                    "gene_atg": linha[5].strip(),
                    "large_log2fc": _numero(linha[6]),
                    "small_log2fc": _numero(linha[7]),
                    "severe_log2fc": _numero(linha[8]),
                    "descricao": linha[9].strip() or None,
                }
            )

    return pd.DataFrame(sitio), pd.DataFrame(morfologia).drop_duplicates("gene_atg")


def carregar_genes_morfologia():
    df = pd.read_csv(
        ARQUIVO_GENES_MORFOLOGIA,
        sep=";",
        decimal=",",
        encoding="utf-8-sig",
    ).rename(
        columns={
            "AtG": "gene_atg",
            "Large \n(blue)": "large_log2fc",
            "Small \n(green)": "small_log2fc",
            "Severe \n(yellow)": "severe_log2fc",
            "ROS": "estresse_ros",
            "SALT": "estresse_sal",
            "METAL": "estresse_metal",
            "HEAT": "estresse_calor",
            "Short Description": "descricao",
        }
    )
    for coluna in ("estresse_ros", "estresse_sal", "estresse_metal", "estresse_calor"):
        df[coluna] = df[coluna].notna()
    return df


def carregar_apollo17_geoquimica():
    df = pd.read_excel(ARQUIVO_APOLLO17, dtype=str)
    df = df.replace(
        {
            "Nao_Informado": np.nan,
            "—": np.nan,
            "— ": np.nan,
            "-": np.nan,
            "": np.nan,
        }
    )
    for coluna in COLUNAS_OXIDOS:
        df[coluna] = pd.to_numeric(
            df[coluna].astype("string").str.replace(",", ".", regex=False),
            errors="coerce",
        )
    df["registro_amostra_apollo17"] = df["Mission"].eq("A17")
    return df


def criar_perfis_substrato(crescimento, genes_sitio):
    final = (
        crescimento[crescimento["dia_experimento"].eq(20)]
        .groupby("substrato_id")["diametro_roseta_mm"]
        .agg(["mean", "std", "min", "max"])
    )
    media_controle = final.loc["JSC1A", "mean"]

    log2fc = {}
    for substrato, coluna in (
        ("APOLLO_11", "apollo_11_log2fc"),
        ("APOLLO_12", "apollo_12_log2fc"),
        ("APOLLO_17", "apollo_17_log2fc"),
    ):
        log2fc[substrato] = float(genes_sitio[coluna].abs().mean())

    registros = []
    max_degs = max(meta["degs_sitio_dia20"] for meta in SUBSTRATOS.values())
    for substrato, meta in SUBSTRATOS.items():
        reducao_crescimento = 1 - final.loc[substrato, "mean"] / media_controle
        componente_degs = meta["degs_sitio_dia20"] / max_degs
        indice_estresse = 0 if substrato == "JSC1A" else 100 * (
            0.6 * max(0, reducao_crescimento) + 0.4 * componente_degs
        )
        registros.append(
            {
                "substrato_id": substrato,
                **meta,
                "diametro_dia20_media_mm": final.loc[substrato, "mean"],
                "diametro_dia20_dp_mm": final.loc[substrato, "std"],
                "diametro_dia20_min_mm": final.loc[substrato, "min"],
                "diametro_dia20_max_mm": final.loc[substrato, "max"],
                "crescimento_relativo_controle_pct": (
                    100 * final.loc[substrato, "mean"] / media_controle
                ),
                "media_abs_log2fc_genes_coordenados": log2fc.get(substrato, 0),
                "indice_estresse_integrado_0_100": indice_estresse,
            }
        )
    return pd.DataFrame(registros)


def criar_resumo_genes_morfologia(genes):
    registros = []
    for fenotipo in ("large", "small", "severe"):
        coluna = f"{fenotipo}_log2fc"
        selecionados = genes[genes[coluna].notna()]
        registros.append(
            {
                "fenotipo": fenotipo.upper(),
                "genes_diferencialmente_expressos": len(selecionados),
                "media_abs_log2fc": selecionados[coluna].abs().mean(),
                "genes_ros": selecionados["estresse_ros"].sum(),
                "genes_sal": selecionados["estresse_sal"].sum(),
                "genes_metal": selecionados["estresse_metal"].sum(),
                "genes_calor": selecionados["estresse_calor"].sum(),
            }
        )
    return pd.DataFrame(registros)


def criar_catalogo(perfis):
    substratos = []
    for registro in perfis.to_dict(orient="records"):
        substratos.append(
            {
                "id": registro["substrato_id"],
                "nome": registro["nome"],
                "amostra": registro["amostra"],
                "tipo_material": registro["tipo_material"],
                "maturidade": registro["maturidade"],
                "indice_estresse_dia20": round(
                    registro["indice_estresse_integrado_0_100"],
                    2,
                ),
            }
        )

    return {
        "versao": "1.0.0",
        "corpos_celestes": [
            {
                "id": "LUA",
                "nome": "Lua",
                "tipo": "SATELITE_NATURAL",
                "modelo_disponivel": True,
                "gravidade_relativa_terra": 0.165,
                "temperatura_superficie_c_min": -173,
                "temperatura_superficie_c_max": 127,
                "atmosfera_externa": "EXOSFERA_MUITO_TENUE",
                "gases_principais_exosfera": ["HELIO", "NEONIO", "ARGONIO"],
                "pressao_externa_categoria": "QUASE_VACUO",
                "observacao": (
                    "A planta deve crescer em habitat pressurizado. Os dados do "
                    "experimento foram obtidos na Terra, não na superfície lunar."
                ),
            },
            {
                "id": "MARTE",
                "nome": "Marte",
                "modelo_disponivel": False,
                "motivo": "Os datasets fornecidos não contêm curvas de crescimento em Marte.",
            },
        ],
        "sementes": [
            {
                "id": "ARABIDOPSIS_THALIANA_COL0",
                "nome": "Arabidopsis thaliana Col-0",
                "modelo_disponivel": True,
                "dias_modelados": {"min": 0, "max": 20},
                "diametro_quantitativo_disponivel_a_partir_dia": 4,
            }
        ],
        "substratos": substratos,
        "habitat_esp_simulado": {
            "temperatura_interna_c_faixa": [18, 28],
            "umidade_ar_pct_faixa": [40, 70],
            "umidade_substrato_pct_faixa": [40, 70],
            "pressao_interna_hpa_faixa": [950, 1050],
            "co2_sensor_disponivel": False,
            "radiacao_sensor_disponivel": False,
            "nota": (
                "As faixas são guardrails do projeto SpaceFarm Box. O artigo não "
                "publicou séries temporais de temperatura, umidade, pressão ou CO2."
            ),
        },
        "fontes_cientificas": [
            {
                "titulo": (
                    "Plants grown in Apollo lunar regolith present "
                    "stress-associated transcriptomes"
                ),
                "doi": "10.1038/s42003-022-03334-8",
                "url": "https://www.nature.com/articles/s42003-022-03334-8",
            },
            {
                "titulo": "NASA Moon Facts",
                "url": "https://science.nasa.gov/moon/facts/",
            },
            {
                "titulo": "NASA - The Moon's Atmosphere",
                "url": "https://science.nasa.gov/moon/lunar-atmosphere/",
            },
        ],
    }


def integrar():
    arquivos = [
        ARQUIVO_MEDICOES,
        ARQUIVO_COMPOSICAO,
        ARQUIVO_GENES_COORDENADOS,
        ARQUIVO_GENES_MORFOLOGIA,
        ARQUIVO_APOLLO17,
    ]
    ausentes = [str(caminho) for caminho in arquivos if not caminho.is_file()]
    if ausentes:
        raise FileNotFoundError("Fontes ausentes:\n" + "\n".join(ausentes))

    composicao = carregar_composicao_regolito()
    crescimento = carregar_medicoes(composicao)
    genes_sitio, genes_coordenados_morfologia = carregar_genes_coordenados()
    genes_morfologia = carregar_genes_morfologia()
    apollo17 = carregar_apollo17_geoquimica()
    perfis = criar_perfis_substrato(crescimento, genes_sitio)
    resumo_morfologia = criar_resumo_genes_morfologia(genes_morfologia)
    catalogo = criar_catalogo(perfis)

    saidas = {
        "composicao_substratos.csv": composicao,
        "crescimento_arabidopsis_lunar.csv": crescimento,
        "genes_coordenados_sitio.csv": genes_sitio,
        "genes_coordenados_morfologia.csv": genes_coordenados_morfologia,
        "genes_morfologia_estresse.csv": genes_morfologia,
        "apollo17_geoquimica_normalizada.csv": apollo17,
        "perfis_substratos.csv": perfis,
        "resumo_genes_morfologia.csv": resumo_morfologia,
    }
    for nome, df in saidas.items():
        _salvar_csv_atomico(df, PASTA_SAIDA / nome)

    _salvar_json_atomico(catalogo, PASTA_SAIDA / "catalogo_frontend.json")
    proveniencia = {
        "gerado_em_utc": datetime.now(timezone.utc).isoformat(),
        "inferencia_dias": (
            "A data final foi mapeada para o dia 20, conforme a colheita "
            "descrita no artigo; assim, a primeira medição corresponde ao dia 4."
        ),
        "rotulos_fenotipo": (
            "Reconstruídos pelas cores da planilha suplementar original MOESM7."
        ),
        "fontes": [
            {
                "arquivo": caminho.name,
                "sha256": _sha256(caminho),
                "bytes": caminho.stat().st_size,
            }
            for caminho in arquivos
        ],
        "saidas": {
            nome: {
                "registros": len(df),
                "sha256": _sha256(PASTA_SAIDA / nome),
            }
            for nome, df in saidas.items()
        },
    }
    proveniencia["catalogo_sha256"] = _sha256(PASTA_SAIDA / "catalogo_frontend.json")
    _salvar_json_atomico(proveniencia, PASTA_SAIDA / "proveniencia.json")
    return saidas


def main():
    saidas = integrar()
    print("Integração dos datasets de agricultura lunar concluída.")
    for nome, df in saidas.items():
        print(f"- {nome}: {len(df)} registros")
    print(f"Arquivos salvos em: {PASTA_SAIDA}")


if __name__ == "__main__":
    main()
