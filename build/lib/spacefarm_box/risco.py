"""Regras canonicas de classificacao e validacao de leituras."""

from collections.abc import Mapping
from math import isfinite
from typing import Any

MODOS_VALIDOS = ("ESTUFA_LUNAR", "BASE_REMOTA_TERRA", "MODULO_TESTE")
RISCOS_VALIDOS = ("NORMAL", "ATENCAO", "CRITICO")
PRIORIDADE_RISCO = {"NORMAL": 0, "ATENCAO": 1, "CRITICO": 2}

LIMITES_ENTRADA = {
    "temperatura": (-50.0, 80.0),
    "umidade_ar": (0.0, 100.0),
    "umidade_solo": (0.0, 100.0),
    "pressao": (500.0, 1300.0),
}


def classificar_temperatura(temperatura: float) -> str:
    if temperatura < 15 or temperatura > 34:
        return "CRITICO"
    if temperatura < 18 or temperatura > 28:
        return "ATENCAO"
    return "NORMAL"


def classificar_umidade_ar(umidade_ar: float) -> str:
    if umidade_ar < 30 or umidade_ar > 80:
        return "CRITICO"
    if umidade_ar < 40 or umidade_ar > 70:
        return "ATENCAO"
    return "NORMAL"


def classificar_umidade_solo(umidade_solo: float) -> str:
    if umidade_solo < 25 or umidade_solo > 85:
        return "CRITICO"
    if umidade_solo < 40 or umidade_solo > 70:
        return "ATENCAO"
    return "NORMAL"


def classificar_pressao(pressao: float) -> str:
    if pressao < 900 or pressao > 1100:
        return "CRITICO"
    if pressao < 950 or pressao > 1050:
        return "ATENCAO"
    return "NORMAL"


def classificar_risco_estufa(
    temperatura: float,
    umidade_ar: float,
    umidade_solo: float,
    pressao: float,
) -> str:
    niveis = (
        classificar_temperatura(temperatura),
        classificar_umidade_ar(umidade_ar),
        classificar_umidade_solo(umidade_solo),
        classificar_pressao(pressao),
    )
    quantidade_atencao = niveis.count("ATENCAO")

    if "CRITICO" in niveis or quantidade_atencao >= 2:
        return "CRITICO"
    if quantidade_atencao == 1:
        return "ATENCAO"
    return "NORMAL"


def classificar_umidade_ar_terrestre(umidade_ar: float) -> str:
    if umidade_ar < 25 or umidade_ar > 90:
        return "CRITICO"
    if umidade_ar < 40 or umidade_ar > 80:
        return "ATENCAO"
    return "NORMAL"


def classificar_pressao_terrestre(pressao_hpa: float) -> str:
    if pressao_hpa < 880 or pressao_hpa > 980:
        return "CRITICO"
    if pressao_hpa < 910 or pressao_hpa > 960:
        return "ATENCAO"
    return "NORMAL"


def classificar_precipitacao(precipitacao: float) -> str:
    if precipitacao > 50:
        return "CRITICO"
    if precipitacao > 20:
        return "ATENCAO"
    return "NORMAL"


def classificar_risco_terrestre(
    temperatura: float,
    umidade_ar: float,
    pressao_hpa: float,
    precipitacao: float,
) -> str:
    niveis = (
        classificar_temperatura(temperatura),
        classificar_umidade_ar_terrestre(umidade_ar),
        classificar_pressao_terrestre(pressao_hpa),
        classificar_precipitacao(precipitacao),
    )
    quantidade_atencao = niveis.count("ATENCAO")

    if "CRITICO" in niveis or quantidade_atencao >= 3:
        return "CRITICO"
    if quantidade_atencao >= 1:
        return "ATENCAO"
    return "NORMAL"


def maior_risco(*riscos: str) -> str:
    """Retorna o risco mais conservador e rejeita valores desconhecidos."""
    invalidos = set(riscos).difference(PRIORIDADE_RISCO)
    if invalidos:
        raise ValueError("Riscos inválidos: " + ", ".join(sorted(invalidos)))
    return max(riscos, key=PRIORIDADE_RISCO.__getitem__)


def _numero_no_intervalo(nome: str, valor: Any) -> float:
    if isinstance(valor, bool):
        raise ValueError(f"{nome} deve ser numerico.")
    try:
        numero = float(valor)
    except (TypeError, ValueError) as erro:
        raise ValueError(f"{nome} deve ser numerico.") from erro

    minimo, maximo = LIMITES_ENTRADA[nome]
    if not isfinite(numero) or not minimo <= numero <= maximo:
        raise ValueError(f"{nome} deve estar entre {minimo:g} e {maximo:g}.")
    return numero


def normalizar_leitura(
    leitura: Mapping[str, Any],
    *,
    exigir_id: bool = False,
    validar_risco_informado: bool = True,
) -> dict[str, Any]:
    """Valida tipos, limites, modo e coerencia da classificacao."""

    if not isinstance(leitura, Mapping):
        raise ValueError("Cada leitura deve ser um objeto JSON.")

    modo = str(leitura.get("modo", "")).strip().upper()
    if modo not in MODOS_VALIDOS:
        raise ValueError(f"modo deve ser um de: {', '.join(MODOS_VALIDOS)}.")

    normalizada: dict[str, Any] = {"modo": modo}
    if exigir_id:
        try:
            identificador = int(leitura.get("id"))
        except (TypeError, ValueError) as erro:
            raise ValueError("id deve ser um inteiro positivo.") from erro
        if identificador <= 0:
            raise ValueError("id deve ser um inteiro positivo.")
        normalizada["id"] = identificador

    for campo in LIMITES_ENTRADA:
        normalizada[campo] = _numero_no_intervalo(campo, leitura.get(campo))

    risco_calculado = classificar_risco_estufa(
        normalizada["temperatura"],
        normalizada["umidade_ar"],
        normalizada["umidade_solo"],
        normalizada["pressao"],
    )

    risco_informado = str(leitura.get("risco", "")).strip().upper()
    if validar_risco_informado and risco_informado and risco_informado != risco_calculado:
        raise ValueError(
            f"risco informado ({risco_informado}) difere do calculado ({risco_calculado})."
        )

    normalizada["risco"] = risco_calculado
    return normalizada
