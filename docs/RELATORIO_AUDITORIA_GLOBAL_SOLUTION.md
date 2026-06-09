# Relatorio de Auditoria - Global Solution 2026.1

## SpaceFarm Box

**Data da auditoria:** 9 de junho de 2026  
**Integrantes:** Arthur Lins Ocanha RM 570110; Lethicia Dias Pereira RM
571431; Rafael Hideki Yamada RM 571041.

## 1. Criterios de classificacao

- **Concluido:** requisito coerente com o enunciado, implementado, testado e
  executavel localmente.
- **Pendente:** depende de implantacao, gravacao, captura de evidencia ou
  infraestrutura externa ainda nao presente no projeto.
- **Errado/corrigido:** item que estava tecnicamente incorreto ou incoerente e
  foi corrigido durante esta auditoria.

Codigo local funcional nao e considerado prova de producao. AWS, Oracle real,
placa fisica e Wokwi precisam de evidencias externas.

## 2. Resultado executivo

| Area | Estado atual | Conclusao |
| --- | --- | --- |
| Python | Concluido | Aplicacao, persistencia, validacao, relatorio e PDF |
| AICSS / ESP32 | Concluido localmente | Firmware compila; video demonstrativo pendente |
| Statistical Computing | Concluido | Base real, tabelas, graficos, medidas e PDF |
| Machine Learning | Concluido tecnicamente | Notebook e slides prontos; video pendente |
| Redes Neurais | Concluido tecnicamente | MLP, Early Stopping, notebook e slides; video pendente |
| Cognitive Data Science | Concluido localmente | SQL, modelo, Python e PDF; prints Oracle pendentes |
| Cloud Computing | Concluido localmente | S3/Lambda/RDS testados com mocks; implantacao pendente |
| Cognitive Security | Concluido | OSINT real, analise, criptografia e PDF |
| Simulador web | Concluido | Frontend WebGL, Luna AI, Web Serial e testes |
| Pitch integrado | Parcial | Roteiro e slides prontos; gravacao nao existe |

## 3. Evidencias de validacao

### Testes e qualidade

- `python -m pytest`: **suíte completa aprovada**.
- `python -m ruff check .`: **sem erros**.
- `python -m compileall`: todos os modulos Python compilam.
- `node --check`: os tres JavaScripts do simulador possuem sintaxe valida.
- PlatformIO: firmware ESP32 compilado com sucesso.
- Uso do firmware: 22.404 bytes de RAM (6,8%) e 330.961 bytes de flash
  (25,3%).
- Diagrama Wokwi: 23 componentes, 53 conexoes e 17 ligacoes de pinos
  validadas.
- Smoke test em Edge headless: HTML, CSS, JavaScript, WebGL, texturas e
  protocolo Apollo 17 carregaram por HTTP.

### Dados e modelos reproduzidos

- NASA POWER: 365 registros reais de 2025 baixados pela API.
- Agricultura lunar: 256 observacoes integradas a partir dos suplementos de
  Paul, Elardo e Ferl (2022).
- NASA DONKI: 41 eventos solares coletados, sendo quatro coincidentes com dias
  do experimento.
- Arvore de Decisao: acuracia LOPO 0,8711 e F1 macro 0,8702.
- MLP: acuracia LOPO 0,8125 e F1 macro 0,8102.
- Regressao de crescimento: R2 0,7497, MAE 1,663 mm e RMSE 2,597 mm.
- Notebooks de ML e RNA mantidos sem saidas antigas; as celulas reproduzem os
  artefatos versionados.

## 4. Auditoria por disciplina

### 4.1 Python

**Requisitos atendidos**

- problema alinhado a nova economia espacial;
- cadastro de multiplas leituras;
- listas, dicionarios, funcoes, condicionais e repeticao;
- validacao de entrada e tratamento de erros;
- leitura e gravacao de CSV/JSON/TXT;
- classificacao automatica NORMAL, ATENCAO e CRITICO;
- relatorio e indicadores de decisao;
- contrato cientifico separado para simulacao agricola.

**Entregaveis existentes**

- `apps/cli/spacefarm_box.py`;
- `apps/cli/simular_cultivo_espacial.py`;
- `apps/cli/RELATORIO_PYTHON.pdf`.

**Estado:** concluido.

