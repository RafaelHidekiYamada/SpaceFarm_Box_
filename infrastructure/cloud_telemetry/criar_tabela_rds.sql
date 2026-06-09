CREATE DATABASE IF NOT EXISTS spacefarm_box;

USE spacefarm_box;

CREATE TABLE IF NOT EXISTS leituras_cloud (
    id_leitura_cloud BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    id_evento CHAR(64) NOT NULL,
    bucket_origem VARCHAR(63) NOT NULL,
    origem_arquivo VARCHAR(1024) NOT NULL,
    indice_registro INT UNSIGNED NOT NULL,
    modo VARCHAR(50) NOT NULL,
    temperatura DECIMAL(6,2) NOT NULL,
    umidade_ar DECIMAL(6,2) NOT NULL,
    umidade_solo DECIMAL(6,2) NOT NULL,
    pressao DECIMAL(8,2) NOT NULL,
    risco VARCHAR(20) NOT NULL,
    data_ingestao TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),

    CONSTRAINT uq_leituras_cloud_evento UNIQUE (id_evento),
    CONSTRAINT ck_leituras_cloud_modo CHECK (
        modo IN ('ESTUFA_LUNAR', 'BASE_REMOTA_TERRA', 'MODULO_TESTE')
    ),
    CONSTRAINT ck_leituras_cloud_temperatura CHECK (temperatura BETWEEN -50 AND 80),
    CONSTRAINT ck_leituras_cloud_umidade_ar CHECK (umidade_ar BETWEEN 0 AND 100),
    CONSTRAINT ck_leituras_cloud_umidade_solo CHECK (umidade_solo BETWEEN 0 AND 100),
    CONSTRAINT ck_leituras_cloud_pressao CHECK (pressao BETWEEN 500 AND 1300),
    CONSTRAINT ck_leituras_cloud_risco CHECK (
        risco IN ('NORMAL', 'ATENCAO', 'CRITICO')
    ),

    INDEX ix_leituras_cloud_data (data_ingestao),
    INDEX ix_leituras_cloud_risco (risco),
    INDEX ix_leituras_cloud_origem (bucket_origem, origem_arquivo(191))
);

SELECT *
FROM leituras_cloud
ORDER BY data_ingestao DESC, id_leitura_cloud DESC;
