-- ============================================================
-- SPACEFARM BOX
-- Banco de Dados Relacional - Oracle SQL Developer
-- Global Solution - Cognitive Data Science
-- ============================================================

-- ============================================================
-- 1. LIMPEZA DAS TABELAS ANTIGAS
-- Execute esta parte para evitar erro caso as tabelas já existam.
-- ============================================================

BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE TB_PREDICAO_RISCO CASCADE CONSTRAINTS';
EXCEPTION
    WHEN OTHERS THEN
        IF SQLCODE != -942 THEN
            RAISE;
        END IF;
END;
/

BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE TB_ALERTA CASCADE CONSTRAINTS';
EXCEPTION
    WHEN OTHERS THEN
        IF SQLCODE != -942 THEN
            RAISE;
        END IF;
END;
/

BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE TB_LEITURA_SENSOR CASCADE CONSTRAINTS';
EXCEPTION
    WHEN OTHERS THEN
        IF SQLCODE != -942 THEN
            RAISE;
        END IF;
END;
/

BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE TB_MODELO_PREDITIVO CASCADE CONSTRAINTS';
EXCEPTION
    WHEN OTHERS THEN
        IF SQLCODE != -942 THEN
            RAISE;
        END IF;
END;
/

BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE TB_SENSOR CASCADE CONSTRAINTS';
EXCEPTION
    WHEN OTHERS THEN
        IF SQLCODE != -942 THEN
            RAISE;
        END IF;
END;
/

BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE TB_AMBIENTE CASCADE CONSTRAINTS';
EXCEPTION
    WHEN OTHERS THEN
        IF SQLCODE != -942 THEN
            RAISE;
        END IF;
END;
/


-- ============================================================
-- 2. CRIAÇÃO DAS TABELAS
-- ============================================================

CREATE TABLE TB_AMBIENTE (
    id_ambiente      NUMBER(10)      NOT NULL,
    nome_ambiente    VARCHAR2(80)    NOT NULL,
    tipo_ambiente    VARCHAR2(40)    NOT NULL,
    localizacao      VARCHAR2(120)   NOT NULL,
    descricao        VARCHAR2(300),

    CONSTRAINT PK_TB_AMBIENTE PRIMARY KEY (id_ambiente),

    CONSTRAINT CK_AMBIENTE_TIPO CHECK (
        tipo_ambiente IN (
            'ESTUFA_LUNAR',
            'BASE_REMOTA_TERRA',
            'MODULO_TESTE',
            'ESTUFA_ANALOGO_TERRESTRE',
            'CENTRO_CONTROLE'
        )
    )
);


CREATE TABLE TB_SENSOR (
    id_sensor        NUMBER(10)      NOT NULL,
    id_ambiente      NUMBER(10)      NOT NULL,
    nome_sensor      VARCHAR2(80)    NOT NULL,
    tipo_sensor      VARCHAR2(50)    NOT NULL,
    unidade_medida   VARCHAR2(20)    NOT NULL,
    descricao        VARCHAR2(300),

    CONSTRAINT PK_TB_SENSOR PRIMARY KEY (id_sensor),

    CONSTRAINT FK_SENSOR_AMBIENTE FOREIGN KEY (id_ambiente)
        REFERENCES TB_AMBIENTE (id_ambiente),

    CONSTRAINT UQ_SENSOR_AMBIENTE UNIQUE (id_sensor, id_ambiente)
);


CREATE TABLE TB_LEITURA_SENSOR (
    id_leitura       NUMBER(10)      NOT NULL,
    id_ambiente      NUMBER(10)      NOT NULL,
    id_sensor        NUMBER(10)      NOT NULL,
    data_hora        DATE            NOT NULL,
    valor_medido     NUMBER(10,2)    NOT NULL,
    status_variavel  VARCHAR2(20)    NOT NULL,
    origem_dado      VARCHAR2(50)    NOT NULL,

    CONSTRAINT PK_TB_LEITURA_SENSOR PRIMARY KEY (id_leitura),

    CONSTRAINT FK_LEITURA_AMBIENTE FOREIGN KEY (id_ambiente)
        REFERENCES TB_AMBIENTE (id_ambiente),

    CONSTRAINT FK_LEITURA_SENSOR_AMBIENTE FOREIGN KEY (id_sensor, id_ambiente)
        REFERENCES TB_SENSOR (id_sensor, id_ambiente),

    CONSTRAINT CK_LEITURA_STATUS CHECK (
        status_variavel IN ('NORMAL', 'ATENCAO', 'CRITICO')
    ),

    CONSTRAINT CK_LEITURA_ORIGEM CHECK (
        origem_dado IN ('WOKWI_ESP32', 'NASA_POWER', 'SIMULACAO_LUNAR', 'S3_LAMBDA')
    )
);


