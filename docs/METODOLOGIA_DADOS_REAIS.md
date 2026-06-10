# Metodologia do dataset integrado

## 1. Objetivo do dataset

O `spacefarm_dataset_lunar_plant_integrado` organiza, em uma única estrutura,
variáveis físicas lunares, radiação, atmosfera controlada, dinâmica de cultivo
e evidência experimental para apoiar o SpaceFarm Box.

O objetivo é permitir análises acadêmicas, testes do simulador, classificação
de risco e recomendações da Luna AI. O dataset não representa medições de uma
estufa lunar real em operação.

## 2. Por que foi necessário integrar diferentes fontes

Não existe um dataset público único que reúna simultaneamente:

- crescimento vegetal em uma estufa lunar real;
- gravidade parcial e pressão externa lunar;
- ciclo térmico e poeira lunar;
- radiação externa, dose interna e blindagem;
- O2, CO2, pressão e umidade de um habitat fechado;
- transporte de água e nutrientes;
- comparação com controle terrestre.

Por isso, o projeto integra referências de domínios diferentes e identifica
explicitamente os componentes modelados. Os três grupos são:

- `EARTH_CONTROL_1G`: referência de controle terrestre;
- `ISS_MICROGRAVITY_ARABIDOPSIS_REFERENCE`: referência orbital e de
  microgravidade baseada em evidência OSDR/GeneLab;
- `LUNAR_HABITAT_0_165G_INTEGRATED`: cenário lunar integrado.

## 3. Variáveis baseadas em dados reais

As referências reais incluem:

- gravidade e condições lunares: NASA Moon Facts e NASA Glenn;
- temperatura e ciclo térmico: NASA Weather on the Moon;
- atmosfera lunar: NASA Lunar Atmosphere;
- evidência biológica de Arabidopsis em spaceflight: NASA OSDR/GeneLab;
- ambiente radiológico: NASA RadLab e medições da Artemis I;
- princípios de atmosfera fechada e cultivo: NASA ECLSS e Advanced Plant
  Habitat;
- riscos de poeira e regolito: materiais técnicos da NASA.

Essas fontes sustentam constantes, faixas, contexto experimental, mecanismos
físicos e premissas usadas pelo dataset.

## 4. Variáveis modeladas/simuladas

São modeladas ou derivadas:

- dose interna estimada a partir de dose externa e transmissão da blindagem;
- atividade diária de poeira e perda de eficiência do habitat;
- telemetria operacional da atmosfera interna;
- índices de transporte de água e nutrientes;
- índice de convecção reduzida;
- estresse metabólico associado à radiação;
- trajetória integrada de altura, área foliar, raiz, biomassa e clorofila;
- comparação percentual com a referência terrestre;
- risco operacional e recomendações da Luna AI.

Essas variáveis não devem ser apresentadas como medições lunares diretas.

## 5. Limitações científicas

- Não há validação conjunta de todos os fatores em uma estufa lunar real.
- As fontes possuem objetivos, escalas e protocolos diferentes.
- A evidência de Arabidopsis em spaceflight não equivale a um cultivo lunar
  pressurizado sob `0,165 g`.
- A dose interna depende do modelo de blindagem, geometria e materiais.
- Poeira, transporte e metabolismo são simplificações adequadas à simulação,
  não modelos certificados de engenharia.
- Correlação entre variáveis não comprova causalidade biológica.
- O dataset é apropriado para demonstração acadêmica, prototipação e testes,
  mas não para decisões de missão ou segurança humana.

## 6. Como o dataset é usado no SpaceFarm Box

O JSON é carregado primeiro de
`apps/web_simulator/data/spacefarm_dataset_lunar_plant_integrado.json`. Se esse
caminho falhar, o simulador tenta
`data/integrated_dataset/spacefarm_dataset_lunar_plant_integrado.json`.

O simulador seleciona o registro mais próximo do dia da missão e do ambiente.
Os campos alimentam:

- Dashboard e aba Ambientes;
- HUD da cena 3D Vida Real;
- comparação de crescimento;
- efeitos visuais de radiação, poeira e saúde da planta;
- classificação `NORMAL`, `ATENCAO` ou `CRITICO`;
- recomendações determinísticas da Luna AI;
- relatórios e logs com proveniência.

O motor físico continua responsável pela evolução e pelos atuadores. O dataset
fornece o contexto científico integrado e os valores modelados por dia.

## 7. Como citar no relatório

Texto sugerido:

> O SpaceFarm Box utiliza o dataset acadêmico
> `spacefarm_dataset_lunar_plant_integrado`, construído pela integração de
> referências NASA sobre física lunar, ciclos térmicos, radiação, ECLSS,
> Advanced Plant Habitat, poeira/regolito e evidência OSDR/GeneLab de
> Arabidopsis em spaceflight. Variáveis de habitat, transporte e crescimento
> são modeladas explicitamente e não representam medições de uma estufa lunar
> real.

Na bibliografia, devem ser citadas individualmente as URLs registradas nas
colunas `source_*` do próprio dataset.
