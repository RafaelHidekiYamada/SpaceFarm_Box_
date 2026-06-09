# Relatorio de auditoria cientifica e tecnica

**Projeto:** SpaceFarm Box  
**Modulo:** `apps/web_simulator`  
**Data da auditoria:** 09/06/2026  
**Escopo:** fidelidade aos datasets do projeto, capacidade atual do simulador,
integracao com ESP32, Luna AI, lacunas cientificas e roteiro de evolucao.

## Atualizacao de implementacao / core 2.0

As lacunas identificadas na auditoria original foram parcialmente tratadas:

| Area | Estado depois da implementacao |
| --- | --- |
| Simulacao fisica | Motor concentrado de calor, agua, gases, pressao, luz e blindagem |
| Simulacao biologica | Baseline Apollo + fator ambiental acumulado e incerteza |
| Generalizacao | Intervalo conformal de 90% calibrado em previsoes Leave-One-Plate-Out |
| ESP32 | Web Serial bidirecional, schema v2 e comandos de pulso nao bloqueantes |
| Luna demonstrativa | Acoes alteram o habitat ou sao enviadas ao ESP32 |
| Luna validada | Regras auditaveis com 5/5 cenarios; desfecho agronomico ainda nao validado |
| Proveniencia | Sensor, derivado, modelado e indisponivel aparecem separadamente |
| Relatorios | Origem, sensores, versoes, incerteza e limitacoes sao arquivados |

Para Apollo 17, o intervalo conformal por substrato tem erro de
`7,914 mm` para cobertura alvo de 90% e cobertura empirica de `92,2%`.
A amplitude elevada e um resultado importante: ela impede que a interface
apresente a curva central como uma previsao precisa para uma nova placa.

O sistema agora representa um ciclo completo **fisicamente informado**, mas
ainda nao pode ser chamado de gemeo digital validado de cultivo espacial. Para
isso faltam ensaios controlados com atuadores reais, sensores PAR/CO2/pH/EC,
dosimetria, dados de microgravidade/gravidade parcial e validacao biologica
prospectiva.

## 1. Conclusao executiva

O simulador ainda nao representa, de ponta a ponta, o desenvolvimento real de
uma planta cultivada no espaco. Ele deve ser classificado como um **demonstrador
interativo com um nucleo experimental validado e varios modulos conceituais**.

O trecho com melhor sustentacao cientifica e:

- corpo de referencia: Lua;
- especie: `Arabidopsis thaliana` Col-0;
- substrato: Apollo 17, amostra 70051;
- periodo: dias 0 a 20;
- diametro quantitativo: dias 4 a 20;
- ambiente do experimento: laboratorio terrestre ventilado, pressurizado e com
  gravidade terrestre.

Nesse dominio, a curva exibida pelo frontend coincide com a curva produzida
pelo pipeline do projeto. Fora dele, incluindo outras culturas, Marte, Europa,
ISS e Gateway, os resultados sao estimativas de UX e nao previsoes validadas.

### Classificacao atual

| Area | Avaliacao |
| --- | --- |
| Rastreabilidade dos datasets | Forte |
| Fidelidade da curva Apollo 17 ao artefato local | Forte |
| Generalizacao do modelo Apollo 17 | Baixa a moderada |
| Simulacao fisica do habitat | Baixa |
| Simulacao biologica fora de Col-0/Apollo 17 | Conceitual |
| Integracao em tempo real com ESP32 | Implementada localmente via Web Serial |
| Luna AI como controle demonstrativo | Funcional, mas baseada em regras |
| Luna AI como IA agronomica validada | Ainda nao |
| Qualidade UX/UI | Forte |

## 2. Evidencias verificadas

### 2.1 Integridade e proveniencia

- Os cinco arquivos-fonte possuem tamanho e SHA-256 correspondentes ao
  `proveniencia.json`.
- O dataset integrado de crescimento possui 256 observacoes e 29 colunas.
- O pipeline registra hash do dataset e do modelo treinado.
- A planilha geoquimica ampla Apollo 17 nao e unida indevidamente a amostra
  vegetal 70051, pois nao existe chave confirmada para esse relacionamento.
- A suite automatizada completa do repositorio passou.
- O `ruff` nao encontrou problemas no codigo Python.

### 2.2 Curva Apollo 17

