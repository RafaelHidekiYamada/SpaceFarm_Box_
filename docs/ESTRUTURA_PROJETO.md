# Estrutura do projeto

```text
SpaceFarm_Box/
|-- apps/
|   |-- cli/                 # Aplicacao Python e CLI cientifico
|   `-- web_simulator/       # Frontend 3D e Web Serial
|-- firmware/
|   `-- esp32/               # PlatformIO, Wokwi e sketch Arduino
|-- src/
|   `-- spacefarm_box/           # Nucleo Python compartilhado
|-- data/                    # Datasets, fontes e dados processados
|-- analytics/
|   |-- statistics/          # Analises e relatorios estatisticos
|   |-- machine_learning/    # Arvore de decisao e crescimento
|   `-- neural_networks/     # Modelo MLP
|-- infrastructure/
|   |-- database/            # Schema Oracle de telemetria
|   `-- cloud_telemetry/     # Lambda complementar da box
|-- security/                # OSINT, hashes e criptografia
|-- examples/
|   `-- agriculture_space/   # Contrato e payload de exemplo
|-- deliverables/
|   |-- oracle/              # Entregavel Cognitive Data Science
|   |-- cloud/               # Pipeline S3, Lambda e RDS
|   `-- pitch/               # Roteiro e slides
|-- tools/
|   `-- deliverables/        # Gerador dos documentos
|-- docs/                    # Auditoria e documentacao geral
`-- tests/                   # Testes de integracao e artefatos
```

## Convencoes

- Codigo reutilizavel fica em `src/spacefarm_box`.
- Aplicacoes executaveis ficam em `apps`.
- Artefatos de analise permanecem junto ao modulo que os produz.
- Dados de entrada e processados ficam em `data`.
- Materiais academicos finais ficam em `deliverables` e `docs`.
- Caches e builds locais (`.pio`, `__pycache__`, `.pytest_cache`) nao fazem
  parte da estrutura logica e podem ser regenerados.
- O PlatformIO recria `.pio`, `compile_commands.json` e sua configuracao
  interna do VS Code quando necessario.
