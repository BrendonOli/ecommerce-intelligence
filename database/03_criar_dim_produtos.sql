
-- =====================================================
-- E-COMMERCE INTELLIGENCE
-- ETAPA 3 - CRIAÇÃO DA DIMENSÃO PRODUTO
-- =====================================================

CREATE TABLE IF NOT EXISTS dw.dim_produto (

    produto_sk BIGINT GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    product_id VARCHAR(50) NOT NULL UNIQUE,

    product_category_name VARCHAR(100),

    product_category_name_english VARCHAR(100),

    product_name_lenght INTEGER,

    product_description_lenght INTEGER,

    product_photos_qty INTEGER,

    product_weight_g INTEGER,

    product_length_cm INTEGER,

    product_height_cm INTEGER,

    product_width_cm INTEGER

);

-- Índice para consultas por categoria
CREATE INDEX IF NOT EXISTS idx_dim_produto_categoria
ON dw.dim_produto (product_category_name_english);
