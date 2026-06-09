# Agricultura espacial

Esta camada integra crescimento, composicao do regolito, transcriptomica,
referencia geoquimica Apollo 17, ambiente planetario e telemetria da box ESP.

## Suporte cientifico atual

| Entrada | Suporte |
| --- | --- |
| Corpo | Lua |
| Semente | Arabidopsis thaliana Col-0 |
| Substratos | JSC-1A, Apollo 11/10084, Apollo 12/12070 e Apollo 17/70051 |
| Dias | 0 a 20; diametro quantitativo nos dias 4 a 20 |
| Ambiente de cultivo | Habitat terrestre controlado e pressurizado |

Marte e outras sementes ficam no catalogo como indisponiveis ate existirem
dados experimentais. O sistema nao extrapola para preencher essa lacuna.

## Contrato para o frontend

```powershell
python apps/cli/simular_cultivo_espacial.py --catalogo
python apps/cli/simular_cultivo_espacial.py `
  --corpo LUA `
  --semente ARABIDOPSIS_THALIANA_COL0 `
  --substrato APOLLO_17 `
  --dias 20 `
  --saida examples/agriculture_space/exemplo_apollo17_dia20.json
```

A resposta entrega `desenvolvimento`, uma lista por dia pronta para grafico,
mais composicao do substrato, indice de estresse, condicoes externas de
referencia, guardrails internos da box e metricas do modelo.

## Pipeline reproduzivel

```powershell
python data/integrar_datasets_agricultura_lunar.py
python analytics/statistics/analise_agricultura_lunar.py
python analytics/machine_learning/modelo_crescimento_lunar.py
python apps/cli/simular_cultivo_espacial.py --substrato APOLLO_17 --dias 20
```

O arquivo Apollo 17 amplo e usado para estatistica geoquimica da missao. Ele
nao e associado diretamente a amostra de plantio 70051, pois essa chave nao
existe na planilha. A composicao usada na previsao vem da tabela suplementar
especifica do experimento vegetal.

## ESP

No monitor serial:

```text
PERFIL=APOLLO_17
DIA=12
STATUS
```

O firmware envia o perfil selecionado e sua composicao junto da telemetria.
Temperatura, umidade e pressao sao leituras internas da box. Vacuo, gases e
temperaturas lunares sao referencias externas, nunca leituras dos sensores.
