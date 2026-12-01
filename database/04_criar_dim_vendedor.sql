
-- =====================================================
-- E-COMMERCE INTELLIGENCE
-- ETAPA 3 - CRIAÇÃO DA DIMENSÃO VENDEDOR
-- =====================================================

CREATE TABLE IF NOT EXISTS dw.dim_vendedor (

    vendedor_sk BIGINT GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    seller_id VARCHAR(50) NOT NULL UNIQUE,

    seller_zip_code_prefix VARCHAR(5),

    seller_city VARCHAR(100),

    seller_state CHAR(2)

);

-- Índice para análises por estado do vendedor
CREATE INDEX IF NOT EXISTS idx_dim_vendedor_estado
ON dw.dim_vendedor (seller_state);
