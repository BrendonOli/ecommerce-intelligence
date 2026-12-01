
from pathlib import Path
from decimal import Decimal

import pandas as pd
from psycopg2.extras import execute_values

from conexao_postgres import conectar_postgres


# ==========================================
# 1. CONFIGURAÇÕES
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "raw"

print("=== ETL FATO VENDAS ===")


# ==========================================
# 2. EXTRAÇÃO DOS CSVs
# ==========================================

print("\n=== EXTRAÇÃO ===")

itens = pd.read_csv(
    DATA_DIR / "olist_order_items_dataset.csv",
    dtype={
        "order_id": "string",
        "product_id": "string",
        "seller_id": "string"
    }
)

pedidos = pd.read_csv(
    DATA_DIR / "olist_orders_dataset.csv",
    dtype={
        "order_id": "string",
        "customer_id": "string"
    },
    parse_dates=["order_purchase_timestamp"]
)

print("Itens extraídos:", len(itens))
print("Pedidos extraídos:", len(pedidos))


# ==========================================
# 3. VALIDAÇÕES INICIAIS
# ==========================================

print("\n=== VALIDAÇÕES INICIAIS ===")

chave_item = ["order_id", "order_item_id"]

duplicados = itens.duplicated(
    subset=chave_item
).sum()

print("Itens duplicados:", duplicados)

if duplicados:
    raise ValueError(
        "Existem combinações duplicadas "
        "de order_id e order_item_id."
    )

campos_obrigatorios = [
    "order_id",
    "order_item_id",
    "product_id",
    "seller_id",
    "price",
    "freight_value"
]

if itens[campos_obrigatorios].isna().any().any():
    raise ValueError(
        "Existem campos obrigatórios nulos nos itens."
    )

if pedidos["order_id"].duplicated().any():
    raise ValueError(
        "Existem order_id duplicados em pedidos."
    )


# ==========================================
# 4. COMBINAR ITENS E PEDIDOS
# ==========================================

print("\n=== TRANSFORMAÇÃO ===")

vendas = itens.merge(
    pedidos[
        [
            "order_id",
            "customer_id",
            "order_purchase_timestamp"
        ]
    ],
    on="order_id",
    how="left",
    validate="many_to_one"
)

if len(vendas) != len(itens):
    raise ValueError(
        "A junção alterou o número de itens."
    )

if vendas[
    ["customer_id", "order_purchase_timestamp"]
].isna().any().any():
    raise ValueError(
        "Existem itens sem cliente ou data de compra."
    )

vendas["data_compra_sk"] = (
    vendas["order_purchase_timestamp"]
    .dt.strftime("%Y%m%d")
    .astype(int)
)



# ==========================================
# 5. BUSCAR AS DIMENSÕES NO BANCO
# ==========================================

print("\n=== BUSCANDO CHAVES DAS DIMENSÕES ===")


def consultar_dataframe(conexao, sql):

    with conexao.cursor() as cursor:

        cursor.execute(sql)

        registros = cursor.fetchall()

        colunas = [
            coluna[0]
            for coluna in cursor.description
        ]

    return pd.DataFrame(
        registros,
        columns=colunas
    )


with conectar_postgres() as conexao:

    clientes = consultar_dataframe(
        conexao,
        """
        SELECT customer_id, cliente_sk
        FROM dw.dim_cliente
        """
    )

    produtos = consultar_dataframe(
        conexao,
        """
        SELECT product_id, produto_sk
        FROM dw.dim_produto
        """
    )

    vendedores = consultar_dataframe(
        conexao,
        """
        SELECT seller_id, vendedor_sk
        FROM dw.dim_vendedor
        """
    )

    datas = consultar_dataframe(
        conexao,
        """
        SELECT data_sk
        FROM dw.dim_tempo
        """
    )



# ==========================================
# 6. RELACIONAR CHAVES SUBSTITUTAS
# ==========================================

vendas = vendas.merge(
    clientes,
    on="customer_id",
    how="left",
    validate="many_to_one"
)

vendas = vendas.merge(
    produtos,
    on="product_id",
    how="left",
    validate="many_to_one"
)

vendas = vendas.merge(
    vendedores,
    on="seller_id",
    how="left",
    validate="many_to_one"
)

vendas = vendas.merge(
    datas.rename(
        columns={"data_sk": "data_compra_sk"}
    ),
    on="data_compra_sk",
    how="left",
    validate="many_to_one",
    indicator="validacao_data"
)

campos_sk = [
    "cliente_sk",
    "produto_sk",
    "vendedor_sk"
]

for coluna in campos_sk:
    faltantes = vendas[coluna].isna().sum()
    print(f"{coluna} sem correspondência:", faltantes)

    if faltantes:
        raise ValueError(
            f"Existem {faltantes} registros sem {coluna}."
        )

datas_faltantes = (
    vendas["validacao_data"] != "both"
).sum()

print("Datas sem correspondência:", datas_faltantes)

if datas_faltantes:
    raise ValueError(
        "Existem datas de compra ausentes na dim_tempo."
    )

if len(vendas) != len(itens):
    raise ValueError(
        "A quantidade de itens mudou após os merges."
    )

print("Itens preparados:", len(vendas))


# ==========================================
# 7. PREPARAR REGISTROS
# ==========================================

print("\n=== PREPARANDO CARGA ===")

registros = []

for linha in vendas.itertuples(index=False):

    registros.append((
        str(linha.order_id),
        int(linha.order_item_id),
        int(linha.cliente_sk),
        int(linha.produto_sk),
        int(linha.vendedor_sk),
        int(linha.data_compra_sk),
        Decimal(str(linha.price)),
        Decimal(str(linha.freight_value))
    ))


# ==========================================
# 8. INSERIR NO POSTGRESQL
# ==========================================

print("\n=== CARGA NO POSTGRESQL ===")

sql_insert = """
    INSERT INTO dw.fato_vendas (
        order_id,
        order_item_id,
        cliente_sk,
        produto_sk,
        vendedor_sk,
        data_compra_sk,
        preco_produto,
        valor_frete
    )
    VALUES %s
    ON CONFLICT (order_id, order_item_id)
    DO NOTHING;
"""

with conectar_postgres() as conexao:

    with conexao.cursor() as cursor:

        execute_values(
            cursor,
            sql_insert,
            registros,
            page_size=1000
        )

        cursor.execute("""
            SELECT COUNT(*)
            FROM dw.fato_vendas;
        """)

        total_banco = cursor.fetchone()[0]

        if total_banco != len(itens):
            raise ValueError(
                "Quantidade de registros no banco "
                "diferente da origem."
            )

print("Itens no banco:", total_banco)
print("\n=== CARGA FINALIZADA COM SUCESSO ===")
