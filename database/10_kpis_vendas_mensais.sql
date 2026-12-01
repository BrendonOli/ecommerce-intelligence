
-- ==========================================
-- ETAPA 5: ANÁLISE MENSAL DE VENDAS
-- ==========================================

WITH vendas_mensais AS (

    SELECT
        dt.ano,
        dt.mes,

        COUNT(DISTINCT fv.order_id)
            AS total_pedidos,

        COUNT(*)
            AS total_itens,

        SUM(fv.preco_produto)
            AS valor_produtos

    FROM dw.fato_vendas fv

    INNER JOIN dw.fato_pedidos fp
        ON fv.order_id = fp.order_id

    INNER JOIN dw.dim_tempo dt
        ON fv.data_compra_sk = dt.data_sk

    WHERE fp.order_status = 'delivered'

    GROUP BY
        dt.ano,
        dt.mes
),

indicadores AS (

    SELECT
        ano,
        mes,
        total_pedidos,
        total_itens,

        ROUND(valor_produtos, 2)
            AS valor_produtos,

        ROUND(
            valor_produtos
            / NULLIF(total_pedidos, 0),
            2
        ) AS ticket_medio,

        LAG(valor_produtos) OVER (
            ORDER BY ano, mes
        ) AS valor_mes_anterior

    FROM vendas_mensais
)

SELECT
    ano,
    mes,
    total_pedidos,
    total_itens,
    valor_produtos,
    ticket_medio,

    ROUND(
        100.0 * (
            valor_produtos - valor_mes_anterior
        ) / NULLIF(valor_mes_anterior, 0),
        2
    ) AS crescimento_mom_pct

FROM indicadores

ORDER BY ano, mes;
