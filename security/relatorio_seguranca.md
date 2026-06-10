ETAPA 9 — SEGURANÇA DIGITAL E COGNITIVE SECURITY

1. Objetivo da Etapa

A nona etapa do projeto SpaceFarm Box tem como objetivo analisar os aspectos de segurança digital da solução. Como o projeto envolve coleta de dados por sensores, processamento em Python, armazenamento em arquivos, uso de modelos de Inteligência Artificial, banco de dados e serviços em nuvem, é necessário compreender quais riscos podem afetar a solução e quais medidas podem ser aplicadas para reduzir esses riscos.

A segurança digital é importante porque o SpaceFarm Box trabalha com dados ambientais que apoiam decisões em ambientes sensíveis, como uma estufa lunar simulada, uma base remota terrestre ou um sistema de monitoramento ambiental inteligente. Caso esses dados sejam alterados, interceptados ou perdidos, a tomada de decisão pode ser comprometida.


2. Fluxo dos Dados na Solução

O fluxo de dados do SpaceFarm Box ocorre em várias etapas:

1. Os sensores conectados ao ESP32 coletam dados ambientais, como temperatura, umidade do ar e umidade do solo.
2. O ESP32 classifica localmente o risco como NORMAL, ATENÇÃO ou CRÍTICO.
3. Os dados são registrados em arquivos CSV ou JSON.
4. A aplicação em Python lê, valida, organiza e processa esses dados.
5. O dataset real da NASA POWER é utilizado para análise estatística, Machine Learning e Redes Neurais.
6. Os dados podem ser armazenados em banco de dados relacional.
7. Na arquitetura em nuvem, arquivos JSON podem ser enviados para um bucket S3.
8. O envio do arquivo ao S3 aciona uma função Lambda.
9. A Lambda processa o arquivo e insere os registros em um banco RDS.
10. O CloudWatch registra logs da execução para auditoria e monitoramento.

Esse fluxo mostra que os dados passam por diferentes camadas: dispositivo embarcado, aplicação local, arquivos, modelos de IA, banco de dados e nuvem.


3. Arquitetura de Segurança Simplificada

A arquitetura de segurança do SpaceFarm Box pode ser representada da seguinte forma:

[Sensores ESP32]
        ↓
[Validação local das leituras]
        ↓
[Arquivo CSV/JSON]
        ↓
[Verificação de integridade com hash]
        ↓
[Aplicação Python]
        ↓
[Modelos de Machine Learning e Redes Neurais]
        ↓
[Armazenamento em banco de dados]
        ↓
[Envio para nuvem]
        ↓
[S3 → Lambda → RDS → CloudWatch]
        ↓
[Monitoramento, logs e auditoria]

Essa arquitetura permite identificar pontos em que mecanismos de proteção podem ser aplicados.


4. Principais Ameaças Digitais

As principais ameaças digitais que podem afetar o SpaceFarm Box são:

Interceptação de dados:
Pode ocorrer quando dados são transmitidos entre sistemas sem proteção adequada. Um atacante poderia capturar informações ambientais durante a comunicação.

Manipulação de dados:
Um arquivo CSV ou JSON poderia ser alterado antes de ser analisado. Isso poderia gerar classificações erradas de risco.

Falhas em sensores ou dispositivos conectados:
Sensores defeituosos ou mal configurados podem gerar leituras incorretas, afetando a classificação do sistema.

Exposição de credenciais:
Senhas, chaves de API e dados de acesso ao banco podem ser expostos caso sejam armazenados diretamente no código.

Ataques de negação de serviço:
Um sistema em nuvem pode receber muitas requisições ou muitos arquivos, prejudicando o funcionamento da Lambda, banco ou aplicação.

Falhas em APIs:
Serviços externos, como APIs de dados ambientais, podem ficar indisponíveis ou retornar dados incompletos.

Uso indevido de modelos de IA:
Modelos de Machine Learning ou Redes Neurais podem ser usados de forma incorreta, gerando decisões sem validação humana.

Manipulação do dataset:
Caso o dataset usado para treinar o modelo seja alterado, o desempenho do modelo pode ser prejudicado.


5. Medidas de Proteção

Para reduzir os riscos identificados, o SpaceFarm Box pode adotar as seguintes medidas:

Uso de HTTPS:
Sempre que houver comunicação entre sistemas, o tráfego deve ser feito por canais seguros.

Proteção de credenciais:
Senhas, chaves de API e dados de conexão devem ser armazenados em variáveis de ambiente ou serviços seguros, e não diretamente no código.

Controle de permissões:
Na nuvem, cada serviço deve ter apenas as permissões necessárias para executar sua função.

