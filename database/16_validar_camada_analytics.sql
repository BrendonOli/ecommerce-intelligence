
-- ==========================================
-- ETAPA 5: AUDITORIA DA CAMADA ANALYTICS
-- ==========================================

-- 1. Verificar as Views existentes

SELECT
    table_schema AS esquema,
    table_name AS nome_view

FROM information_schema.views

WHERE table_schema = 'analytics'

ORDER BY table_name;


-- 2. Conferir indicadores executivos

SELECT *
FROM analytics.vw_kpis_executivos;


-- 3. Conferir integridade das categorias

SELECT
    COUNT(*) AS total_categorias,
    SUM(itens_vendidos) AS total_itens,
    SUM(valor_produtos) AS valor_total

FROM analytics.vw_vendas_categorias;


-- 4. Conferir integridade dos estados

SELECT
    COUNT(*) AS total_estados,
    SUM(total_itens) AS total_itens,
    SUM(valor_produtos) AS valor_total

FROM analytics.vw_vendas_estados;


-- 5. Conferir indicadores logísticos

SELECT
    SUM(entregas_validas) AS entregas_validas,
    SUM(entregas_atrasadas) AS entregas_atrasadas

FROM analytics.vw_logistica_estados;


-- 6. Conferir recorrência

SELECT *
FROM analytics.vw_recorrencia_clientes;
