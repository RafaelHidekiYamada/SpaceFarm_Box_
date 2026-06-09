import hashlib
from datetime import datetime, timezone
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import requests

# ============================================================
# SpaceFarm Box — Etapa 9
# OSINT: Coleta de clima espacial durante experimento lunar
# Fonte: NASA DONKI API (dados públicos, sem autenticação)
# ============================================================

DATA_INICIO = "2021-05-01"
DATA_FIM = "2021-07-31"
API_KEY = "DEMO_KEY"
DONKI_BASE = "https://api.nasa.gov/DONKI"
TIMEOUT_SEGUNDOS = 15

PASTA_SCRIPT = Path(__file__).resolve().parent
PASTA_PROJETO = PASTA_SCRIPT.parent
PASTA_RESULTADOS = PASTA_SCRIPT / "resultados_osint"

ARQUIVO_EXPERIMENTO = (
    PASTA_PROJETO / "data" / "agricultura_espacial" / "crescimento_arabidopsis_lunar.csv"
)
ARQUIVO_EVENTOS = PASTA_RESULTADOS / "eventos_solares.csv"
ARQUIVO_CRUZAMENTO = PASTA_RESULTADOS / "cruzamento_experimento_solar.csv"
ARQUIVO_RELATORIO = PASTA_RESULTADOS / "relatorio_osint.txt"
GRAFICO = PASTA_RESULTADOS / "timeline_eventos_solares.png"

# Fallback usado se a API falhar ou retornar lista vazia
FALLBACK_EVENTOS = [
    {
        "data": "2021-05-22",
        "tipo": "FLR",
        "intensidade": "M1.2",
        "descricao": "Explosão solar classe M no quadrante noroeste",
        "fonte": "FALLBACK_DEMONSTRACAO",
    },
    {
        "data": "2021-06-10",
        "tipo": "FLR",
        "intensidade": "C3.7",
        "descricao": "Explosão solar classe C — baixa intensidade",
        "fonte": "FALLBACK_DEMONSTRACAO",
    },
    {
        "data": "2021-07-03",
        "tipo": "SEP",
        "intensidade": "N/A",
        "descricao": "Partículas energéticas solares — evento menor",
        "fonte": "FALLBACK_DEMONSTRACAO",
    },
]


# ---------------------------------------------------------------------------
# Coleta
# ---------------------------------------------------------------------------

def _requisitar_donki(endpoint: str) -> list[dict]:
    """Faz GET na DONKI API e retorna lista de eventos. Retorna [] em caso de erro."""
    url = f"{DONKI_BASE}/{endpoint}"
    params = {"startDate": DATA_INICIO, "endDate": DATA_FIM, "api_key": API_KEY}
    try:
        resposta = requests.get(url, params=params, timeout=TIMEOUT_SEGUNDOS)
        resposta.raise_for_status()
        dados = resposta.json()
        if isinstance(dados, list):
            return dados
        return []
    except Exception as erro:
        print(f"  [AVISO] Falha ao consultar {endpoint}: {erro}")
        return []


def coletar_eventos_donki() -> tuple[list[dict], list[dict], bool]:
    """
    Coleta eventos FLR e SEP da NASA DONKI API.
    Retorna (flr, sep, usou_fallback).
    Se ambos retornarem vazio, ativa o fallback.
    """
    print("Consultando NASA DONKI API...")
    flr_bruto = _requisitar_donki("FLR")
    sep_bruto = _requisitar_donki("SEP")

    if not flr_bruto and not sep_bruto:
        print("  [AVISO] API retornou listas vazias — ativando FALLBACK_DEMONSTRACAO.")
        return [], [], True

    return flr_bruto, sep_bruto, False


# ---------------------------------------------------------------------------
# Organização
# ---------------------------------------------------------------------------

def _parsear_data(texto: str) -> str:
    """Extrai YYYY-MM-DD de timestamps no formato '2021-05-22T10:00Z' ou similar."""
    if not texto:
        return ""
    return str(texto)[:10]


def organizar_flr(flr_bruto: list[dict]) -> list[dict]:
    eventos = []
    for ev in flr_bruto:
        data = _parsear_data(ev.get("beginTime") or ev.get("peakTime", ""))
        if not data:
            continue
        eventos.append({
            "data": data,
            "tipo": "FLR",
            "intensidade": ev.get("classType", "N/A"),
            "descricao": f"Explosão solar — loc: {ev.get('sourceLocation', 'N/A')}",
            "fonte": "NASA_DONKI",
        })
    return eventos