CREATE TABLE TB_ALERTA (
    id_alerta         NUMBER(10)      NOT NULL,
    id_leitura        NUMBER(10)      NOT NULL,
    nivel_alerta      VARCHAR2(20)    NOT NULL,
    mensagem_alerta   VARCHAR2(300)   NOT NULL,
    acao_recomendada  VARCHAR2(300)   NOT NULL,
    data_alerta       DATE            NOT NULL,

    CONSTRAINT PK_TB_ALERTA PRIMARY KEY (id_alerta),

    CONSTRAINT FK_ALERTA_LEITURA FOREIGN KEY (id_leitura)
        REFERENCES TB_LEITURA_SENSOR (id_leitura),

    CONSTRAINT CK_ALERTA_NIVEL CHECK (
        nivel_alerta IN ('NORMAL', 'ATENCAO', 'CRITICO')
    )
);


CREATE TABLE TB_MODELO_PREDITIVO (
    id_modelo         NUMBER(10)      NOT NULL,
    nome_modelo       VARCHAR2(80)    NOT NULL,
    algoritmo         VARCHAR2(80)    NOT NULL,
    tipo_dataset      VARCHAR2(80)    NOT NULL,
    acuracia          NUMBER(5,2),
    data_treinamento  DATE            NOT NULL,
    status_modelo     VARCHAR2(30)    NOT NULL,

    CONSTRAINT PK_TB_MODELO_PREDITIVO PRIMARY KEY (id_modelo),

    CONSTRAINT CK_MODELO_STATUS CHECK (
        status_modelo IN ('EM_TESTE', 'VALIDADO', 'ARQUIVADO')
    ),

    CONSTRAINT CK_MODELO_ACURACIA CHECK (
        acuracia IS NULL OR acuracia BETWEEN 0 AND 100
    )
);


CREATE TABLE TB_PREDICAO_RISCO (
    id_predicao        NUMBER(10)      NOT NULL,
    id_modelo          NUMBER(10)      NOT NULL,
    id_leitura         NUMBER(10)      NOT NULL,
    risco_previsto     VARCHAR2(20)    NOT NULL,
    probabilidade      NUMBER(5,2)     NOT NULL,
    data_predicao      DATE            NOT NULL,

    CONSTRAINT PK_TB_PREDICAO_RISCO PRIMARY KEY (id_predicao),

    CONSTRAINT FK_PREDICAO_MODELO FOREIGN KEY (id_modelo)
        REFERENCES TB_MODELO_PREDITIVO (id_modelo),

    CONSTRAINT FK_PREDICAO_LEITURA FOREIGN KEY (id_leitura)
        REFERENCES TB_LEITURA_SENSOR (id_leitura),

    CONSTRAINT CK_PREDICAO_RISCO CHECK (
        risco_previsto IN ('NORMAL', 'ATENCAO', 'CRITICO')
    ),

    CONSTRAINT CK_PREDICAO_PROBABILIDADE CHECK (
        probabilidade BETWEEN 0 AND 100
    )
);

CREATE INDEX IX_SENSOR_AMBIENTE
    ON TB_SENSOR (id_ambiente);

CREATE INDEX IX_LEITURA_AMBIENTE_DATA
    ON TB_LEITURA_SENSOR (id_ambiente, data_hora);

CREATE INDEX IX_LEITURA_SENSOR_DATA
    ON TB_LEITURA_SENSOR (id_sensor, data_hora);

CREATE INDEX IX_ALERTA_NIVEL_DATA
    ON TB_ALERTA (nivel_alerta, data_alerta);

