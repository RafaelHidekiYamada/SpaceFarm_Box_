# SpaceFarm Box

Sistema cognitivo de monitoramento ambiental e agricultura espacial simulada.
O projeto integra ESP32, Python, NASA POWER, crescimento de Arabidopsis em
regolito Apollo, estatistica, Machine Learning, bancos relacionais, AWS e
seguranca digital.

## Arquitetura

```text
Sensores ESP32 -> classificacao local -> CSV/JSON
                                      -> analise estatistica
                                      -> arvore de decisao / MLP
                                      -> S3 -> Lambda -> RDS -> CloudWatch

Datasets Apollo -> integracao rastreavel -> modelo temporal
                                        -> contrato JSON do frontend
                                        -> perfil quimico da box ESP
```

| Pasta | Conteudo |
| --- | --- |
| `apps` | Aplicacoes CLI e simulador web |
| `firmware` | Firmware PlatformIO/Wokwi para ESP32 |
| `data` | Coleta NASA POWER e simulacao lunar |
| `analytics` | Estatistica, Machine Learning e redes neurais |
| `infrastructure` | Banco de dados e telemetria em nuvem |
| `security` | Analise de riscos e verificacao SHA-256 |
| `examples` | Contratos e exemplos de uso |
| `deliverables` | Entregaveis Oracle, Cloud e pitch |
| `docs` | Descricao, auditoria e continuidade do projeto |
| `src/spacefarm_box` | Regras e validacoes compartilhadas |
| `tests` | Testes automatizados |
| `tools` | Automacoes para gerar documentos |

O mapa detalhado de arquivos esta em
[`docs/ESTRUTURA_PROJETO.md`](docs/ESTRUTURA_PROJETO.md).

## Inicio rapido

Requer Python 3.11 ou superior.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

**Pre-requisito obrigatorio:** antes de rodar qualquer script que importe `spacefarm_box`, instale o pacote em modo editavel:
```powershell
python -m pip install -e ".[dev]"
```
Esse comando so precisa ser executado uma vez por ambiente. Sem ele, todos os scripts da pasta `apps/cli` retornam `ModuleNotFoundError`.

Execute a aplicacao:

```powershell
python apps/cli/spacefarm_box.py
```

Reproduza o pipeline:

```powershell
python data/baixar_dataset_nasa.py
python data/gerar_dataset_lunar.py
python data/integrar_datasets_agricultura_lunar.py
python analytics/statistics/analise_estatistica.py
python analytics/statistics/analise_agricultura_lunar.py
python analytics/machine_learning/modelo_ml.py
python analytics/machine_learning/modelo_crescimento_lunar.py
python analytics/neural_networks/modelo_mlp.py
python security/exemplo_hash_sha256.py
```

O download da NASA POWER requer internet. Os demais comandos usam os datasets
versionados no repositorio.

## Qualidade

```powershell
python -m pytest
python -m ruff check .
python -m compileall -q src/spacefarm_box apps/cli data analytics infrastructure security deliverables tools
```

Os modelos registram acuracia, acuracia balanceada, F1 macro e recall da classe
`CRITICO`. Metadados com hash do dataset permitem rastrear cada treinamento.

## ESP32

Abra `SpaceFarm_Box_ESP32.code-workspace` no VS Code para carregar o projeto
PlatformIO com o IntelliSense correto. Tambem e possivel abrir diretamente a
pasta `firmware/esp32` ou executar:

```powershell
cd firmware/esp32
pio run
```

O circuito pode ser simulado no Wokwi usando `diagram.json` e `wokwi.toml`.

## Agricultura espacial

```powershell
python apps/cli/simular_cultivo_espacial.py --catalogo
python apps/cli/simular_cultivo_espacial.py --substrato APOLLO_17 --dias 20
```

O suporte atual e restrito a Lua, Arabidopsis thaliana Col-0 e dias 0 a 20.
Veja `examples/agriculture_space/README.md` para o contrato JSON e os limites
cientificos.

