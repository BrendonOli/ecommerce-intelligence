
-- =====================================================
-- E-COMMERCE INTELLIGENCE
-- ETAPA 3 - CRIAÇÃO DA TABELA FATO VENDAS
-- =====================================================

CREATE TABLE IF NOT EXISTS dw.fato_vendas (

    venda_sk BIGINT GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    order_id VARCHAR(50) NOT NULL,

    order_item_id INTEGER NOT NULL,

    cliente_sk BIGINT NOT NULL,

    produto_sk BIGINT NOT NULL,

    vendedor_sk BIGINT NOT NULL,

    data_compra_sk INTEGER NOT NULL,

    preco_produto NUMERIC(12,2) NOT NULL,

    valor_frete NUMERIC(12,2) NOT NULL,

    CONSTRAINT uq_fato_vendas_item
        UNIQUE (order_id, order_item_id),

    CONSTRAINT fk_vendas_cliente
        FOREIGN KEY (cliente_sk)
        REFERENCES dw.dim_cliente (cliente_sk),

    CONSTRAINT fk_vendas_produto
        FOREIGN KEY (produto_sk)
        REFERENCES dw.dim_produto (produto_sk),

    CONSTRAINT fk_vendas_vendedor
        FOREIGN KEY (vendedor_sk)
        REFERENCES dw.dim_vendedor (vendedor_sk),

    CONSTRAINT fk_vendas_tempo
        FOREIGN KEY (data_compra_sk)
        REFERENCES dw.dim_tempo (data_sk)

);

-- Índices para consultas e relacionamentos

CREATE INDEX IF NOT EXISTS idx_fato_vendas_cliente
ON dw.fato_vendas (cliente_sk);

CREATE INDEX IF NOT EXISTS idx_fato_vendas_produto
ON dw.fato_vendas (produto_sk);

CREATE INDEX IF NOT EXISTS idx_fato_vendas_vendedor
ON dw.fato_vendas (vendedor_sk);

CREATE INDEX IF NOT EXISTS idx_fato_vendas_data
ON dw.fato_vendas (data_compra_sk);
