
-- =====================================================
-- E-COMMERCE INTELLIGENCE
-- ETAPA 3 - CRIAÇÃO DA DIMENSÃO TEMPO
-- =====================================================

CREATE TABLE IF NOT EXISTS dw.dim_tempo (

    data_sk INTEGER PRIMARY KEY,

    data_completa DATE NOT NULL UNIQUE,

    ano INTEGER NOT NULL,

    mes INTEGER NOT NULL,

    trimestre INTEGER NOT NULL,

    dia INTEGER NOT NULL,

    dia_semana INTEGER NOT NULL,

    nome_mes VARCHAR(20) NOT NULL,

    fim_semana BOOLEAN NOT NULL

);

-- Índice para consultas por ano e mês
CREATE INDEX IF NOT EXISTS idx_dim_tempo_ano_mes
ON dw.dim_tempo (ano, mes);
