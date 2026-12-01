
-- ==========================================
-- ETAPA 5: VENDAS POR CATEGORIA
-- ==========================================

SELECT
    COALESCE(
        dp.product_category_name_english,
        dp.product_category_name,
        'Sem categoria'
    ) AS categoria,

    COUNT(*) AS itens_vendidos,

    COUNT(DISTINCT fv.order_id) AS pedidos,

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
    )

ORDER BY valor_produtos DESC;
