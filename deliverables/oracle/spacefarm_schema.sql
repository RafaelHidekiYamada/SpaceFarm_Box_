-- =================================================================
-- SpaceFarm Box — Modelo Relacional Oracle
-- Disciplina: Cognitive Data Science — Global Solution 2026.1
-- Turma de Fevereiro
-- Grupo:
--   Arthur Lins Ocanha       RM 570110
--   Lethícia Dias Pereira    RM 571431
--   Rafael Hideki Yamada     RM 571041
-- =================================================================

-- Remover tabelas se já existirem (ordem inversa de FK)
BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE PREDICAO_ML CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/
BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE MEDICAO CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/
BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE EXPERIMENTO CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/
BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE PLANTA CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/
BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE SUBSTRATO CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/

-- =================================================================
-- TABELA 1: SUBSTRATO
-- Armazena regolitos lunares reais (Apollo) e simulantes terrestres.
-- Fonte: Paul, Elardo e Ferl 2022 (Communications Biology)
-- =================================================================
CREATE TABLE SUBSTRATO (
    id_substrato       NUMBER(5)       PRIMARY KEY,
    nome               VARCHAR2(100)   NOT NULL,
    origem             VARCHAR2(200),
    tipo               VARCHAR2(20)    NOT NULL,
    feo_percentual      NUMBER(5,2),
    sio2_percentual     NUMBER(5,2),
    CONSTRAINT ck_substrato_tipo CHECK (
        tipo IN ('LUNAR_REAL', 'SIMULANTE', 'CONCEITUAL')
    )
);

-- =================================================================
-- TABELA 2: PLANTA
-- Espécies vegetais testadas em substrato extraterrestre.
-- =================================================================
CREATE TABLE PLANTA (
    id_planta              NUMBER(5)       PRIMARY KEY,
    nome_cientifico        VARCHAR2(150)   NOT NULL,
    nome_comum             VARCHAR2(100),
    ecotipo                VARCHAR2(50),
    ciclo_germinacao_dias  NUMBER(3)
);

-- =================================================================
-- TABELA 3: EXPERIMENTO
-- Configuração de cada experimento (substrato + planta + metadados).
-- =================================================================
CREATE TABLE EXPERIMENTO (
    id_experimento  NUMBER(5)       PRIMARY KEY,
    id_substrato    NUMBER(5)       NOT NULL,
    id_planta       NUMBER(5)       NOT NULL,
    data_inicio     DATE,
    n_placas        NUMBER(3),
    publicacao      VARCHAR2(250),
    CONSTRAINT fk_exp_substrato FOREIGN KEY (id_substrato)
        REFERENCES SUBSTRATO(id_substrato),
    CONSTRAINT fk_exp_planta FOREIGN KEY (id_planta)
        REFERENCES PLANTA(id_planta)
);

-- =================================================================
-- TABELA 4: MEDICAO
-- Medições biométricas reais por placa no dia 20.
-- O diâmetro é armazenado no banco como dado observado. Ele só é excluído das
-- features de treinamento do classificador para evitar data leakage.
-- =================================================================
CREATE TABLE MEDICAO (
    id_medicao            NUMBER(10)    PRIMARY KEY,
    id_experimento        NUMBER(5)     NOT NULL,
    id_placa              VARCHAR2(20),
    dia_pos_germinacao    NUMBER(3),
    diametro_roseta_mm    NUMBER(8,3)   NOT NULL,
    fonte_dado            VARCHAR2(250) NOT NULL,
    CONSTRAINT fk_med_exp FOREIGN KEY (id_experimento)
        REFERENCES EXPERIMENTO(id_experimento),
    CONSTRAINT ck_med_dia CHECK (dia_pos_germinacao BETWEEN 0 AND 20),
    CONSTRAINT ck_med_diametro CHECK (diametro_roseta_mm >= 0)
);

-- =================================================================
-- TABELA 5: PREDICAO_ML
-- Resultados do modelo treinado no Bloco 2 (Árvore F1=0.8702 / MLP F1=0.8102).
-- Rótulo binário: VIAVEL / NAO_VIAVEL.
-- Threshold: 60% crescimento relativo vs JSC-1A no mesmo dia.
-- =================================================================
CREATE TABLE PREDICAO_ML (
    id_predicao      NUMBER(10)    PRIMARY KEY,
    id_medicao       NUMBER(10)    NOT NULL,
    algoritmo        VARCHAR2(50),
    rotulo_previsto  VARCHAR2(20),
    rotulo_observado VARCHAR2(20),
    probabilidade    NUMBER(5,4),
    f1_score         NUMBER(5,4),
    data_predicao    DATE          DEFAULT SYSDATE,
    CONSTRAINT fk_pred_med FOREIGN KEY (id_medicao)
        REFERENCES MEDICAO(id_medicao),
    CONSTRAINT ck_rotulo_previsto CHECK (
        rotulo_previsto IN ('VIAVEL', 'NAO_VIAVEL')
    ),
    CONSTRAINT ck_rotulo_observado CHECK (
        rotulo_observado IN ('VIAVEL', 'NAO_VIAVEL')
    ),
    CONSTRAINT ck_probabilidade CHECK (probabilidade BETWEEN 0 AND 1)
);

