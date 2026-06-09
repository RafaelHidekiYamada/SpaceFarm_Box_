# SpaceFarm Box no ESP32

Box de agricultura espacial simulada no PlatformIO/Wokwi. O ESP32 monitora o
habitat, controla irrigacao, ventilacao e luz de cultivo, exibe o estado no LCD
e publica telemetria JSON compativel com as etapas Python e cloud.

## Arquitetura da box

| Funcao | Componente | GPIO |
| --- | --- | --- |
| Temperatura/umidade do dossel | DHT22 | 4 |
| Temperatura/umidade/pressao redundantes | BME280 | SDA 21 / SCL 22 |
| Umidade do substrato | Potenciometro/sensor analogico | 34 |
| Luminosidade operacional | LDR analogico | 35 |
| Display local | LCD1602 I2C, endereco `0x27` | SDA 21 / SCL 22 |
| Alerta visual | LED RGB | 25 / 26 / 27 |
| Alerta sonoro | Buzzer | 14 |
| Botao de modo | Pushbutton azul | 13 |
| Botao de substrato | Pushbutton verde | 18 |
| Botao automatico/manual | Pushbutton amarelo | 19 |
| Rele da bomba | Relay module | 32 |
| Rele da ventilacao | Relay module | 33 |
| Rele da luz de cultivo | Relay module | 23 |

O `diagram.json` inclui LEDs depois dos contatos dos reles para representar
bomba, ventilador e iluminacao. Os reles Wokwi usam a configuracao `pnp`, ativa
em nivel alto. Um modulo fisico pode ter polaridade diferente e deve usar
isolacao, transistor de acionamento e fonte dimensionada para a carga.

## Controle automatico

O controle usa histerese para evitar chaveamento rapido:

| Atuador | Liga | Desliga |
| --- | --- | --- |
| Bomba | umidade do solo abaixo de 40% | acima de 55% |
| Ventilacao | temperatura acima de 28 C ou umidade acima de 70% | temperatura abaixo de 26 C e umidade abaixo de 65% |
| Luz | luminosidade abaixo de 500 lux | acima de 900 lux |

O LDR mede lux como indicador operacional. Ele nao mede PAR ou PPFD e, portanto,
nao substitui um sensor agronomico de luz em uma box real.

## Redundancia e risco

O DHT22 e o BME280 medem temperatura e umidade. Quando ambos estao validos, o
firmware usa a media e sinaliza divergencia acima de 3 C ou 15 pontos
percentuais de umidade.

Existem dois campos de risco:

- `risco`: usa somente temperatura, umidade do ar, umidade do solo e pressao.
  Mantem compatibilidade com `src/spacefarm_box/risco.py` e a Lambda.
- `risco_operacional`: tambem considera luminosidade, ausencia de sensores,
  pressao simulada e divergencia entre DHT22 e BME280.

CO2 e radiacao continuam marcados como indisponiveis. A pressao medida e a
pressao interna do habitat, nunca a pressao externa lunar.

## Modelo vegetal embarcado

O firmware contem as curvas dos dias 4 a 20 produzidas pelo modelo
`RF_PLACAS_2026_06` para JSC-1A e regolitos Apollo 11, 12 e 17. Nos dias 0 a 3,
exibe apenas a fase biologica porque nao existem diametros observados.

O modelo cobre somente:

- Lua;
- Arabidopsis thaliana Col-0;
- dias 0 a 20;
- JSC-1A, Apollo 11/10084, Apollo 12/12070 e Apollo 17/70051.

## Interface

O LCD alterna entre quatro paginas:

1. temperatura, umidade, solo e risco;
2. luminosidade e pressao;
3. substrato, dia e diametro previsto;
4. modo de controle e estado dos atuadores.

Comandos no monitor serial:

```text
AJUDA
STATUS
PERFIL=APOLLO_17
DIA=12
AUTO=OFF
BOMBA=ON
VENTILADOR=OFF
LUZ=ON
PULSO_BOMBA=12
PULSO_VENT=30
PULSO_LUZ=300
AUTO=ON
```

Comandos de atuadores sao recusados enquanto `AUTO=ON`.
Os comandos `PULSO_*` sao excecoes temporizadas e limitadas, aceitas nos modos
automatico ou manual. Cada pulso retorna um JSON `ACK_COMANDO`; a telemetria
seguinte confirma o estado efetivo do rele.

## Execucao

```powershell
pio run
pio run --target upload
pio device monitor
```

O PlatformIO detecta automaticamente a porta serial de uma placa fisica. Para
usar o monitor serial conectado ao Wokwi, inicie a simulacao e execute:

```powershell
pio device monitor --port rfc2217://localhost:4000
```

No Wokwi, abra `diagram.json` e inicie a simulacao. O potenciometro altera a
umidade do substrato; DHT22, BME280 e LDR podem ser ajustados interativamente.

Se o VS Code mostrar erros falsos nos `#include`, abra diretamente a pasta
`firmware/esp32` ou o arquivo `SpaceFarm_Box_ESP32.code-workspace`. Em seguida, execute
`PlatformIO: Rebuild C/C++ Project Index` pela paleta de comandos.