CREATE INDEX IX_PREDICAO_MODELO_DATA
    ON TB_PREDICAO_RISCO (id_modelo, data_predicao);


-- ============================================================
-- 3. INSERÇÃO DE DADOS
-- Cada tabela possui pelo menos 5 registros.
-- ============================================================

-- ------------------------------------------------------------
-- TB_AMBIENTE
-- ------------------------------------------------------------

INSERT INTO TB_AMBIENTE (
    id_ambiente,
    nome_ambiente,
    tipo_ambiente,
    localizacao,
    descricao
) VALUES (
    1,
    'Estufa Lunar Modulo 01',
    'ESTUFA_LUNAR',
    'Base lunar simulada',
    'Ambiente pressurizado para cultivo experimental em uma estufa lunar simulada.'
);

INSERT INTO TB_AMBIENTE (
    id_ambiente,
    nome_ambiente,
    tipo_ambiente,
    localizacao,
    descricao
) VALUES (
    2,
    'Base Remota Guarulhos',
    'BASE_REMOTA_TERRA',
    'Guarulhos - SP',
    'Ambiente terrestre usado como referencia real para monitoramento ambiental.'
);

INSERT INTO TB_AMBIENTE (
    id_ambiente,
    nome_ambiente,
    tipo_ambiente,
    localizacao,
    descricao
) VALUES (
    3,
    'Modulo Teste Wokwi',
    'MODULO_TESTE',
    'Simulador Wokwi',
    'Ambiente de simulacao do prototipo ESP32 com sensores e atuadores.'
);

INSERT INTO TB_AMBIENTE (
    id_ambiente,
    nome_ambiente,
    tipo_ambiente,
    localizacao,
    descricao
) VALUES (
    4,
    'Estufa Analogo Terrestre',
    'ESTUFA_ANALOGO_TERRESTRE',
    'Laboratorio experimental',
    'Estufa terrestre usada como analogia para validar regras ambientais.'
);

INSERT INTO TB_AMBIENTE (
    id_ambiente,
    nome_ambiente,
    tipo_ambiente,
    localizacao,
    descricao
) VALUES (
    5,
    'Centro de Controle SpaceFarm Box',
    'CENTRO_CONTROLE',
    'Operacao remota',
    'Central responsavel por acompanhar alertas, leituras e modelos preditivos.'
);


-- ------------------------------------------------------------
-- TB_SENSOR
-- ------------------------------------------------------------

INSERT INTO TB_SENSOR (
    id_sensor,
    id_ambiente,
    nome_sensor,
    tipo_sensor,
    unidade_medida,
    descricao
) VALUES (
    1,
    1,
    'DHT22 Temperatura',
    'TEMPERATURA',
    'C',
    'Sensor responsavel por medir a temperatura interna da estufa.'
);

INSERT INTO TB_SENSOR (
    id_sensor,
    id_ambiente,
    nome_sensor,
    tipo_sensor,
    unidade_medida,
    descricao
) VALUES (
    2,
    1,
    'DHT22 Umidade do Ar',
    'UMIDADE_AR',
    '%',
    'Sensor responsavel por medir a umidade relativa do ar.'
);

INSERT INTO TB_SENSOR (
    id_sensor,
    id_ambiente,
    nome_sensor,
    tipo_sensor,
    unidade_medida,
    descricao
) VALUES (
    3,
    1,
    'Sensor de Umidade do Solo',
    'UMIDADE_SOLO',
    '%',
    'Sensor usado para medir a umidade do solo ou regolito tratado.'
);

INSERT INTO TB_SENSOR (
    id_sensor,
    id_ambiente,
    nome_sensor,
    tipo_sensor,
    unidade_medida,
    descricao
) VALUES (
    4,
    2,
    'BME280 Pressao',
    'PRESSAO',
    'hPa',
    'Sensor de pressao atmosferica usado como referencia ambiental.'
);

INSERT INTO TB_SENSOR (
    id_sensor,
    id_ambiente,
    nome_sensor,
    tipo_sensor,
    unidade_medida,
    descricao
) VALUES (
    5,
    1,
    'Sensor de Radiacao Simulado',
    'RADIACAO',
    '%',
    'Sensor conceitual utilizado na simulacao lunar para indicar nivel de radiacao.'
);


