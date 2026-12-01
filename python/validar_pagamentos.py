
import pandas as pd

# Caminho do arquivo original
caminho = "data/raw/olist_order_payments_dataset.csv"

# Carregar os dados
df = pd.read_csv(caminho)

# 1. Estrutura
print("\n========== ESTRUTURA ==========")
print("Linhas e colunas:", df.shape)
print("\nColunas:")
print(df.columns.tolist())

# 2. Tipos de dados
print("\n========== TIPOS DE DADOS ==========")
print(df.dtypes)

# 3. Valores ausentes
print("\n========== VALORES AUSENTES ==========")
print(df.isnull().sum())

# 4. Registros duplicados
print("\n========== DUPLICADOS ==========")
print("Linhas duplicadas:", df.duplicated().sum())

# 5. Formas de pagamento
print("\n========== FORMAS DE PAGAMENTO ==========")
print(df["payment_type"].value_counts(dropna=False))

# 6. Quantidade de parcelas
print("\n========== PARCELAMENTO ==========")
print(df["payment_installments"].value_counts().sort_index())

# 7. Estatísticas dos valores
print("\n========== VALORES PAGOS ==========")
print(df["payment_value"].describe())

# 8. Primeiros registros
print("\n========== PRIMEIROS REGISTROS ==========")
print(df.head(10))


# ==========================================
# 9. VALIDAÇÃO DE INTEGRIDADE DOS PAGAMENTOS
# ==========================================

print("\n========== INTEGRIDADE DOS PAGAMENTOS ==========")

# Pedidos distintos
print("Pedidos distintos:", df["order_id"].nunique())

# Pedidos com múltiplos registros de pagamento
pagamentos_por_pedido = df.groupby("order_id").size()

print(
    "Pedidos com múltiplos pagamentos:",
    (pagamentos_por_pedido > 1).sum()
)

print(
    "Máximo de registros por pedido:",
    pagamentos_por_pedido.max()
)

# Verificar duplicidade da chave composta
print(
    "Chaves order_id + payment_sequential duplicadas:",
    df.duplicated(
        subset=["order_id", "payment_sequential"]
    ).sum()
)

# ==========================================
# 10. VALORES E PARCELAS ZERO
# ==========================================

print("\n========== VALORES E PARCELAS ZERO ==========")

print(
    "Pagamentos com valor zero:",
    (df["payment_value"] == 0).sum()
)

print(
    "Pagamentos com parcelas zero:",
    (df["payment_installments"] == 0).sum()
)

print("\nRegistros com parcelas zero:")
print(
    df[df["payment_installments"] == 0]
)

print("\nRegistros com modalidade não definida:")
print(
    df[df["payment_type"] == "not_defined"]
)

# ==========================================
# 11. CONFERÊNCIA COM A BASE DE PEDIDOS
# ==========================================

print("\n========== CONFERÊNCIA COM PEDIDOS ==========")

caminho_pedidos = "data/raw/olist_orders_dataset.csv"

pedidos = pd.read_csv(
    caminho_pedidos,
    usecols=["order_id"]
)

ids_pedidos = set(pedidos["order_id"])
ids_pagamentos = set(df["order_id"])

sem_correspondencia = ids_pagamentos - ids_pedidos

print("Pedidos na base original:", len(ids_pedidos))

print("Pedidos distintos com pagamento:", len(ids_pagamentos))

print(
    "Pagamentos sem pedido correspondente:",
    len(sem_correspondencia)
)

# ==========================================
# 12. DISTRIBUIÇÃO DE PAGAMENTOS POR PEDIDO
# ==========================================

print("\n========== REGISTROS POR PEDIDO ==========")

print(
    pagamentos_por_pedido.value_counts().sort_index()
)



# ==========================================
# 13. INVESTIGAÇÃO DAS EXCEÇÕES
# ==========================================

print("\n========== PAGAMENTOS COM VALOR ZERO ==========")

print(
    df[df["payment_value"] == 0].to_string(index=False)
)

print("\n========== PAGAMENTOS COM PARCELAS ZERO ==========")

print(
    df[df["payment_installments"] == 0].to_string(index=False)
)

print("\n========== PEDIDOS SEM REGISTRO DE PAGAMENTO ==========")

pedidos_sem_pagamento = pedidos[
    ~pedidos["order_id"].isin(df["order_id"])
]

print(pedidos_sem_pagamento.to_string(index=False))

print("\n========== STATUS DO PEDIDO SEM PAGAMENTO ==========")

pedidos_completos = pd.read_csv(
    caminho_pedidos
)

print(
    pedidos_completos[
        pedidos_completos["order_id"].isin(
            pedidos_sem_pagamento["order_id"]
        )
    ].to_string(index=False)
)

print("\n========== VALOR TOTAL DOS PAGAMENTOS ==========")

print(
    "Valor total:",
    round(df["payment_value"].sum(), 2)
)