-- =================================================================
-- INSERT INTO SUBSTRATO (5 registros)
-- =================================================================
INSERT INTO SUBSTRATO VALUES (1, 'Regolito Apollo 11', 'Mare Tranquillitatis — Apollo 11, Jul 1969', 'LUNAR_REAL', 15.80, 42.10);
INSERT INTO SUBSTRATO VALUES (2, 'Regolito Apollo 12', 'Oceanus Procellarum — Apollo 12, Nov 1969', 'LUNAR_REAL', 15.40, 46.60);
INSERT INTO SUBSTRATO VALUES (3, 'Regolito Apollo 17', 'Taurus-Littrow — Apollo 17, Dez 1972', 'LUNAR_REAL', 12.40, 42.20);
INSERT INTO SUBSTRATO VALUES (4, 'JSC-1A Simulant', 'Simulante lunar — cinza vulcânica do Arizona, EUA', 'SIMULANTE', 9.81, 49.10);
INSERT INTO SUBSTRATO VALUES (5, 'Substrato conceitual SpaceFarm', 'Cenário sem validação experimental; não usado pelos modelos', 'CONCEITUAL', NULL, NULL);

-- =================================================================
-- INSERT INTO PLANTA (5 registros)
-- =================================================================
INSERT INTO PLANTA VALUES (1, 'Arabidopsis thaliana', 'Arabidopsis', 'Columbia-0 (Col-0)', 5);
INSERT INTO PLANTA VALUES (2, 'Triticum aestivum', 'Trigo Comum', 'Chinese Spring', 7);
INSERT INTO PLANTA VALUES (3, 'Lactuca sativa', 'Alface', 'Butterhead', 3);
INSERT INTO PLANTA VALUES (4, 'Solanum lycopersicum', 'Tomate Cereja', 'Micro-Tom', 7);
INSERT INTO PLANTA VALUES (5, 'Chenopodium quinoa', 'Quinoa', 'Atlas', 5);

-- =================================================================
-- INSERT INTO EXPERIMENTO (5 registros)
-- =================================================================
INSERT INTO EXPERIMENTO VALUES (1, 1, 1, NULL, 4, 'Paul, Elardo e Ferl 2022 — Apollo 11');
INSERT INTO EXPERIMENTO VALUES (2, 2, 1, NULL, 4, 'Paul, Elardo e Ferl 2022 — Apollo 12');
INSERT INTO EXPERIMENTO VALUES (3, 3, 1, NULL, 4, 'Paul, Elardo e Ferl 2022 — Apollo 17');
INSERT INTO EXPERIMENTO VALUES (4, 4, 1, NULL, 4, 'Paul, Elardo e Ferl 2022 — JSC-1A Controle');
INSERT INTO EXPERIMENTO VALUES (5, 3, 1, DATE '2026-06-01', 1, 'SpaceFarm Box — Simulacao Computacional GS 2026.1');

-- =================================================================
-- INSERT INTO MEDICAO (5 registros reais — dia 20)
-- Fonte: crescimento_arabidopsis_lunar.csv, derivado do suplemento MOESM7.
-- =================================================================
INSERT INTO MEDICAO VALUES (1, 1, 'AP11_PLACA_1', 20, 6.911, 'Paul et al. 2022 — MOESM7');
INSERT INTO MEDICAO VALUES (2, 2, 'AP12_PLACA_1', 20, 8.453, 'Paul et al. 2022 — MOESM7');
INSERT INTO MEDICAO VALUES (3, 3, 'AP17_PLACA_1', 20, 3.221, 'Paul et al. 2022 — MOESM7');
INSERT INTO MEDICAO VALUES (4, 4, 'JSC1A_PLACA_1', 20, 21.470, 'Paul et al. 2022 — MOESM7');
INSERT INTO MEDICAO VALUES (5, 3, 'AP17_PLACA_2', 20, 14.884, 'Paul et al. 2022 — MOESM7');

-- =================================================================
-- INSERT INTO PREDICAO_ML (5 inferências reproduzidas pelo modelo versionado)
-- =================================================================
INSERT INTO PREDICAO_ML VALUES (1, 1, 'DecisionTree', 'NAO_VIAVEL', 'NAO_VIAVEL', 1.0000, 0.8702, DATE '2026-06-09');
INSERT INTO PREDICAO_ML VALUES (2, 2, 'DecisionTree', 'NAO_VIAVEL', 'NAO_VIAVEL', 0.7727, 0.8702, DATE '2026-06-09');
INSERT INTO PREDICAO_ML VALUES (3, 3, 'DecisionTree', 'NAO_VIAVEL', 'NAO_VIAVEL', 0.7727, 0.8702, DATE '2026-06-09');
INSERT INTO PREDICAO_ML VALUES (4, 4, 'DecisionTree', 'VIAVEL', 'VIAVEL', 1.0000, 0.8702, DATE '2026-06-09');
INSERT INTO PREDICAO_ML VALUES (5, 5, 'DecisionTree', 'NAO_VIAVEL', 'VIAVEL', 0.7727, 0.8702, DATE '2026-06-09');

COMMIT;
