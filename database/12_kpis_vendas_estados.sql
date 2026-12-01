
-- ==========================================
-- ETAPA 5: VENDAS POR ESTADO
-- ==========================================

SELECT
    dc.customer_state AS estado,

    COUNT(DISTINCT fv.order_id)
        AS total_pedidos,

    COUNT(*)
        AS total_itens,

    ROUND(
        SUM(fv.preco_produto),
        2
    ) AS valor_produtos,

    ROUND(
        SUM(fv.preco_produto)
        / NULLIF(
            COUNT(DISTINCT fv.order_id), 0
        ),
        2
    ) AS ticket_medio,

    ROUND(
        100.0 * SUM(fv.preco_produto)
        / NULLIF(
            SUM(SUM(fv.preco_produto)) OVER (),
            0
        ),
        2
    ) AS participacao_pct

FROM dw.fato_vendas fv

INNER JOIN dw.fato_pedidos fp
    ON fv.order_id = fp.order_id

INNER JOIN dw.dim_cliente dc
    ON fv.cliente_sk = dc.cliente_sk

WHERE fp.order_status = 'delivered'

GROUP BY dc.customer_state

ORDER BY valor_produtos DESC;