Logs e auditoria:
O CloudWatch pode registrar execuções da Lambda, erros, arquivos processados e registros inseridos no banco.

Validação de dados:
Antes de processar uma leitura, o sistema deve verificar se os valores estão dentro de faixas coerentes.

Hash de arquivos:
O hash SHA-256 pode ser usado para verificar se um arquivo foi alterado.

Backup dos dados:
Arquivos e bancos de dados devem ter cópias de segurança.

Controle de acesso ao banco:
O banco deve permitir acesso apenas a usuários autorizados.

Monitoramento de anomalias:
Leituras muito fora do padrão devem gerar alertas ou exigir revisão.


6. Criptografia Simétrica

A criptografia simétrica utiliza a mesma chave para criptografar e descriptografar os dados.

Um exemplo comum de criptografia simétrica é o AES.

No SpaceFarm Box, a criptografia simétrica poderia ser usada para proteger arquivos sensíveis armazenados localmente, como arquivos CSV ou JSON contendo leituras ambientais, caso esses dados fossem considerados críticos.

Exemplo de aplicação no projeto:

Um arquivo com leituras ambientais poderia ser criptografado antes de ser enviado para armazenamento externo. Apenas sistemas autorizados com a chave correta poderiam ler o conteúdo.


7. Criptografia Assimétrica

A criptografia assimétrica utiliza duas chaves: uma chave pública e uma chave privada.

A chave pública pode ser compartilhada, enquanto a chave privada deve ser mantida em segredo. Um exemplo comum é o RSA.

No SpaceFarm Box, a criptografia assimétrica poderia ser usada em comunicações seguras ou para troca segura de chaves entre sistemas.

Exemplo de aplicação no projeto:

Uma base remota poderia usar a chave pública do centro de controle para proteger uma mensagem. Apenas o centro de controle, com a chave privada correspondente, conseguiria ler o conteúdo.


8. Hash SHA-256

O hash é uma função que transforma um conteúdo em uma sequência fixa de caracteres. O SHA-256 é um exemplo de função hash.

O hash não é usado para esconder dados, mas para verificar integridade.

No SpaceFarm Box, o SHA-256 pode ser usado para verificar se um arquivo foi alterado.

Exemplo:

Se o arquivo dataset_real_nasa_power.csv gerar um determinado hash, esse valor pode ser registrado. Caso alguém altere o arquivo, o novo hash será diferente, indicando que houve mudança no conteúdo.

Foi criado um exemplo em Python para calcular o hash SHA-256 do arquivo dataset_real_nasa_power.csv. Esse exemplo demonstra como verificar a integridade dos dados utilizados no projeto.


9. Proteção de Credenciais

As credenciais são informações sensíveis, como:

- Senha do banco de dados;
- Chave de acesso da AWS;
- Token de API;
- Usuário e senha do RDS;
- Chaves de serviços externos.

No SpaceFarm Box, essas informações não devem ficar escritas diretamente no código.

A prática correta é usar:

- Variáveis de ambiente;
- Arquivos .env não enviados ao GitHub;
- AWS Secrets Manager;
- Permissões IAM;
- Configurações protegidas na Lambda.

Na etapa de Cloud Computing, por exemplo, a Lambda usa variáveis de ambiente para armazenar DB_HOST, DB_USER, DB_PASSWORD, DB_NAME e DB_PORT.


10. Riscos Relacionados à Inteligência Artificial

Além dos riscos tradicionais de segurança, o SpaceFarm Box também possui riscos relacionados à Inteligência Artificial.

Os principais são:

Manipulação dos dados de treino:
Caso o dataset seja alterado, o modelo pode aprender padrões incorretos.

Viés nos dados:
Se os dados usados no treinamento não representarem bem o cenário, o modelo pode ter baixo desempenho.

Erro de classificação:
O modelo pode classificar uma situação crítica como normal ou uma situação normal como crítica.

Uso sem validação:
As previsões do modelo não devem ser usadas de forma isolada em decisões críticas sem validação humana ou regras de segurança adicionais.

Falta de explicabilidade:
Modelos mais complexos podem ser difíceis de interpretar, dificultando a compreensão do motivo de uma decisão.

Para reduzir esses riscos, o projeto utiliza relatórios de classificação, matriz de confusão, análise de overfitting/underfitting, gráficos de desempenho e explicações sobre as variáveis utilizadas.


11. Frameworks de Segurança

ISO 27001:
A ISO 27001 é uma norma voltada para gestão da segurança da informação. No SpaceFarm Box, ela se relaciona com a proteção dos dados ambientais, controle de acesso, gestão de riscos e proteção de credenciais.

ISO 42001:
A ISO 42001 está relacionada à governança de sistemas de Inteligência Artificial. No projeto, ela se conecta à necessidade de controlar, documentar e avaliar o uso dos modelos de IA.

