# Dicionário de variáveis

Dataset: `spacefarm_dataset_lunar_plant_integrado`

## Identificação e evidência

| Variável | Significado |
| --- | --- |
| `record_id` | Identificador único do registro. |
| `date` | Data sintética associada ao registro. |
| `mission_day` | Dia da linha do tempo integrada. |
| `organism` | Organismo estudado; o organismo-base é `Arabidopsis thaliana`. |
| `condition_group` | Grupo experimental: controle terrestre, referência ISS/microgravidade ou habitat lunar integrado. |
| `evidence_class` | Classe de evidência e grau de modelagem do registro. |
| `experimental_evidence` | Descrição da evidência experimental usada como referência. |
| `analogue_validation` | Tipo de controle ou validação por análogo espacial. |
| `source_*` | URLs das fontes de física lunar, temperatura, atmosfera, radiação, habitat, crescimento e poeira. |
| `data_limitations` | Limitação científica que deve acompanhar a interpretação. |

## Condições físicas reais

| Variável | Unidade | Significado |
| --- | --- | --- |
| `body_reference` | texto | Corpo ou ambiente de referência. |
| `gravity_g` | g | Gravidade relativa à Terra; `0,165 g` no cenário lunar. |
| `gravity_m_s2` | m/s² | Gravidade em unidade do SI. |
| `external_pressure_pa` | Pa | Pressão externa do ambiente. |
| `external_atmosphere` | texto | Descrição da atmosfera externa. |
| `lunar_surface_temp_c` | °C | Temperatura externa usada no dia da missão. |
| `lunar_surface_temp_min_c_source` | °C | Mínimo térmico de referência. |
| `lunar_surface_temp_max_c_source` | °C | Máximo térmico de referência. |
| `thermal_cycle_phase` | texto | Fase do ciclo térmico lunar ou do grupo de controle. |
| `dust_activity_index_0_1` | índice 0-1 | Intensidade modelada da poeira lunar. |
| `dust_effect_on_habitat_efficiency_loss_pct` | % | Impacto estimado da poeira na eficiência do habitat. |

## Radiação espacial

| Variável | Unidade | Significado |
| --- | --- | --- |
| `external_radiation_dose_msv_day` | mSv/dia | Radiação externa de referência. |
| `greenhouse_internal_dose_msv_day` | mSv/dia | Dose interna estimada após a blindagem. |
| `radiation_shielding_transmission_pct` | % | Fração percentual transmitida pela blindagem. |
| `shielding_model` | texto | Hipótese usada para o cálculo da transmissão. |
| `shielding_efficiency_pct` | % | Variável derivada no simulador: `100 - transmissão`. |
| `radiation_risk` | classe | Variável derivada no simulador: `NORMAL`, `ATENCAO` ou `CRITICO`. |

## Ambiente atmosférico

| Variável | Unidade | Significado |
| --- | --- | --- |
| `internal_o2_pct` | % | Concentração interna de O2. |
| `internal_co2_ppm` | ppm | Concentração interna de CO2. |
| `internal_pressure_kpa` | kPa | Pressão do habitat fechado. |
| `internal_humidity_pct` | % | Umidade relativa interna. |
| `internal_temp_c` | °C | Temperatura do ar interno. |
| `closed_atmosphere_status` | texto | Estado derivado no simulador para atmosfera fechada. |
| `habitat_control_status` | texto | Referência ao controle ECLSS/APH modelado. |

## Dinâmica de cultivo

| Variável | Unidade | Significado |
| --- | --- | --- |
| `water_transport_efficiency_index` | índice | Eficiência relativa do transporte de água. |
| `nutrient_transport_efficiency_index` | índice | Eficiência relativa do transporte de nutrientes. |
| `reduced_convection_index_0_1` | índice 0-1 | Representação da convecção reduzida. |
| `radiation_metabolism_stress_index` | índice | Impacto modelado da radiação no metabolismo. |
| `plant_height_mm` | mm | Crescimento integrado da planta no grupo. É modelado quando indicado por `evidence_class`. |
| `leaf_area_cm2` | cm² | Área foliar integrada. |
| `root_length_mm` | mm | Comprimento radicular integrado. |
| `biomass_index_0_1` | índice 0-1 | Biomassa normalizada. |
| `chlorophyll_spad_index` | índice SPAD | Indicador modelado de clorofila. |
| `growth_stage` | texto | Estágio da planta. |
| `earth_control_height_mm` | mm | Altura de referência do controle terrestre. |
| `earth_control_leaf_area_cm2` | cm² | Área foliar de referência terrestre. |
| `growth_vs_earth_control_pct` | % | Comparação do crescimento com o controle terrestre. |
| `growth_actual_mm` | mm | Nome usado no simulador para o valor integrado do registro atual. |
| `growth_predicted_mm` | mm | Nome usado no simulador para a referência terrestre associada ao dia. |
| `harvest_forecast_days` | dias | Previsão derivada do ciclo configurado no simulador. |

## Interpretação correta

`plant_height_mm`, telemetria interna, transporte, poeira diária e dose interna
podem ser variáveis modeladas. O termo "real" na interface identifica a
referência científica ou experimental utilizada, não uma medição feita em uma
estufa lunar real.