## Dataset integrado

O SpaceFarm Box utiliza um dataset integrado baseado em dados reais, referências científicas e modelagem explícita. Como ainda não existe um dataset público único contendo simultaneamente crescimento vegetal em uma estufa lunar real, radiação lunar, gravidade parcial, poeira lunar, atmosfera interna controlada, pressão, CO₂, O₂, umidade, transporte de água/nutrientes e comparação com controle terrestre, o projeto combina fontes confiáveis e modela a telemetria operacional da estufa para fins acadêmicos e de simulação.

Os arquivos canônicos estão em `data/integrated_dataset/` nos formatos CSV,
XLSX e JSON. O simulador usa uma cópia local otimizada do JSON em
`apps/web_simulator/data/` e tenta o caminho canônico como fallback.

O dataset contém 126 registros divididos entre controle terrestre, referência
ISS/microgravidade e habitat lunar integrado. Constantes e referências vêm de
NASA Moon Facts/Glenn, Weather on the Moon, OSDR/GeneLab, RadLab/Artemis I,
ECLSS/Advanced Plant Habitat e materiais sobre poeira lunar/regolito.
Telemetria interna, dose após blindagem, transporte, poeira diária e crescimento
integrado são modelados explicitamente.

O pacote Python expõe `carregar_dataset_integrado`,
`selecionar_registro_integrado`, `avaliar_risco_integrado` e
`classificar_risco_integrado` para uso por CLI, análises e integrações.

Consulte:

- `docs/METODOLOGIA_DADOS_REAIS.md`;
- `deliverables/dataset/dicionario_variaveis.md`;
- `data/integrated_dataset/README_DATASET_SPACEFARM.txt`.

## Simulador web

Inicie o frontend 3D a partir da raiz do projeto:

```powershell
python -m http.server 8000 --directory apps/web_simulator
```

Abra `http://localhost:8000` em Chrome ou Edge. O servidor local e necessario
para carregar as texturas 8K e habilitar a conexao Web Serial com o ESP32.
O simulador funciona sem instalacao de pacotes JavaScript e diferencia dados
experimentais, cenarios estimados e extrapolacoes conceituais.

## Nuvem

O fluxo principal recebe diretamente o JSON de simulacao:

```text
simular_cultivo_espacial.py -> S3 -> Lambda -> RDS MySQL -> CloudWatch
```

Use `deliverables/cloud/schema_rds.sql`, `deliverables/cloud/lambda_function.py` e as
instrucoes de `deliverables/cloud/README.md`. O modulo `infrastructure/cloud_telemetry` permanece como
fluxo complementar para lotes de telemetria ambiental da box.

Em producao, use uma sub-rede privada, TLS para o RDS, IAM com privilegio
minimo e AWS Secrets Manager. Nao carregue artefatos `.pkl` de origem nao
confiavel, pois o formato usa serializacao executavel.

## Entregaveis

Os PDFs, notebooks e slides exigidos pelas disciplinas podem ser regenerados
com:

```powershell
python analytics/statistics/analise_estatistica.py
python tools/deliverables/gerar_documentos.py
```

Consulte `docs/RELATORIO_AUDITORIA_GLOBAL_SOLUTION.md` para o status detalhado.

## Observacao cientifica

O alvo de risco do dataset NASA POWER e produzido por regras aplicadas as
mesmas variaveis usadas no treinamento. Os modelos demonstram o fluxo tecnico
de classificacao, mas as metricas nao comprovam capacidade preditiva para uma
estufa lunar real. Uma validacao operacional exige sensores e rotulos reais,
separacao temporal e avaliacao externa.

O modelo vegetal foi validado deixando uma placa experimental inteira fora do
treino em cada rodada. Quatro placas nao sustentam generalizacao para outras
sementes, planetas, radiacao, vacuo ou gravidade reduzida.
