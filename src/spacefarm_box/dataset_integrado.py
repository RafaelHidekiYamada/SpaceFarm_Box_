"""Carga e classificacao do dataset lunar integrado do SpaceFarm Box."""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

CAMINHO_DATASET_PADRAO = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "integrated_dataset"
    / "spacefarm_dataset_lunar_plant_integrado.json"
)

GRUPOS_INTEGRADOS = (
    "EARTH_CONTROL_1G",
    "ISS_MICROGRAVITY_ARABIDOPSIS_REFERENCE",
    "LUNAR_HABITAT_0_165G_INTEGRATED",
)

LIMITES_RISCO_INTEGRADO = {
    "external_radiation_dose_msv_day": ((0.0, 1.3), (0.0, 2.0)),
    "greenhouse_internal_dose_msv_day": ((0.0, 0.5), (0.0, 0.8)),
    "radiation_shielding_transmission_pct": ((0.0, 40.0), (0.0, 60.0)),
    "internal_pressure_kpa": ((95.0, 105.0), (90.0, 110.0)),
    "internal_o2_pct": ((20.0, 23.0), (18.0, 24.0)),
    "internal_co2_ppm": ((600.0, 1500.0), (350.0, 5000.0)),
    "internal_humidity_pct": ((40.0, 70.0), (30.0, 80.0)),
    "dust_activity_index_0_1": ((0.0, 0.45), (0.0, 0.7)),
    "water_transport_efficiency_index": ((0.76, 1.1), (0.65, 1.2)),
    "nutrient_transport_efficiency_index": ((0.79, 1.1), (0.65, 1.2)),
    "growth_vs_earth_control_pct": ((80.0, 115.0), (65.0, 130.0)),
}


def carregar_dataset_integrado(caminho: str | Path | None = None) -> list[dict[str, Any]]:
    """Carrega o JSON integrado e valida sua estrutura minima."""

    destino = Path(caminho) if caminho is not None else CAMINHO_DATASET_PADRAO
    registros = json.loads(destino.read_text(encoding="utf-8"))
    if not isinstance(registros, list) or not registros:
        raise ValueError("O dataset integrado deve conter uma lista nao vazia.")

    obrigatorios = {
        "record_id",
        "mission_day",
        "organism",
        "condition_group",
        *LIMITES_RISCO_INTEGRADO,
    }
    for indice, registro in enumerate(registros):
        if not isinstance(registro, dict):
            raise ValueError(f"Registro {indice} nao e um objeto JSON.")
        ausentes = obrigatorios.difference(registro)
        if ausentes:
            raise ValueError(
                f"Registro {indice} sem campos obrigatorios: {', '.join(sorted(ausentes))}."
            )
    return registros


def selecionar_registro_integrado(
    registros: Sequence[Mapping[str, Any]],
    grupo: str,
    dia: int | float,
) -> dict[str, Any]:
    """Seleciona o registro do grupo com dia de missao mais proximo."""

    grupo_normalizado = str(grupo).strip().upper()
    if grupo_normalizado not in GRUPOS_INTEGRADOS:
        raise ValueError(f"Grupo integrado invalido: {grupo}.")
    candidatos = [
        registro
        for registro in registros
        if str(registro.get("condition_group", "")).upper() == grupo_normalizado
    ]
    if not candidatos:
        raise ValueError(f"Nenhum registro encontrado para {grupo_normalizado}.")
    alvo = max(1.0, float(dia))
    selecionado = min(candidatos, key=lambda item: abs(float(item["mission_day"]) - alvo))
    return dict(selecionado)


def _nivel_variavel(valor: Any, normal: tuple[float, float], critico: tuple[float, float]) -> str:
    try:
        numero = float(valor)
    except (TypeError, ValueError):
        return "INDISPONIVEL"
    if not critico[0] <= numero <= critico[1]:
        return "CRITICO"
    if not normal[0] <= numero <= normal[1]:
        return "ATENCAO"
    return "NORMAL"


def avaliar_risco_integrado(registro: Mapping[str, Any]) -> dict[str, Any]:
    """Avalia radiacao, atmosfera, poeira, transporte e crescimento."""

    niveis = {
        campo: _nivel_variavel(registro.get(campo), normal, critico)
        for campo, (normal, critico) in LIMITES_RISCO_INTEGRADO.items()
    }
    disponiveis = [nivel for nivel in niveis.values() if nivel != "INDISPONIVEL"]
    criticos = disponiveis.count("CRITICO")
    atencoes = disponiveis.count("ATENCAO")
    risco = (
        "CRITICO"
        if criticos or atencoes >= 2
        else "ATENCAO"
        if atencoes == 1
        else "NORMAL"
    )
    return {
        "risco": risco,
        "criticos": criticos,
        "atencoes": atencoes,
        "variaveis": niveis,
    }


def classificar_risco_integrado(registro: Mapping[str, Any]) -> str:
    """Retorna apenas NORMAL, ATENCAO ou CRITICO."""

    return avaliar_risco_integrado(registro)["risco"]