-- ------------------------------------------------------------
-- TB_LEITURA_SENSOR
-- ------------------------------------------------------------

INSERT INTO TB_LEITURA_SENSOR (
    id_leitura,
    id_ambiente,
    id_sensor,
    data_hora,
    valor_medido,
    status_variavel,
    origem_dado
) VALUES (
    1,
    1,
    1,
    TO_DATE('2026-06-01 10:00:00', 'YYYY-MM-DD HH24:MI:SS'),
    24.00,
    'NORMAL',
    'WOKWI_ESP32'
);

INSERT INTO TB_LEITURA_SENSOR (
    id_leitura,
    id_ambiente,
    id_sensor,
    data_hora,
    valor_medido,
    status_variavel,
    origem_dado
) VALUES (
    2,
    1,
    2,
    TO_DATE('2026-06-01 10:01:00', 'YYYY-MM-DD HH24:MI:SS'),
    55.00,
    'NORMAL',
    'WOKWI_ESP32'
);

INSERT INTO TB_LEITURA_SENSOR (
    id_leitura,
    id_ambiente,
    id_sensor,
    data_hora,
    valor_medido,
    status_variavel,
    origem_dado
) VALUES (
    3,
    1,
    3,
    TO_DATE('2026-06-01 10:02:00', 'YYYY-MM-DD HH24:MI:SS'),
    20.00,
    'CRITICO',
    'WOKWI_ESP32'
);

INSERT INTO TB_LEITURA_SENSOR (
    id_leitura,
    id_ambiente,
    id_sensor,
    data_hora,
    valor_medido,
    status_variavel,
    origem_dado
) VALUES (
    4,
    2,
    4,
    TO_DATE('2026-06-01 10:03:00', 'YYYY-MM-DD HH24:MI:SS'),
    930.00,
    'NORMAL',
    'NASA_POWER'
);

INSERT INTO TB_LEITURA_SENSOR (
    id_leitura,
    id_ambiente,
    id_sensor,
    data_hora,
    valor_medido,
    status_variavel,
    origem_dado
) VALUES (
    5,
    1,
    5,
    TO_DATE('2026-06-01 10:04:00', 'YYYY-MM-DD HH24:MI:SS'),
    88.00,
    'CRITICO',
    'SIMULACAO_LUNAR'
);


-- ------------------------------------------------------------
-- TB_ALERTA
-- ------------------------------------------------------------

INSERT INTO TB_ALERTA (
    id_alerta,
    id_leitura,
    nivel_alerta,
    mensagem_alerta,
    acao_recomendada,
    data_alerta
) VALUES (
    1,
    1,
    'NORMAL',
    'Temperatura dentro da faixa segura.',
    'Manter monitoramento automatico.',
    TO_DATE('2026-06-01 10:00:05', 'YYYY-MM-DD HH24:MI:SS')
);

INSERT INTO TB_ALERTA (
    id_alerta,
    id_leitura,
    nivel_alerta,
    mensagem_alerta,
    acao_recomendada,
    data_alerta
) VALUES (
    2,
    2,
    'NORMAL',
    'Umidade do ar adequada para operacao.',
    'Manter parametros ambientais atuais.',
    TO_DATE('2026-06-01 10:01:05', 'YYYY-MM-DD HH24:MI:SS')
);

INSERT INTO TB_ALERTA (
    id_alerta,
    id_leitura,
    nivel_alerta,
    mensagem_alerta,
    acao_recomendada,
    data_alerta
) VALUES (
    3,
    3,
    'CRITICO',
    'Umidade do solo abaixo do limite seguro.',
    'Acionar sistema de irrigacao e revisar suporte de cultivo.',
    TO_DATE('2026-06-01 10:02:05', 'YYYY-MM-DD HH24:MI:SS')
);

