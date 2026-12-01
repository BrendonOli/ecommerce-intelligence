
-- ==========================================
-- ETAPA 5: INDICADORES LOGÍSTICOS
-- ==========================================

WITH entregas_validas AS (

    SELECT
        dc.customer_state AS estado,
        fp.order_id,
        fp.tempo_entrega_dias,
        fp.entrega_atrasada

    FROM dw.fato_pedidos fp

    INNER JOIN dw.dim_cliente dc
        ON fp.cliente_sk = dc.cliente_sk

    WHERE fp.order_status = 'delivered'
      AND fp.data_entrega_cliente IS NOT NULL
      AND fp.data_entrega_estimada IS NOT NULL
),

indicadores_estado AS (

    SELECT
        estado,

        COUNT(*) AS entregas_validas,

        COUNT(*) FILTER (
            WHERE entrega_atrasada = TRUE
        ) AS entregas_atrasadas,

        ROUND(
            100.0 * COUNT(*) FILTER (
                WHERE entrega_atrasada = TRUE
            ) / NULLIF(COUNT(*), 0),
            2
        ) AS percentual_atraso,

        ROUND(
            AVG(tempo_entrega_dias),
            2
        ) AS tempo_medio_dias

    FROM entregas_validas

    GROUP BY estado
)

SELECT
    estado,
    entregas_validas,
    entregas_atrasadas,
    percentual_atraso,
    tempo_medio_dias,

    ROUND(
        100.0 * SUM(entregas_atrasadas) OVER ()
        / NULLIF(
            SUM(entregas_validas) OVER (),
            0
        ),
        2
    ) AS percentual_atraso_nacional

FROM indicadores_estado

ORDER BY percentual_atraso DESC;