def organizar_sep(sep_bruto: list[dict]) -> list[dict]:
    eventos = []
    for ev in sep_bruto:
        data = _parsear_data(ev.get("eventTime", ""))
        if not data:
            continue
        instrumentos = ev.get("instruments") or []
        nomes = ", ".join(i.get("displayName", "") for i in instrumentos if i) or "N/A"
        eventos.append({
            "data": data,
            "tipo": "SEP",
            "intensidade": "N/A",
            "descricao": f"Partículas energéticas — instrumentos: {nomes}",
            "fonte": "NASA_DONKI",
        })
    return eventos


def montar_dataframe(flr_bruto: list[dict], sep_bruto: list[dict], usar_fallback: bool) -> pd.DataFrame:
    if usar_fallback:
        return pd.DataFrame(FALLBACK_EVENTOS)

    eventos = organizar_flr(flr_bruto) + organizar_sep(sep_bruto)

    if not eventos:
        print("  [AVISO] Nenhum evento válido após organização — ativando FALLBACK_DEMONSTRACAO.")
        return pd.DataFrame(FALLBACK_EVENTOS)

    df = pd.DataFrame(eventos)
    df["data"] = pd.to_datetime(df["data"])
    df = df.sort_values("data").reset_index(drop=True)
    df["data"] = df["data"].dt.strftime("%Y-%m-%d")
    return df


# ---------------------------------------------------------------------------
# Cruzamento com o experimento
# ---------------------------------------------------------------------------

def carregar_datas_experimento() -> list[str]:
    """Retorna lista de datas únicas do experimento (YYYY-MM-DD)."""
    df = pd.read_csv(ARQUIVO_EXPERIMENTO)
    return sorted(df["data_medicao"].unique().tolist())


def cruzar_com_experimento(df_eventos: pd.DataFrame, datas_experimento: list[str]) -> pd.DataFrame:
    """
    Retorna apenas os eventos cujas datas coincidem com os dias do experimento.
    Coincidência = mesma data (YYYY-MM-DD).
    """
    df = df_eventos.copy()
    df["data_str"] = df["data"].astype(str).str[:10]
    cruzados = df[df["data_str"].isin(datas_experimento)].copy()
    cruzados = cruzados.drop(columns=["data_str"])
    return cruzados.reset_index(drop=True)


# ---------------------------------------------------------------------------
# Gráfico
# ---------------------------------------------------------------------------

def gerar_grafico(df_eventos: pd.DataFrame, datas_experimento: list[str]) -> None:
    fig, ax = plt.subplots(figsize=(12, 5))

    # Linha do tempo do experimento
    datas_exp_dt = pd.to_datetime(datas_experimento)
    for d in datas_exp_dt:
        ax.axvline(d, color="steelblue", alpha=0.25, linewidth=1)

    # Eventos solares
    cores = {"FLR": "orangered", "SEP": "purple"}
    marcadores = {"FLR": "^", "SEP": "D"}
    usou_fallback = "FALLBACK_DEMONSTRACAO" in df_eventos["fonte"].values

    for tipo in ["FLR", "SEP"]:
        subset = df_eventos[df_eventos["tipo"] == tipo]
        if subset.empty:
            continue
        try:
            datas_dt = pd.to_datetime(subset["data"])
        except Exception:
            continue
        label = f"{tipo} ({'FALLBACK' if usou_fallback else 'DONKI'})"
        ax.scatter(
            datas_dt,
            [1] * len(datas_dt),
            color=cores[tipo],
            marker=marcadores[tipo],
            s=80,
            label=label,
            zorder=5,
        )
        # Anotações de intensidade
        for data_pt, intens in zip(datas_dt, subset["intensidade"]):
            if intens and intens != "N/A":
                ax.annotate(
                    intens,
                    (data_pt, 1),
                    textcoords="offset points",
                    xytext=(0, 10),
                    fontsize=7,
                    ha="center",
                    color=cores[tipo],
                )

    ax.set_yticks([])
    ax.set_xlabel("Data")
    ax.set_title(
        "Eventos de Clima Espacial × Dias do Experimento Lunar\n"
        f"(barras azuis = dias de medição | período: {DATA_INICIO} a {DATA_FIM})"
    )
    ax.legend(loc="upper right")
    ax.tick_params(axis="x", rotation=30)
    plt.tight_layout()
    plt.savefig(GRAFICO, dpi=300)
    plt.close()


# ---------------------------------------------------------------------------
# Persistência e hash
# ---------------------------------------------------------------------------