As 17 linhas de diametro dos dias 4 a 20 presentes no JavaScript foram
comparadas com `curvas_previstas_frontend.csv`. Nao houve diferencas entre:

- diametro previsto;
- media observada;
- minimo observado;
- maximo observado.

Os dias 0 a 3 representam somente fases biologicas do protocolo. Nao existem
diametros observados para esses dias. O dia 13 possui previsao, mas nao possui
fotografia ou intervalo observado.

### 2.3 Qualidade do modelo vegetal

O modelo final e um `RandomForestRegressor`, avaliado deixando uma placa
experimental inteira fora do treino em cada rodada.

| Metrica global | Resultado |
| --- | --- |
| MAE | 1,663 mm |
| RMSE | 2,597 mm |
| R2 | 0,750 |
| Erro absoluto de ate 2 mm | 68,8% |

Para Apollo 17 isoladamente:

| Metrica Apollo 17 | Resultado |
| --- | --- |
| MAE | 2,313 mm |
| R2 | -0,210 |

O R2 negativo em Apollo 17 significa que, nesse subconjunto, o modelo nao
superou de forma confiavel uma referencia simples baseada na media. O resultado
global e puxado principalmente pelo comportamento do controle JSC-1A e pela
combinacao dos quatro substratos.

Ha somente quatro placas independentes. As observacoes diarias sao medidas
repetidas das mesmas unidades experimentais. A validacao demonstra capacidade
de reproduzir a trajetoria de uma nova placa dentro dos mesmos substratos, mas
nao valida uma nova especie, outro regolito, outro planeta ou o ambiente lunar.

## 3. O que esta implementado

### 3.1 Visualizacao espacial

- Lua e Marte renderizados como esferas WebGL texturizadas.
- ISS e Gateway representados por modelos 3D simplificados.
- Rotacao por mouse, toque e teclado.
- Zoom, recentralizacao e marcadores de regioes.
- Mapa orbital para selecao de Lua, Marte, ISS, Europa e Gateway.
- Dados externos de gravidade, temperatura, pressao, radiacao e recursos.

Os valores planetarios sao referencias visuais. Eles nao alimentam um modelo
fisico de transferencia de calor, radiacao, pressurizacao ou crescimento.

### 3.2 Desenvolvimento vegetal

- Gemeo botanico 3D procedural.
- Morfologia especifica de roseta para Arabidopsis.
- Transicao suave entre fases e dias.
- Linha do tempo, contador e velocidades 1x, 4x e 12x.
- Curva prevista e faixa observada para Apollo 17.
- Diametro previsto em milimetros no dominio Apollo 17.
- Coloracao de estresse e indicacao visual de hidratacao.

A geometria 3D e qualitativa. Ela nao possui escala milimetrica calibrada,
fotogrametria, area foliar real, biomassa medida ou arquitetura radicular
observada.

### 3.3 Culturas e ambientes

O catalogo possui:

- alface;
- tomate;
- batata;
- trigo;
- morango;
- soja;
- microverdes;
- Arabidopsis.

Somente Arabidopsis Col-0 na Lua possui dados experimentais no projeto. As
taxas de sucesso, compatibilidades e curvas das demais culturas sao parametros
demonstrativos definidos diretamente no JavaScript.

### 3.4 Telemetria

O frontend calcula:

- temperatura;
- umidade do ar;
- luminosidade;
- pressao interna;
- reservatorio de agua;
- CO2 estimado;
- oxigenio estimado;
- crescimento;
- saude.

Esses valores sao produzidos por formulas senoidais e constantes internas. Nao
sao lidos do ESP32, dos CSVs, do modelo Python ou de uma API.

### 3.5 Luna AI

A Luna atualmente:

- avalia temperatura, umidade, agua, pressao e compatibilidade;
- prioriza uma intervencao;
- mostra valor atual, alvo e confianca;
- aplica efeitos na telemetria simulada;
- destaca a metrica alterada;
- registra snapshot antes/depois no log;
- calcula uma proxima recomendacao;
- responde a intencoes predefinidas de diagnostico, irrigacao, luz, colheita e
  relatorios.

Ela nao executa um modelo de linguagem, o classificador `.pkl`, a rede MLP ou o
modelo de crescimento. As respostas e decisoes sao regras JavaScript.

### 3.6 Relatorios e logs

