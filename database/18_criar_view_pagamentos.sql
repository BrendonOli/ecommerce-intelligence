-- =====================================================
-- PROJETO: E-commerce Intelligence
-- CAMADA: Analytics
-- OBJETO: analytics.vw_pagamentos
-- OBJETIVO: Disponibilizar dados de pagamentos para
-- análise de modalidades, valores e parcelamentos.
-- =====================================================

CREATE OR REPLACE VIEW analytics.vw_pagamentos AS

SELECT
    pg.order_id,
    pg.payment_sequential,
    pg.payment_type,
    pg.payment_installments,
    pg.payment_value,
    pd.pedido_sk,
    pd.order_status,
    pd.data_compra,

    DATE_TRUNC('month'::text, pd.data_compra)::date
        AS mes_referencia,

    EXTRACT(YEAR FROM pd.data_compra)::integer
        AS ano_compra,

    CASE
        WHEN pg.payment_type::text = 'credit_card'::text
            THEN 'Cartão de Crédito'::text
        WHEN pg.payment_type::text = 'debit_card'::text
            THEN 'Cartão de Débito'::text
        WHEN pg.payment_type::text = 'boleto'::text
            THEN 'Boleto'::text
        WHEN pg.payment_type::text = 'voucher'::text
            THEN 'Voucher'::text
        WHEN pg.payment_type::text = 'not_defined'::text
            THEN 'Não Definido'::text
        ELSE 'Outros'::text
    END AS forma_pagamento,

    CASE
        WHEN pg.payment_installments = 0
            THEN 'Não Informado'::text
        WHEN pg.payment_installments = 1
            THEN '1 Parcela'::text
        WHEN pg.payment_installments BETWEEN 2 AND 3
            THEN '2 a 3 Parcelas'::text
        WHEN pg.payment_installments BETWEEN 4 AND 6
            THEN '4 a 6 Parcelas'::text
        WHEN pg.payment_installments BETWEEN 7 AND 10
            THEN '7 a 10 Parcelas'::text
        ELSE 'Mais de 10 Parcelas'::text
    END AS faixa_parcelamento

FROM dw.fato_pagamentos pg

JOIN dw.fato_pedidos pd
    ON pg.order_id::text = pd.order_id::text;