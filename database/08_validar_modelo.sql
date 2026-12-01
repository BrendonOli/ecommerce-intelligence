
-- =====================================================
-- E-COMMERCE INTELLIGENCE
-- ETAPA 3 - VALIDAÇÃO DO MODELO DIMENSIONAL
-- =====================================================

-- 1. Verificar as tabelas criadas
SELECT
    table_schema,
    table_name
FROM information_schema.tables
WHERE table_schema = 'dw'
  AND table_type = 'BASE TABLE'
ORDER BY table_name;


-- 2. Verificar a quantidade de colunas por tabela
SELECT
    table_name,
    COUNT(*) AS quantidade_colunas
FROM information_schema.columns
WHERE table_schema = 'dw'
GROUP BY table_name
ORDER BY table_name;


-- 3. Verificar a quantidade de registros
SELECT
    'dim_cliente' AS tabela,
    COUNT(*) AS registros
FROM dw.dim_cliente

UNION ALL

SELECT 'dim_produto', COUNT(*)
FROM dw.dim_produto

UNION ALL

SELECT 'dim_vendedor', COUNT(*)
FROM dw.dim_vendedor

UNION ALL

SELECT 'dim_tempo', COUNT(*)
FROM dw.dim_tempo

UNION ALL

SELECT 'fato_vendas', COUNT(*)
FROM dw.fato_vendas

UNION ALL

SELECT 'fato_pedidos', COUNT(*)
FROM dw.fato_pedidos;
