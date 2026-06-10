"""Nucleo compartilhado do SpaceFarm Box."""

from .agricultura import obter_catalogo, simular_desenvolvimento
from .dataset_integrado import (
    GRUPOS_INTEGRADOS,
    avaliar_risco_integrado,
    carregar_dataset_integrado,
    classificar_risco_integrado,
    selecionar_registro_integrado,
)
from .risco import (
    MODOS_VALIDOS,
    RISCOS_VALIDOS,
    classificar_precipitacao,
    classificar_pressao,
    classificar_pressao_terrestre,
    classificar_risco_estufa,
    classificar_risco_terrestre,
    classificar_temperatura,
    classificar_umidade_ar,
    classificar_umidade_ar_terrestre,
    classificar_umidade_solo,
    maior_risco,
    normalizar_leitura,
)

__all__ = [
    "MODOS_VALIDOS",
    "RISCOS_VALIDOS",
    "GRUPOS_INTEGRADOS",
    "obter_catalogo",
    "simular_desenvolvimento",
    "avaliar_risco_integrado",
    "carregar_dataset_integrado",
    "classificar_risco_integrado",
    "selecionar_registro_integrado",
    "classificar_pressao",
    "classificar_pressao_terrestre",
    "classificar_precipitacao",
    "classificar_risco_estufa",
    "classificar_risco_terrestre",
    "classificar_temperatura",
    "classificar_umidade_ar",
    "classificar_umidade_ar_terrestre",
    "classificar_umidade_solo",
    "maior_risco",
    "normalizar_leitura",
]