### 4.2 AICSS / ESP32

**Requisitos atendidos**

- sensores DHT22, BME280, umidade de solo e luminosidade;
- atuadores bomba, ventilacao, luz, LED RGB e buzzer;
- botoes e comandos por serial;
- tres niveis de alerta;
- coleta temporizada com `millis()`;
- condicionais, repeticao, histerese e redundancia;
- telemetria JSON e curvas do modelo vegetal.

**Validacao realizada**

- `pio run` concluido;
- diagrama e pinagem validados automaticamente.

**Pendente**

- video de ate cinco minutos mostrando as medicoes mudando no Wokwi ou
  hardware real;
- prints ou gravacao da simulacao em execucao.

**Estado:** implementacao concluida; evidencia audiovisual pendente.

### 4.3 Statistical Computing with R & Python

**Requisitos atendidos**

- base real NASA POWER, nao artificial;
- tabela quantitativa discreta com `risco_codigo` 0, 1 e 2;
- tabela quantitativa continua de temperatura por classes;
- grafico de barras e histograma com titulos, eixos e cores;
- media, mediana, moda, minimo, maximo, amplitude, variancia, desvio padrao,
  coeficiente de variacao e quartis;
- interpretacao e relatorio em PDF.

**Entregaveis existentes**

- `data/dataset_real_nasa_power.csv`;
- `analytics/statistics/analise_estatistica.py`;
- `analytics/statistics/resultados/relatorio_estatistico_spacefarm_box.pdf`;
- tabelas CSV e graficos PNG.

**Estado:** concluido.

### 4.4 Machine Learning & Modeling

**Requisitos atendidos**

- dados estruturados reais e contextualizados;
- EDA, estatisticas, graficos e descricao das variaveis;
- imputacao, padronizacao e separacao por grupos;
- Arvore de Decisao com hiperparametros;
- validacao Leave-One-Plate-Out e busca interna;
- acuracia, F1, recall, matriz de confusao e analise de generalizacao;
- notebook executado e slides.

**Observacao sobre a rubrica**

O PDF de ML mistura requisitos de modelos classicos com itens de rede neural,
como funcao de ativacao e loss. Esses conceitos nao se aplicam a uma Arvore de
Decisao. Eles estao demonstrados no entregavel de Redes Neurais.

**Pendente**

- video pitch de ate cinco minutos.

**Estado:** parte tecnica concluida; video pendente.

### 4.5 Fundamentos de Redes Neurais

**Requisitos atendidos**

- MLPClassifier com camadas 64 e 32;
- ativacao ReLU e saida logistica binaria;
- StandardScaler;
- Early Stopping com paciencia de 20 epocas;
- loss de treino e acuracia de validacao apresentadas separadamente;
- validacao externa LOPO;
- analise de overfitting/underfitting;
- notebook executado, graficos e slides.

O scikit-learn nao expoe diretamente a loss interna de validacao do
`MLPClassifier`; o projeto nao apresenta acuracia como se fosse loss.

**Pendente**

- video pitch de ate cinco minutos.

**Estado:** parte tecnica concluida; video pendente.

### 4.6 Cognitive Data Science / Oracle

**Requisitos atendidos**

- cenario, objetivo e dados descritos;
- cinco tabelas em 1FN;
- PK, FK, tipos adequados e restricoes;
- pelo menos cinco `INSERT INTO` por tabela;
- medicoes reais de diametro com fonte;
- script Python com `oracledb`, JOINs e relatorio agregado;
- modelo relacional e relatorio PDF.

**Entregaveis existentes**

- `deliverables/oracle/spacefarm_schema.sql`;
- `deliverables/oracle/spacefarm_oracle.py`;
- `deliverables/oracle/modelo_relacional.png`;
- `deliverables/oracle/RELATORIO_COGNITIVE_DATA_SCIENCE.pdf`.

**Pendente**

- executar o SQL em Oracle SQL Developer;
- capturar prints das cinco tabelas e consultas;
- capturar a execucao Python conectada ao Oracle real;
- montar o ZIP final da disciplina com essas evidencias.

**Estado:** implementacao local concluida; prova em Oracle pendente.

### 4.7 Plataformas, Servicos Cognitivos & Cloud Computing

**Fluxo implementado**