INSERT INTO TB_ALERTA (
    id_alerta,
    id_leitura,
    nivel_alerta,
    mensagem_alerta,
    acao_recomendada,
    data_alerta
) VALUES (
    4,
    4,
    'NORMAL',
    'Pressao atmosferica dentro da faixa ajustada para a regiao analisada.',
    'Manter coleta e registro dos dados.',
    TO_DATE('2026-06-01 10:03:05', 'YYYY-MM-DD HH24:MI:SS')
);

INSERT INTO TB_ALERTA (
    id_alerta,
    id_leitura,
    nivel_alerta,
    mensagem_alerta,
    acao_recomendada,
    data_alerta
) VALUES (
    5,
    5,
    'CRITICO',
    'Radiacao simulada acima do limite seguro.',
    'Acionar protocolo de protecao da estufa lunar.',
    TO_DATE('2026-06-01 10:04:05', 'YYYY-MM-DD HH24:MI:SS')
);


-- ------------------------------------------------------------
-- TB_MODELO_PREDITIVO
-- ------------------------------------------------------------

INSERT INTO TB_MODELO_PREDITIVO (
    id_modelo,
    nome_modelo,
    algoritmo,
    tipo_dataset,
    acuracia,
    data_treinamento,
    status_modelo
) VALUES (
    1,
    'Classificador Arvore SpaceFarm Box',
    'ARVORE_DECISAO',
    'NASA_POWER',
    84.50,
    DATE '2026-06-01',
    'VALIDADO'
);

INSERT INTO TB_MODELO_PREDITIVO (
    id_modelo,
    nome_modelo,
    algoritmo,
    tipo_dataset,
    acuracia,
    data_treinamento,
    status_modelo
) VALUES (
    2,
    'Classificador KNN Ambiental',
    'KNN',
    'NASA_POWER',
    78.20,
    DATE '2026-06-01',
    'EM_TESTE'
);

INSERT INTO TB_MODELO_PREDITIVO (
    id_modelo,
    nome_modelo,
    algoritmo,
    tipo_dataset,
    acuracia,
    data_treinamento,
    status_modelo
) VALUES (
    3,
    'Regressao Logistica de Risco',
    'REGRESSAO_LOGISTICA',
    'NASA_POWER',
    80.10,
    DATE '2026-06-02',
    'EM_TESTE'
);

INSERT INTO TB_MODELO_PREDITIVO (
    id_modelo,
    nome_modelo,
    algoritmo,
    tipo_dataset,
    acuracia,
    data_treinamento,
    status_modelo
) VALUES (
    4,
    'Rede Neural MLP SpaceFarm Box',
    'MLP',
    'NASA_POWER',
    86.70,
    DATE '2026-06-02',
    'VALIDADO'
);

INSERT INTO TB_MODELO_PREDITIVO (
    id_modelo,
    nome_modelo,
    algoritmo,
    tipo_dataset,
    acuracia,
    data_treinamento,
    status_modelo
) VALUES (
    5,
    'Modelo Regras Ambientais',
    'REGRAS_CONDICIONAIS',
    'SIMULACAO_LUNAR',
    90.00,
    DATE '2026-06-03',
    'VALIDADO'
);


-- ------------------------------------------------------------
-- TB_PREDICAO_RISCO
-- ------------------------------------------------------------

INSERT INTO TB_PREDICAO_RISCO (
    id_predicao,
    id_modelo,
    id_leitura,
    risco_previsto,
    probabilidade,
    data_predicao
) VALUES (
    1,
    1,
    1,
    'NORMAL',
    92.50,
    TO_DATE('2026-06-01 11:00:00', 'YYYY-MM-DD HH24:MI:SS')
);

INSERT INTO TB_PREDICAO_RISCO (
    id_predicao,
    id_modelo,
    id_leitura,
    risco_previsto,
    probabilidade,
    data_predicao
) VALUES (
    2,
    1,
    2,
    'NORMAL',
    89.30,
    TO_DATE('2026-06-01 11:01:00', 'YYYY-MM-DD HH24:MI:SS')
);

INSERT INTO TB_PREDICAO_RISCO (
    id_predicao,
    id_modelo,
    id_leitura,
    risco_previsto,
    probabilidade,
    data_predicao
) VALUES (
    3,
    4,
    3,
    'CRITICO',
    95.80,
    TO_DATE('2026-06-01 11:02:00', 'YYYY-MM-DD HH24:MI:SS')
);