def salvar_csv(df_eventos: pd.DataFrame, df_cruzamento: pd.DataFrame) -> None:
    df_eventos.to_csv(ARQUIVO_EVENTOS, index=False, encoding="utf-8")
    df_cruzamento.to_csv(ARQUIVO_CRUZAMENTO, index=False, encoding="utf-8")


def calcular_hash(caminho: Path) -> str:
    sha = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(65536), b""):
            sha.update(bloco)
    return sha.hexdigest()


# ---------------------------------------------------------------------------
# Relatório / print
# ---------------------------------------------------------------------------

def _formatar_tabela(df: pd.DataFrame) -> str:
    if df.empty:
        return "  (nenhum evento no período)"
    colunas = ["data", "tipo", "intensidade", "fonte"]
    colunas = [c for c in colunas if c in df.columns]
    linhas = []
    cab = "  " + "  ".join(f"{c:<14}" for c in colunas)
    linhas.append(cab)
    linhas.append("  " + "-" * (len(cab) - 2))
    for _, row in df.iterrows():
        linhas.append("  " + "  ".join(f"{str(row[c]):<14}" for c in colunas))
    return "\n".join(linhas)


def imprimir_e_salvar_relatorio(
    df_eventos: pd.DataFrame,
    df_cruzamento: pd.DataFrame,
    datas_experimento: list[str],
    hash_arquivo: str,
    usou_fallback: bool,
) -> None:
    n_flr = int((df_eventos["tipo"] == "FLR").sum())
    n_sep = int((df_eventos["tipo"] == "SEP").sum())
    fonte_label = "FALLBACK_DEMONSTRACAO" if usou_fallback else "NASA DONKI API"

    linhas = [
        "",
        "=" * 62,
        "OSINT SpaceFarm Box — Clima Espacial durante experimento lunar",
        "=" * 62,
        f"Fonte dos dados : {fonte_label}",
        f"Período consultado: {DATA_INICIO} a {DATA_FIM}",
        f"Gerado em (UTC) : {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')}",
        f"Eventos FLR coletados: {n_flr}",
        f"Eventos SEP coletados: {n_sep}",
        "",
        "--- Todos os eventos coletados ---",
        _formatar_tabela(df_eventos),
        "",
        "=" * 62,
        "Cruzamento com dias do experimento (Paul et al. 2022)",
        "=" * 62,
        f"Dias de medição no experimento: {len(datas_experimento)}",
        f"  De {datas_experimento[0]} a {datas_experimento[-1]}",
        f"Eventos solares coincidindo com dias de medição: {len(df_cruzamento)}",
        "",
    ]

    if df_cruzamento.empty:
        linhas.append("  Nenhum evento solar nas datas exatas de medição.")
        linhas.append("  Isso indica janela experimental sem incidentes registrados")
        linhas.append("  nos endpoints FLR e SEP para os dias de coleta de dados.")
    else:
        linhas.append(_formatar_tabela(df_cruzamento))

    linhas += [
        "",
        "=" * 62,
        f"Hash SHA-256 do arquivo salvo: {hash_arquivo}",
        f"Arquivo: {ARQUIVO_EVENTOS.name}",
        "=" * 62,
        "",
    ]

    if usou_fallback:
        linhas.insert(3, "[AVISO] Dados reais indisponíveis — usando FALLBACK_DEMONSTRACAO")

    texto = "\n".join(linhas)
    print(texto)
    ARQUIVO_RELATORIO.write_text(texto, encoding="utf-8")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    PASTA_RESULTADOS.mkdir(parents=True, exist_ok=True)

    # 1. Coleta
    flr_bruto, sep_bruto, usar_fallback = coletar_eventos_donki()

    # 2. Organização
    df_eventos = montar_dataframe(flr_bruto, sep_bruto, usar_fallback)

    # 3. Cruzamento
    datas_experimento = carregar_datas_experimento()
    df_cruzamento = cruzar_com_experimento(df_eventos, datas_experimento)

    # 4. Persistência
    salvar_csv(df_eventos, df_cruzamento)
    hash_csv = calcular_hash(ARQUIVO_EVENTOS)

    # 5. Gráfico
    gerar_grafico(df_eventos, datas_experimento)

    # 6. Relatório
    imprimir_e_salvar_relatorio(
        df_eventos, df_cruzamento, datas_experimento, hash_csv, usar_fallback
    )

    print(f"Arquivos salvos em: {PASTA_RESULTADOS}")
    print(f"  - {ARQUIVO_EVENTOS.name}")
    print(f"  - {ARQUIVO_CRUZAMENTO.name}")
    print(f"  - {ARQUIVO_RELATORIO.name}")
    print(f"  - {GRAFICO.name}")


if __name__ == "__main__":
    main()
