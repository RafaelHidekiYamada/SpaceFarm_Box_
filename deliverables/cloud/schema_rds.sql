-- =================================================================
-- SpaceFarm Box — Schema RDS MySQL
-- AWS Cloud Pipeline: S3 → Lambda → RDS
-- Global Solution 2026.1 — Bloco 5
-- Grupo:
--   Arthur Lins Ocanha       RM 570110
--   Lethícia Dias Pereira    RM 571431
--   Rafael Hideki Yamada     RM 571041
-- =================================================================

CREATE DATABASE IF NOT EXISTS spacefarm
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE spacefarm;

-- Tabela principal: resultados das simulações processadas pelo Lambda
CREATE TABLE IF NOT EXISTS simulacao (
    id                       INT AUTO_INCREMENT PRIMARY KEY,
    substrato                VARCHAR(50)     NOT NULL,
    dias_simulados           INT             NOT NULL,
    diametro_previsto_mm     DECIMAL(8, 3),
    crescimento_relativo_pct DECIMAL(8, 2),
    rotulo_viabilidade       VARCHAR(20),
    probabilidade            DECIMAL(5, 4),
    timestamp_simulacao      DATETIME,
    arquivo_s3               VARCHAR(500)    NOT NULL,
    processado_em            TIMESTAMP       DEFAULT CURRENT_TIMESTAMP,
    versao_modelo            VARCHAR(20),
    sha256_dataset           VARCHAR(64),

    -- Idempotência: o mesmo arquivo S3 não pode ser inserido duas vezes
    CONSTRAINT uk_arquivo UNIQUE (arquivo_s3),
    CONSTRAINT ck_simulacao_dias CHECK (dias_simulados BETWEEN 0 AND 20),
    CONSTRAINT ck_simulacao_diametro CHECK (
        diametro_previsto_mm IS NULL OR diametro_previsto_mm >= 0
    ),
    CONSTRAINT ck_simulacao_crescimento CHECK (
        crescimento_relativo_pct IS NULL OR crescimento_relativo_pct >= 0
    ),
    CONSTRAINT ck_simulacao_rotulo CHECK (
        rotulo_viabilidade IS NULL
        OR rotulo_viabilidade IN ('VIAVEL', 'NAO_VIAVEL')
    ),
    CONSTRAINT ck_simulacao_probabilidade CHECK (
        probabilidade IS NULL OR probabilidade BETWEEN 0 AND 1
    )
);

-- =================================================================
-- Consultas de evidência para executar no MySQL Workbench
-- =================================================================

-- 1. Verificar todas as simulações processadas
SELECT id, substrato, dias_simulados, diametro_previsto_mm,
       crescimento_relativo_pct, rotulo_viabilidade, probabilidade,
       timestamp_simulacao, processado_em
FROM simulacao
ORDER BY processado_em DESC;

-- 2. Relatório de viabilidade por substrato
SELECT substrato,
       COUNT(*)                                           AS total,
       SUM(rotulo_viabilidade = 'VIAVEL')                AS viaveis,
       SUM(rotulo_viabilidade = 'NAO_VIAVEL')            AS nao_viaveis,
       ROUND(AVG(diametro_previsto_mm), 3)               AS diametro_medio_mm,
       ROUND(AVG(crescimento_relativo_pct), 2)           AS crescimento_medio_pct
FROM simulacao
GROUP BY substrato
ORDER BY crescimento_medio_pct DESC;

-- 3. Verificar integridade: arquivo_s3 único por linha
SELECT arquivo_s3, COUNT(*) AS ocorrencias
FROM simulacao
GROUP BY arquivo_s3
HAVING COUNT(*) > 1;
