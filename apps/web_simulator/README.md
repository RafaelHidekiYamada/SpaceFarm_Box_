# SpaceFarm Box Simulator

Interface local do SpaceFarm Box para simular o cultivo em habitat pressurizado
e conectar uma SpaceFarm Box baseada em ESP32.

## Dataset integrado

O simulador carrega
`data/spacefarm_dataset_lunar_plant_integrado.json` primeiro. Se necessário,
tenta o caminho canônico
`../../data/integrated_dataset/spacefarm_dataset_lunar_plant_integrado.json`.

O JSON combina referências reais NASA e OSDR/GeneLab com modelagem explícita.
Ele não é uma medição de uma estufa lunar real. O registro é selecionado pelo
dia da missão e pelo grupo de ambiente, alimentando Dashboard, Ambientes,
Mission Control, Relatórios, 3D Vida Real e Luna AI.

## Modos de telemetria

- **Modelo fisico:** temperatura, umidade, agua, pressao, luz, CO2, O2 e
  radiacao evoluem no `spacefarm-core.js`.
- **ESP32:** temperatura, umidade, solo, pressao e lux sao recebidos por Web
  Serial. Lux gera apenas uma estimativa de PPFD.
- **Indisponivel:** CO2, radiacao, pH e EC aparecem como `N/D` quando o hardware
  nao possui o sensor correspondente.

O frontend nunca apresenta pressao simulada pelo firmware como medicao real.
Cada relatorio registra origem, schema, sensores disponiveis, versao do core,
modelo biologico, incerteza e validacao da Luna.

## Modelo biologico

A combinacao Lua + Arabidopsis Col-0 + Apollo 17/70051 + dias 0 a 20 usa a
curva experimental do projeto como baseline. O habitat aplica um fator
fisico-biologico acumulado sobre essa curva.

Essa combinacao e descrita como:

`EXPERIMENTAL_BASELINE_WITH_PHYSICS_SCENARIO`

Os efeitos de gravidade, radiacao, atmosfera e atuadores ainda sao cenarios
mecanisticos. Eles nao foram validados por um experimento vegetal em voo.
Outras culturas e destinos sao extrapolacoes conceituais.

O intervalo de 90% para Apollo 17 foi calibrado com residuos
Leave-One-Plate-Out:

- erro conformal: `7,914 mm`;
- cobertura empirica: `92,2%`;
- apenas quatro placas experimentais.

## Luna AI

A Luna e um motor deterministico e auditavel de decisao:

1. classifica as variaveis pelos guardrails compartilhados;
2. prioriza seguranca do habitat antes de ajustes agronomicos;
3. informa evidencia, alvo e restricao de seguranca;
4. aplica a acao ao modelo ou envia um comando limitado ao ESP32;
5. exige um `ACK_COMANDO` do firmware;
6. confirma o estado do atuador pela telemetria seguinte antes de registrar a
   acao como aplicada.

Os cinco cenarios automatizados validam comportamento das regras, nao desfechos
agronomicos em voo.

## Execucao local

Web Serial requer contexto seguro. Na pasta do simulador:

```powershell
python -m http.server 8000
```

Abra `http://localhost:8000` em Chrome ou Edge. O arquivo aberto diretamente
continua funcionando no modo simulado, mas a porta serial pode ficar
indisponivel.

Tambem e possivel iniciar o servidor a partir da raiz do projeto:

```powershell
python -m http.server 8000 --directory apps/web_simulator
```

Os testes automatizados da raiz verificam as referencias do HTML, a sintaxe
dos JavaScripts, os cenarios do motor de decisao e a sincronizacao da curva
Apollo 17 com o artefato do modelo em
`analytics/machine_learning/resultados_crescimento_lunar`.