INSERT INTO TB_PREDICAO_RISCO (
    id_predicao,
    id_modelo,
    id_leitura,
    risco_previsto,
    probabilidade,
    data_predicao
) VALUES (
    4,
    3,
    4,
    'NORMAL',
    76.40,
    TO_DATE('2026-06-01 11:03:00', 'YYYY-MM-DD HH24:MI:SS')
);

INSERT INTO TB_PREDICAO_RISCO (
    id_predicao,
    id_modelo,
    id_leitura,
    risco_previsto,
    probabilidade,
    data_predicao
) VALUES (
    5,
    5,
    5,
    'CRITICO',
    98.10,
    TO_DATE('2026-06-01 11:04:00', 'YYYY-MM-DD HH24:MI:SS')
);


COMMIT;


-- ============================================================
-- 4. CONSULTAS SELECT PARA EVIDÊNCIAS
-- ============================================================

-- Consulta 1: Ambientes cadastrados
SELECT
    id_ambiente,
    nome_ambiente,
    tipo_ambiente,
    localizacao
FROM TB_AMBIENTE
ORDER BY id_ambiente;


-- Consulta 2: Sensores com seus ambientes
SELECT
    s.id_sensor,
    s.nome_sensor,
    s.tipo_sensor,
    s.unidade_medida,
    a.nome_ambiente
FROM TB_SENSOR s
INNER JOIN TB_AMBIENTE a
    ON s.id_ambiente = a.id_ambiente
ORDER BY s.id_sensor;


-- Consulta 3: Leituras com sensor e ambiente
SELECT
    l.id_leitura,
    a.nome_ambiente,
    s.nome_sensor,
    s.tipo_sensor,
    l.valor_medido,
    s.unidade_medida,
    l.status_variavel,
    l.origem_dado
FROM TB_LEITURA_SENSOR l
INNER JOIN TB_AMBIENTE a
    ON l.id_ambiente = a.id_ambiente
INNER JOIN TB_SENSOR s
    ON l.id_sensor = s.id_sensor
ORDER BY l.id_leitura;


-- Consulta 4: Alertas gerados por leitura
SELECT
    al.id_alerta,
    al.nivel_alerta,
    al.mensagem_alerta,
    al.acao_recomendada,
    l.id_leitura,
    l.status_variavel
FROM TB_ALERTA al
INNER JOIN TB_LEITURA_SENSOR l
    ON al.id_leitura = l.id_leitura
ORDER BY al.id_alerta;


-- Consulta 5: Modelos preditivos cadastrados
SELECT
    id_modelo,
    nome_modelo,
    algoritmo,
    tipo_dataset,
    acuracia,
    status_modelo
FROM TB_MODELO_PREDITIVO
ORDER BY id_modelo;


-- Consulta 6: Predições com modelo, leitura, sensor e ambiente
SELECT
    p.id_predicao,
    m.nome_modelo,
    m.algoritmo,
    a.nome_ambiente,
    s.nome_sensor,
    l.valor_medido,
    p.risco_previsto,
    p.probabilidade
FROM TB_PREDICAO_RISCO p
INNER JOIN TB_MODELO_PREDITIVO m
    ON p.id_modelo = m.id_modelo
INNER JOIN TB_LEITURA_SENSOR l
    ON p.id_leitura = l.id_leitura
INNER JOIN TB_SENSOR s
    ON l.id_sensor = s.id_sensor
INNER JOIN TB_AMBIENTE a
    ON l.id_ambiente = a.id_ambiente
ORDER BY p.id_predicao;


-- Consulta 7: Quantidade de alertas por nível
SELECT
    nivel_alerta,
    COUNT(*) AS quantidade_alertas
FROM TB_ALERTA
GROUP BY nivel_alerta
ORDER BY nivel_alerta;


-- Consulta 8: Quantidade de leituras por origem de dado
SELECT
    origem_dado,
    COUNT(*) AS quantidade_leituras
FROM TB_LEITURA_SENSOR
GROUP BY origem_dado
ORDER BY origem_dado;
