
-- ==========================================
-- ETAPA 5: RECORRÊNCIA DE CLIENTES
-- ==========================================

WITH pedidos_por_cliente AS (

    SELECT
        dc.customer_unique_id,

        COUNT(DISTINCT fp.order_id)
            AS quantidade_pedidos

    FROM dw.fato_pedidos fp

    INNER JOIN dw.dim_cliente dc
        ON fp.cliente_sk = dc.cliente_sk

    WHERE fp.order_status = 'delivered'

    GROUP BY dc.customer_unique_id
)

SELECT
    COUNT(*) AS clientes_unicos,

    COUNT(*) FILTER (
        WHERE quantidade_pedidos = 1
    ) AS clientes_compra_unica,

    COUNT(*) FILTER (
        WHERE quantidade_pedidos >= 2
    ) AS clientes_recorrentes,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE quantidade_pedidos >= 2
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS taxa_recorrencia_pct,

    MAX(quantidade_pedidos)
        AS maior_quantidade_pedidos

FROM pedidos_por_cliente;