NIST CSF:
O NIST Cybersecurity Framework ajuda organizações a identificar, proteger, detectar, responder e recuperar sistemas diante de riscos cibernéticos. No SpaceFarm Box, pode ser usado para organizar medidas de segurança em sensores, aplicação Python, nuvem e banco de dados.

NIST AI RMF:
O NIST AI Risk Management Framework é voltado para gestão de riscos em sistemas de Inteligência Artificial. No projeto, ele se conecta à análise de riscos dos modelos de Machine Learning e Redes Neurais, considerando confiabilidade, explicabilidade e possíveis falhas de classificação.


12. Relação dos Frameworks com o SpaceFarm Box

Os frameworks ajudam a organizar a segurança do projeto da seguinte forma:

ISO 27001:
Ajuda a proteger informações, credenciais, arquivos, banco de dados e acessos.

ISO 42001:
Ajuda a documentar e controlar o uso responsável dos modelos de IA.

NIST CSF:
Ajuda a estruturar a segurança em etapas: identificar, proteger, detectar, responder e recuperar.

NIST AI RMF:
Ajuda a avaliar riscos específicos de IA, como erro de modelo, manipulação de dados e uso indevido das previsões.

Esses frameworks não precisam ser implementados completamente no protótipo acadêmico, mas servem como referência para mostrar como a solução poderia evoluir em um ambiente real.


13. Tabela de Ameaças e Mitigações

Ameaça: Interceptação de dados
Mitigação: Uso de HTTPS, criptografia e controle de acesso.

Ameaça: Alteração de arquivos CSV ou JSON
Mitigação: Uso de hash SHA-256 para verificar integridade.

Ameaça: Exposição de credenciais
Mitigação: Uso de variáveis de ambiente, Secrets Manager e arquivos .env protegidos.

Ameaça: Falha em sensores
Mitigação: Validação de faixas, redundância de sensores e alertas de inconsistência.

Ameaça: Ataques de negação de serviço
Mitigação: Limites de requisição, monitoramento e logs.

Ameaça: Manipulação do dataset de treino
Mitigação: Controle de versão, hash, auditoria e validação antes do treinamento.

Ameaça: Erro de classificação da IA
Mitigação: Métricas de avaliação, matriz de confusão e revisão humana em decisões críticas.

Ameaça: Falha na Lambda ou no RDS
Mitigação: CloudWatch, logs, alarmes e retry controlado.


14. Exemplo de Uso de Hash no Projeto

Foi criado um script em Python chamado exemplo_hash_sha256.py.

Esse script calcula o hash SHA-256 do arquivo dataset_real_nasa_power.csv. O objetivo é demonstrar como verificar a integridade de um arquivo usado no projeto.

Se o arquivo for alterado, o hash gerado será diferente. Isso permite identificar mudanças não autorizadas ou acidentais nos dados.

Esse exemplo é simples, mas mostra como conceitos de segurança podem ser aplicados diretamente ao SpaceFarm Box.


15. Segurança na Etapa de Cloud Computing

Na etapa de Cloud Computing, o fluxo previsto é:

S3 → Lambda → RDS → CloudWatch

Nesse fluxo, alguns cuidados são necessários:

- O bucket S3 deve ter permissões restritas;
- A Lambda deve ter permissão apenas para ler os arquivos necessários;
- As credenciais do banco devem ficar em variáveis de ambiente ou serviço seguro;
- O RDS deve ter regras de acesso controladas;
- O CloudWatch deve registrar logs para auditoria;
- O banco deve receber apenas dados validados.

Essa estrutura permite demonstrar automação em nuvem com monitoramento e rastreabilidade.


16. Segurança no ESP32

Na camada embarcada, os principais riscos são:

- Falha de sensor;
- Leitura incorreta;
- Travamento do dispositivo;
- Alteração física do circuito;
- Envio de dados incorretos.

Como medidas de proteção, o projeto utiliza:

- Faixas de validação;
- Classificação local de risco;
- Alertas visuais e sonoros;
- Controle temporal das leituras;
- Separação dos níveis NORMAL, ATENÇÃO e CRÍTICO.

Em uma versão real, também seria possível adicionar autenticação do dispositivo e comunicação criptografada.


17. Segurança nos Modelos de Machine Learning e Redes Neurais

Os modelos de Machine Learning e Redes Neurais precisam ser avaliados antes de serem usados.

No SpaceFarm Box, foram utilizadas:

- Acurácia de treino;
- Acurácia de teste;
- Matriz de confusão;
- Relatório de classificação;
- Curva de loss;
- Acurácia de validação;
- Análise de overfitting e underfitting.

