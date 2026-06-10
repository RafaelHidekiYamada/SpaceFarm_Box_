SPACEFARM BOX — DATASET INTEGRADO PARA COMPROVAÇÃO DE PLANTAÇÃO ESPACIAL

Arquivos:
- spacefarm_dataset_lunar_plant_integrado.xlsx
- spacefarm_dataset_lunar_plant_integrado.csv
- spacefarm_dataset_lunar_plant_integrado.json

Resumo:
Este dataset integra referências reais de fontes NASA/OSDR e literatura científica com uma modelagem de habitat/crescimento para o projeto SpaceFarm Box.

Importante:
Não existe, até o momento, um dataset público único que contenha simultaneamente:
- plantação real em uma estufa lunar operando na Lua;
- gravidade lunar medida no ciclo de crescimento;
- radiação lunar externa e dosimetria interna da estufa;
- pressão externa lunar, poeira lunar ativa e condições completas do habitat;
- crescimento do mesmo organismo sob todos esses fatores.

Por isso, este dataset foi construído como "dataset integrado":
1. Constantes e condições físicas reais da Lua e de habitats espaciais;
2. Evidências reais de plant growth/Arabidopsis em ambiente espacial via NASA OSDR/GeneLab;
3. Referências reais de radiação via NASA RadLab/Artemis I;
4. Modelagem explícita de estufa lunar e crescimento vegetal com colunas de limitação e fonte.

Como usar:
- Use a planilha XLSX para análise, gráficos e documentação.
- Use o CSV para Python, R, Oracle, AWS, Lambda, S3 ou banco relacional.
- Use o JSON para simulação web/SpaceFarm Box.

Grupo de condições:
- EARTH_CONTROL_1G: controle terrestre
- ISS_MICROGRAVITY_ARABIDOPSIS_REFERENCE: referência orbital/microgravidade
- LUNAR_HABITAT_0_165G_INTEGRATED: integração lunar simulada com constantes reais

Organismo-base:
- Arabidopsis thaliana

Fonte principal de evidência biológica:
- NASA OSDR/GeneLab
- GLDS-7 / Arabidopsis spaceflight transcriptome
- Meta-análise de Arabidopsis em spaceflight

Fonte principal de ambiente lunar:
- NASA Moon Facts
- NASA Weather on the Moon
- NASA Moon Atmosphere
- NASA Glenn Moon reference

Fonte principal de radiação:
- NASA RadLab
- NASA Artemis I Radiation
- Nature Artemis I Radiation Measurements

Fonte principal de habitat:
- NASA ECLSS
- NASA Advanced Plant Habitat