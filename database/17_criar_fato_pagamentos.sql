-- =====================================================
-- PROJETO: E-commerce Intelligence
-- CAMADA: Data Warehouse
-- OBJETO: dw.fato_pagamentos
-- OBJETIVO: Armazenar os registros de pagamentos
-- associados aos pedidos do e-commerce.
-- GRANULARIDADE: Um registro por sequência de
-- pagamento de cada pedido.
-- =====================================================

CREATE TABLE dw.fato_pagamentos (

    order_id VARCHAR(32) NOT NULL,
    payment_sequential INTEGER NOT NULL,
    payment_type VARCHAR(30) NOT NULL,
    payment_installments INTEGER NOT NULL,
    payment_value NUMERIC(12, 2) NOT NULL,

    CONSTRAINT chk_pagamento_parcelas
        CHECK (payment_installments >= 0),

    CONSTRAINT chk_pagamento_valor
        CHECK (payment_value >= 0),

    CONSTRAINT pk_fato_pagamentos
        PRIMARY KEY (order_id, payment_sequential)

);

-- Índice para consultas por pedido

CREATE INDEX idx_fato_pagamentos_order_id
    ON dw.fato_pagamentos USING BTREE (order_id);

-- Índice para consultas por modalidade de pagamento

CREATE INDEX idx_fato_pagamentos_tipo
    ON dw.fato_pagamentos USING BTREE (payment_type);