`simulador -> JSON -> S3 -> Lambda -> RDS MySQL -> CloudWatch`

**Requisitos atendidos localmente**

- Lambda le evento S3;
- o mesmo JSON do simulador e aceito sem conversao manual;
- validacao de tipos, faixas, rotulo e SHA-256;
- SQL parametrizado;
- transacao, rollback e fechamento de conexao;
- idempotencia por chave unica do arquivo S3;
- schema RDS e consultas de exploracao;
- logs que o CloudWatch captura automaticamente;
- testes de sucesso, erro, duplicata, S3 e RDS.

**Pendente de producao**

- bucket S3 real e objeto enviado;
- trigger S3 configurado;
- Lambda publicada com Layer/ZIP;
- RDS MySQL criado e schema executado;
- rede, security groups, TLS e Secrets Manager;
- log real no CloudWatch;
- consulta real no MySQL Workbench;
- evidencia de reprocessamento idempotente.

Sem essas capturas, a disciplina deve ser apresentada como implementada e
testada localmente, nao como implantada em producao.

**Estado:** codigo concluido; producao e evidencias pendentes.

### 4.8 Cognitive Security

**Requisitos atendidos**

- OSINT com NASA DONKI, fontes e metodologia;
- tabelas, filtros, estatisticas e grafico;
- arquitetura e fluxo dos dados;
- ameacas e mitigacoes;
- ISO 27001, ISO 42001, NIST CSF e NIST AI RMF;
- SHA-256, AES-256-GCM e RSA-2048-PSS;
- demonstracao de adulteracao e assinatura invalida;
- relatorio final em PDF.

**Estado:** concluido.

### 4.9 Simulador web

**Concluido**

- frontend estatico sem dependencias externas;
- Lua e Marte em WebGL com texturas locais;
- simulacao fisica e biologica;
- Luna AI deterministica e auditavel;
- relatorios e logs locais;
- Web Serial com ESP32;
- contrato Apollo 17 sincronizado com o CSV do modelo;
- smoke test em navegador.

**Estado:** concluido.

## 5. Itens errados encontrados e corrigidos

1. A analise estatistica usava uma variavel qualitativa como discreta.
   Agora usa `risco_codigo`, quantitativa discreta.
2. O projeto nao possuia o PDF estatistico obrigatorio. O PDF foi gerado com
   seis paginas, tabelas, graficos e interpretacoes.
3. `oracledb` e `cryptography` nao estavam sincronizados no `pyproject.toml`.
4. Os testes de Oracle, Cloud e narrativa nao faziam parte do `pytest` padrao.
5. O JSON do simulador nao era aceito pela Lambda descrita na narrativa.
6. O SQL Oracle continha massa, clorofila e pH sem proveniencia no dataset.
   Foram substituidos por diametros reais.
7. Probabilidades SQL eram valores arbitrarios proximos do F1 global. Foram
   substituidas por inferencias reproduzidas.
8. O relatorio da MLP dizia incorretamente que a saida possuia tres neuronios
   softmax. O problema e binario e usa saida logistica.
9. A referencia principal citava periodico, titulo e DOI incorretos. A fonte
   correta e Communications Biology 5, 382,
   DOI `10.1038/s42003-022-03334-8`.
10. O roteiro afirmava uma quantidade fixa e incorreta de testes. Agora orienta
    mostrar a execucao real.
11. Faltavam notebooks, slides e PDFs de varias disciplinas. Eles foram
    adicionados e os notebooks foram executados.
12. O CLI podia importar uma instalacao editavel antiga de outro diretorio.
    Agora prioriza explicitamente a raiz atual.

## 6. Pendencias prioritarias

1. Implantar e registrar o fluxo AWS completo.
2. Executar Oracle e capturar evidencias.
3. Gravar o pitch integrado com no maximo cinco minutos.
4. Gravar a demonstracao ESP32/Wokwi com sensores variando.
5. Conferir os formatos e limites de upload de cada portal antes de compactar.

## 7. Veredito

O projeto esta tecnicamente consistente e reproduzivel no ambiente local. Os
principais erros de contrato, estatistica, banco e referencia cientifica foram
corrigidos. O que impede classificar a Global Solution inteira como concluida
nao e codigo: sao as evidencias externas de AWS, Oracle, Wokwi/hardware e os
videos obrigatorios.
