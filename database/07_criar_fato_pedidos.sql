
-- =====================================================
-- E-COMMERCE INTELLIGENCE
-- ETAPA 3 - CRIAÇÃO DA TABELA FATO PEDIDOS
-- =====================================================

CREATE TABLE IF NOT EXISTS dw.fato_pedidos (

    pedido_sk BIGINT GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    order_id VARCHAR(50) NOT NULL UNIQUE,

    cliente_sk BIGINT NOT NULL,

    data_compra_sk INTEGER NOT NULL,

    order_status VARCHAR(30) NOT NULL,

    data_compra TIMESTAMP,

    data_aprovacao TIMESTAMP,

    data_envio_transportadora TIMESTAMP,

    data_entrega_cliente TIMESTAMP,

    data_entrega_estimada TIMESTAMP,

    tempo_entrega_dias NUMERIC(10,2),

    entrega_atrasada BOOLEAN,

    CONSTRAINT fk_pedidos_cliente
        FOREIGN KEY (cliente_sk)
        REFERENCES dw.dim_cliente (cliente_sk),

    CONSTRAINT fk_pedidos_tempo
        FOREIGN KEY (data_compra_sk)
        REFERENCES dw.dim_tempo (data_sk)

);

-- Índices para consultas analíticas

CREATE INDEX IF NOT EXISTS idx_fato_pedidos_cliente
ON dw.fato_pedidos (cliente_sk);

CREATE INDEX IF NOT EXISTS idx_fato_pedidos_data
ON dw.fato_pedidos (data_compra_sk);

CREATE INDEX IF NOT EXISTS idx_fato_pedidos_status
ON dw.fato_pedidos (order_status);
