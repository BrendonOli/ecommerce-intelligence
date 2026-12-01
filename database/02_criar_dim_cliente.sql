
-- =====================================================
-- E-COMMERCE INTELLIGENCE
-- ETAPA 3 - DIMENSÃO CLIENTE
-- =====================================================

CREATE TABLE IF NOT EXISTS dw.dim_cliente (

    cliente_sk BIGINT GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    customer_id VARCHAR(50) NOT NULL UNIQUE,

    customer_unique_id VARCHAR(50) NOT NULL,

    customer_zip_code_prefix VARCHAR(5),

    customer_city VARCHAR(100),

    customer_state CHAR(2)

);

-- Índice para análises de clientes recorrentes
CREATE INDEX IF NOT EXISTS idx_dim_cliente_unique
ON dw.dim_cliente (customer_unique_id);
