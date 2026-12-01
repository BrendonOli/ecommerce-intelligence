
-- ==========================================
-- ETAPA 5: KPIs EXECUTIVOS
-- ==========================================

SELECT
    COUNT(DISTINCT fv.order_id)
        AS total_pedidos_entregues,

    COUNT(*)
        AS total_itens_vendidos,

    ROUND(
        SUM(fv.preco_produto),
        2
    ) AS valor_produtos_vendidos,

    ROUND(
        SUM(fv.valor_frete),
        2
    ) AS valor_frete,

    ROUND(
        SUM(fv.preco_produto)
        / NULLIF(
            COUNT(DISTINCT fv.order_id), 0
        ),
        2
    ) AS ticket_medio,

    COUNT(DISTINCT dc.customer_unique_id)
        AS clientes_unicos

FROM dw.fato_vendas fv

INNER JOIN dw.fato_pedidos fp
    ON fv.order_id = fp.order_id

INNER JOIN dw.dim_cliente dc
    ON fv.cliente_sk = dc.cliente_sk

WHERE fp.order_status = 'delivered';