- Persistencia de ate 500 logs e 60 relatorios em `localStorage`.
- Busca e filtro por nivel.
- Exportacao de logs em CSV.
- Exportacao do arquivo de relatorios em JSON.
- Exportacao individual de relatorio em TXT.
- Registro detalhado das intervencoes da Luna.

Nao existe banco remoto, sincronizacao cloud ou trilha assinada. O
`localStorage` pode ser apagado ou alterado pelo usuario.

### 3.7 ESP32

O firmware possui:

- DHT22 e BME280 para temperatura e umidade;
- BME280 para pressao;
- leitura analogica de umidade do substrato;
- LDR para luminosidade em lux;
- bomba, ventilador e luz por reles;
- controle automatico com histerese;
- redundancia e deteccao de divergencia;
- perfis JSC-1A, Apollo 11, Apollo 12 e Apollo 17;
- curvas embarcadas dos dias 4 a 20;
- telemetria JSON serial;
- marcacao explicita de CO2 e radiacao como indisponiveis.

O simulador web consome a telemetria serial, envia pulsos temporizados e exige
ACK do firmware seguido de confirmacao do estado do atuador.

## 4. Pontos alinhados com os dados

1. A composicao da amostra Apollo 17/70051 corresponde a tabela suplementar:
   SiO2 42,2%, TiO2 5,09%, Al2O3 15,7%, FeO 12,4%, MgO 10,3%, CaO 11,5%,
   Na2O 0,24% e K2O 0,07%.
2. A curva de diametro Apollo 17 foi integrada sem divergencias.
3. A interface informa que o experimento ocorreu na Terra.
4. A janela quantitativa esta limitada aos dias 4 a 20.
5. O dia 13 nao e apresentado como observacao real.
6. A faixa observada e exibida para comunicar variabilidade.
7. O frontend evita chamar a metrica de regressao de `accuracy`.
8. O protocolo informa as metricas globais e as metricas especificas ruins de
   Apollo 17.
9. O firmware distingue pressao interna de pressao externa lunar.
10. CO2 e radiacao estao marcados como sensores indisponiveis no firmware.

## 5. Lacunas e inconsistencias

### 5.1 O cultivo nao ocorreu no espaco

O artigo demonstra crescimento em regolito lunar real, mas o experimento foi
executado em uma sala de crescimento terrestre, sob luzes, dentro de caixas
ventiladas. Portanto, a curva nao incorpora:

- gravidade lunar;
- radiacao lunar;
- vacuo;
- ciclos termicos da superficie;
- poeira lunar ativa em habitat;
- conveccao reduzida;
- dinamica de fluidos em gravidade parcial;
- atmosfera fechada de uma base lunar.

A expressao `Lua + Arabidopsis validado` deve ser entendida como
`Arabidopsis em regolito lunar, validado em laboratorio terrestre`.

### 5.2 Telemetria nao influencia o crescimento previsto

No modo Apollo 17, o diametro depende somente do dia. Aplicar irrigacao,
iluminacao ou temperatura pela Luna muda os indicadores, mas nao muda a curva
biologica prevista.

Isso impede que o sistema responda cientificamente a perguntas do tipo:

- quanto a planta crescera se a temperatura cair;
- qual o impacto de falta de agua;
- como luz e CO2 alteram biomassa;
- qual a recuperacao esperada apos uma intervencao.

### 5.3 Luna AI nao usa os modelos do projeto

A confianca da Luna e calculada por uma formula heuristica. Ela nao possui
calibracao, curva de confiabilidade, validacao externa ou propagacao de
incerteza. A mensagem `efeito confirmado` significa apenas que o valor interno
foi alterado conforme a regra, nao que uma resposta biologica foi confirmada.

### 5.4 Regras do frontend divergem das regras canonicas e do ESP32

Exemplos:

| Variavel | Frontend Luna | Regra canonica/ESP32 |
| --- | --- | --- |
| Temperatura preferencial | 20 a 26 C | normal entre 18 e 28 C |
| Umidade do ar | 54 a 70% | normal entre 40 e 70% |
| Umidade/agua baixa | abaixo de 45% | atencao abaixo de 40% |
| Ventilacao | efeito abstrato | liga acima de 28 C ou 70% |
| Luz | limiar em klx | ESP usa LDR: liga abaixo de 500 lux |

O frontend tambem usa `agua` como reservatorio e, ao mesmo tempo, como proxy de
umidade radicular. Sao grandezas diferentes.