Essas métricas ajudam a verificar se o modelo está aprendendo corretamente e se consegue generalizar para novos dados.

Também é importante manter registro da versão do modelo, dataset usado, data de treinamento e desempenho obtido.


18. Conclusão da Etapa 9

A Etapa 9 demonstrou a importância da segurança digital no projeto SpaceFarm Box. Foram analisados o fluxo dos dados, as principais ameaças digitais, medidas de proteção, conceitos de criptografia, hash, proteção de credenciais, riscos em IA e frameworks de segurança.

O projeto mostrou que uma solução cognitiva para monitoramento ambiental não depende apenas de sensores e modelos de IA. Ela também precisa proteger seus dados, validar informações, controlar acessos, monitorar falhas e registrar evidências.

Com essa etapa, o SpaceFarm Box passa a ter uma visão mais completa de segurança, conectando dados, IA, nuvem e proteção digital dentro do contexto da nova economia espacial.


## 19. Controles Implementados no Repositório

Além das recomendações conceituais, a versão atual implementa controles
verificáveis:

- validação de tipo, faixa, modo e coerência do risco em arquivos e na Lambda;
- recálculo do risco no servidor antes da persistência;
- gravação atômica dos arquivos locais para reduzir corrupção parcial;
- limite de tamanho e quantidade de registros por arquivo S3;
- idempotência da ingestão por hash do objeto e índice do registro;
- transações com `commit` e `rollback` no RDS;
- restrições `CHECK`, chaves únicas e índices nos bancos;
- metadados de treinamento com SHA-256 do dataset e dos modelos;
- métricas específicas para a classe `CRITICO`;
- testes automatizados e análise estática executados no CI.

Artefatos `pickle`/`joblib` somente devem ser carregados quando sua origem e
hash forem confiáveis, pois esses formatos podem executar código durante a
desserialização. Em produção, as credenciais do banco devem sair de variáveis
simples da Lambda para o AWS Secrets Manager, com rotação, TLS e acesso por IAM
de privilégio mínimo.


## ETAPA 3 — Criptografia e Proteção de Dados

### Mecanismos implementados

**SHA-256 (integridade):** verifica que arquivos não foram alterados.
Aplicado em: datasets, modelos .pkl, arquivo de proveniência.

**AES-256-GCM (simétrica):** cifra leituras do sensor ESP32 antes
do envio para S3/Lambda. Mitiga: interceptação em trânsito (MitM).
AES-GCM é AEAD — garante confidencialidade e autenticidade numa só operação.

**RSA-2048 PSS (assimétrica):** assina o hash do dataset de
Arabidopsis antes da publicação. Mitiga: envenenamento de dados
de treinamento (data poisoning do modelo ML).

### Relação com ameaças da Etapa 2
- Interceptação de dados → AES-GCM no envio ESP32→S3
- Manipulação de dados de IA → RSA na publicação do dataset
- Verificação de integridade de arquivos → SHA-256 nos metadados

### Script desenvolvido
Arquivo: security/exemplo_criptografia.py

```
======================================================
SpaceFarm Box — Demonstração de Criptografia
======================================================
[1] SHA-256 da leitura: 35e8a61ae52a9d07b1f585269da5b8768d7c902428cec3bb7f21e3b7d4a1e25d
[2] AES-GCM: leitura cifrada (97 bytes)
[3] AES-GCM: decifrado OK — dados íntegros
[4] SHA-256 do dataset: 9a5a86746b27388d723bb7ef92ee2233ba456803697a957ed58effb60cc443b4
[5] RSA: assinatura gerada (256 bytes)
[6] RSA: verificação VÁLIDA ✓
[7] RSA adulterado: verificação INVÁLIDA ✗ (proteção funcionando)
======================================================
Fim da demonstração
======================================================
```

## Atualizacao 2026 - Dataset lunar integrado

O simulador passou a utilizar tambem o arquivo
`data/integrated_dataset/spacefarm_dataset_lunar_plant_integrado.json`. Esse
dataset combina referencias reais da NASA e de experimentos com Arabidopsis
com variaveis operacionais modeladas para uma estufa pressurizada.

Do ponto de vista de seguranca, a origem de cada variavel, a versao do arquivo,
o hash e a distincao entre dado observado e dado modelado devem acompanhar a
telemetria. A alteracao indevida de radiacao, dose interna, pressao, O2, CO2,
poeira ou crescimento pode mudar a classificacao NORMAL, ATENCAO ou CRITICO e
as recomendacoes da Luna AI.

O dataset integrado nao e uma medicao de uma estufa lunar real. Essa limitacao
deve permanecer visivel na interface, nos relatorios e nos metadados para
evitar interpretacao cientifica incorreta.
