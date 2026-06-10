from spacefarm_box import (
    GRUPOS_INTEGRADOS,
    avaliar_risco_integrado,
    carregar_dataset_integrado,
    classificar_risco_integrado,
    selecionar_registro_integrado,
)
from spacefarm_box.dataset_integrado import LIMITES_RISCO_INTEGRADO


def test_carrega_os_tres_grupos_do_dataset_integrado():
    registros = carregar_dataset_integrado()
    assert len(registros) == 126
    assert {registro["condition_group"] for registro in registros} == set(
        GRUPOS_INTEGRADOS
    )


def test_seleciona_registro_lunar_mais_proximo_do_dia():
    registros = carregar_dataset_integrado()
    registro = selecionar_registro_integrado(
        registros,
        "LUNAR_HABITAT_0_165G_INTEGRATED",
        11.2,
    )
    assert registro["mission_day"] == 11
    assert registro["organism"] == "Arabidopsis thaliana"


def test_risco_integrado_considera_novas_variaveis():
    registros = carregar_dataset_integrado()
    registro = selecionar_registro_integrado(
        registros,
        "LUNAR_HABITAT_0_165G_INTEGRATED",
        11,
    )
    avaliacao = avaliar_risco_integrado(registro)

    assert avaliacao["risco"] == "ATENCAO"
    assert avaliacao["variaveis"]["dust_activity_index_0_1"] == "ATENCAO"
    assert classificar_risco_integrado(registro) == "ATENCAO"


def test_dose_interna_critica_prioriza_risco_critico():
    registro = {
        campo: (normal[0] + normal[1]) / 2
        for campo, (normal, _critico) in LIMITES_RISCO_INTEGRADO.items()
    }
    registro["greenhouse_internal_dose_msv_day"] = 0.9
    assert classificar_risco_integrado(registro) == "CRITICO"
