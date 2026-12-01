
-- ==========================================
-- ETAPA 5: CAMADA ANALYTICS
-- VIEW 1: KPIs EXECUTIVOS
-- ==========================================

CREATE OR REPLACE VIEW analytics.vw_kpis_executivos AS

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



-- ==========================================
-- VIEW 2: VENDAS MENSAIS
-- ==========================================

CREATE OR REPLACE VIEW analytics.vw_vendas_mensais AS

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



-- ==========================================
-- VIEW 2: VENDAS MENSAIS
-- ==========================================

CREATE OR REPLACE VIEW analytics.vw_vendas_mensais AS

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

    MAKE_DATE(ano, mes, 1)
        AS mes_referencia,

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

FROM indicadores;





-- ==========================================
-- VIEW 3: VENDAS POR CATEGORIA
-- ==========================================

CREATE OR REPLACE VIEW analytics.vw_vendas_categorias AS

SELECT
    COALESCE(
        dp.product_category_name_english,
        dp.product_category_name,
        'Sem categoria'
    ) AS categoria,

    COUNT(*) AS itens_vendidos,

    COUNT(DISTINCT fv.order_id) AS total_pedidos,

    ROUND(
        SUM(fv.preco_produto),
        2
    ) AS valor_produtos,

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

INNER JOIN dw.dim_produto dp
    ON fv.produto_sk = dp.produto_sk

WHERE fp.order_status = 'delivered'

GROUP BY
    COALESCE(
        dp.product_category_name_english,
        dp.product_category_name,
        'Sem categoria'
    );





-- ==========================================
-- VIEW 4: VENDAS POR ESTADO
-- ==========================================

CREATE OR REPLACE VIEW analytics.vw_vendas_estados AS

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

GROUP BY dc.customer_state;




-- ==========================================
-- VIEW 5: LOGÍSTICA POR ESTADO
-- ==========================================

CREATE OR REPLACE VIEW analytics.vw_logistica_estados AS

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
      AND fp.tempo_entrega_dias IS NOT NULL
      AND fp.entrega_atrasada IS NOT NULL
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
            SUM(entregas_validas) OVER (), 0
        ),
        2
    ) AS percentual_atraso_nacional

FROM indicadores_estado;




-- ==========================================
-- VIEW 6: RECORRÊNCIA DE CLIENTES
-- ==========================================

CREATE OR REPLACE VIEW analytics.vw_recorrencia_clientes AS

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