### 5.5 CO2 e O2 sao estimativas sem modelo fisiologico

O calculo atual nao usa:

- concentracao em ppm;
- volume do habitat;
- area foliar;
- PPFD;
- fotoperiodo real;
- taxa fotossintetica;
- respiracao;
- biomassa;
- numero de plantas;
- vazao e renovacao de ar.

Mostrar massa em gramas sem intervalo de tempo e sem volume torna a leitura
insuficiente para uso operacional.

### 5.6 Luz nao e agronomicamente caracterizada

O frontend usa lux e o ESP32 usa LDR. Lux e ponderado pela visao humana e nao
mede diretamente a radiacao fotossinteticamente ativa. Para cultivo, seriam
necessarios PPFD, DLI, espectro e fotoperiodo.

### 5.7 Nutricao, pH e quimica dinamica estao incompletos

O artigo utilizou solucao Murashige e Skoog a 0,125x, pH 5,7, irrigada
diariamente por baixo atraves de Rockwool. O simulador nao modela esse protocolo.

O codigo calcula pH proximo de 6,24, mas nao o exibe como telemetria principal.
Nao existem EC, concentracoes ionicas, disponibilidade de N/P/K, toxicidade,
salinidade ou deplecao de nutrientes.

### 5.8 Estresse transcriptomico e simplificado

O indice de estresse do dia 20 e interpolado linearmente desde o dia zero apenas
para colorir o modelo 3D. Os dados transcriptomicos foram coletados no dia 20;
nao existe uma serie temporal que sustente essa interpolacao.

### 5.9 Outras culturas e planetas sao livres para execucao

Mesmo com etiquetas de dados estimados ou conceituais, o usuario consegue
iniciar ciclos e receber percentuais de sucesso para combinacoes sem modelo.
Esses percentuais podem parecer cientificos porque possuem casas decimais.

O contrato Python corretamente rejeita:

- outro corpo alem da Lua;
- outra especie alem de Arabidopsis Col-0;
- dias acima de 20;
- substratos nao suportados.

O frontend nao aplica essas mesmas restricoes.

### 5.10 Regioes planetarias e indicadores de missao sao cenograficos

Percentuais de luz, disponibilidade de agua, risco regional, produtividade,
agua reciclada, energia por kg, biomassa, ranking, sustentabilidade e status de
multiplos modulos nao sao derivados dos datasets.

### 5.11 Relatorio exagera o volume processado

Durante a geracao, a interface informa que esta integrando 2.480 amostras e
eventos. O relatorio final registra apenas um snapshot da telemetria, uma
analise por regras e metadados do estado atual.

### 5.12 NASA POWER nao valida a estufa lunar

O classificador terrestre obteve 98,9% de acuracia, mas usa temperatura,
umidade, pressao e precipitacao de Guarulhos. Os rotulos de risco foram gerados
por regras aplicadas as mesmas variaveis.

Esse modelo demonstra o pipeline de classificacao. Ele nao comprova previsao de
risco de uma box espacial e nao e carregado pelo simulador web.

## 6. O que falta para uma simulacao mais real

### Prioridade critica

1. Criar um contrato unico de dados consumido por Python, ESP32 e frontend.
2. Bloquear ou marcar explicitamente configuracoes fora do dominio validado.
3. Substituir constantes duplicadas do JavaScript por JSON gerado pelo pipeline.
4. Integrar telemetria real/simulada do ESP32 via Web Serial, MQTT ou WebSocket.
5. Unificar os guardrails e a logica de risco com `src/spacefarm_box/risco.py`.
6. Separar claramente `sensor`, `estimativa`, `modelo`, `referencia externa` e
   `dado experimental`.
7. Fazer a Luna emitir comandos de atuador auditaveis, com limites, histerese,
   confirmacao e possibilidade de reversao.

### Prioridade cientifica alta

1. Modelar crescimento condicionado por temperatura, umidade radicular, PPFD,
   fotoperiodo, CO2 e nutrientes.
2. Tratar incerteza com intervalos de predicao ou simulacao Monte Carlo.
3. Exibir primeiro as metricas especificas do substrato selecionado.
4. Incorporar o protocolo real: 900 mg, Rockwool, MS 0,125x, pH 5,7,
   irrigacao diaria e desbaste nos dias 6 a 8.
5. Separar germinacao, sobrevivencia, diametro, biomassa e produtividade.
6. Modelar estresse transcriptomico apenas onde existem dados ou marcar como
   hipotese.
7. Adicionar comparacao JSC-1A versus Apollo 11, 12 e 17 no frontend.

### Prioridade de instrumentacao

1. Sensor de CO2 NDIR.
2. Sensor PAR/PPFD no lugar de LDR como metrica agronomica.
3. pH e EC da solucao.
4. Temperatura e oxigenacao da zona radicular.
5. Vazao da bomba, nivel de reservatorio e consumo real de agua.
6. Potencia eletrica dos LEDs, bomba e ventilacao.
7. Camera calibrada para area de roseta, cor, anomalias e taxa de crescimento.
8. Dosimetro caso radiacao seja uma variavel experimental da box.

### Prioridade de engenharia

1. Backend de missoes, series temporais, usuarios e versionamento de modelos.
2. Persistencia em banco em vez de somente `localStorage`.
3. Testes automatizados do frontend e testes de contrato end-to-end.
4. Versionamento de protocolo, dataset, modelo, firmware e configuracao em cada
   relatorio.
5. Alarmes fail-safe independentes da Luna AI.
6. Autenticacao, autorizacao, TLS e assinatura dos registros.
7. Modo replay para reproduzir uma missao usando telemetria historica.

## 7. Arquitetura recomendada

```text
ESP32 / simulador de hardware
    -> MQTT ou WebSocket
    -> servico de ingestao e validacao
    -> banco de series temporais
    -> motor de regras de seguranca
    -> modelo biologico com incerteza
    -> motor Luna de recomendacao
    -> fila de comandos com confirmacao
    -> frontend SpaceFarm Box
```

Cada dado deve carregar:

- valor e unidade;
- timestamp;
- origem;
- qualidade;
- sensor ou modelo responsavel;
- versao do protocolo;
- versao do firmware;
- versao do modelo;
- intervalo de incerteza;
- estado `medido`, `estimado`, `previsto` ou `conceitual`.

## 8. Criterios para chamar de gemeo digital

Antes de usar o termo `gemeo digital validado`, o sistema deveria demonstrar:

1. sincronizacao continua com uma box fisica;
2. calibracao documentada dos sensores;
3. modelo capaz de reproduzir a trajetoria observada da box;
4. resposta biologica condicionada aos controles;
5. validacao prospectiva em ciclos nao usados no treino;
6. quantificacao de incerteza;
7. deteccao de dados fora do dominio;
8. controle seguro com confirmacao de atuadores;
9. rastreabilidade completa de dados e modelos.

## 9. Veredito

### O que pode ser afirmado

O projeto integra de forma rastreavel dados reais de Arabidopsis cultivada em
regolito Apollo, reproduz a curva Apollo 17 do pipeline e demonstra como uma
interface de agricultura espacial poderia monitorar uma box, aplicar regras de
controle e registrar decisoes.

### O que nao pode ser afirmado ainda

O sistema nao prediz de forma validada como uma planta se desenvolveria na Lua,
em Marte, na ISS, em Europa ou no Gateway. Tambem nao demonstra que as
intervencoes da Luna melhorariam crescimento, produtividade ou sobrevivencia.

### Posicionamento recomendado

Apresentar o produto como:

> Plataforma experimental de simulacao e controle de uma box terrestre para
> pesquisa em agricultura espacial, com um modulo de Arabidopsis em regolito
> Apollo calibrado por dados de laboratorio e cenarios extraterrestres
> conceituais.

Esse posicionamento e tecnicamente defensavel e preserva o valor real do
projeto sem atribuir ao modelo uma validacao que os dados ainda nao sustentam.

## 10. Fontes principais

- Paul, Elardo e Ferl (2022), Communications Biology:
  https://www.nature.com/articles/s42003-022-03334-8
- NASA Moon Facts:
  https://science.nasa.gov/moon/facts/
- NASA Advanced Plant Habitat:
  https://science.nasa.gov/mission/advanced-plant-habitat/
- NASA Plant Research guide:
  https://www.nasa.gov/wp-content/uploads/2023/07/np-2023-jsc-plant-research-mini-book508c.pdf
- NASA Technical Memorandum sobre radiacao e blindagem:
  https://ntrs.nasa.gov/api/citations/20220002905/downloads/NESC-RP-20-01589_NASA-TM-20220002905final.pdf
