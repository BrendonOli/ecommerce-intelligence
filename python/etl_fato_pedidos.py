
from pathlib import Path
from decimal import Decimal

import pandas as pd
from psycopg2.extras import execute_values

from conexao_postgres import conectar_postgres


# ==========================================
# 1. CONFIGURAÇÕES
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

ARQUIVO_PEDIDOS = (
    BASE_DIR
    / "data"
    / "raw"
    / "olist_orders_dataset.csv"
)

print("=== ETL FATO PEDIDOS ===")


# ==========================================
# 2. EXTRAÇÃO
# ==========================================

print("\n=== EXTRAÇÃO ===")

colunas_data = [
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date"
]

pedidos = pd.read_csv(
    ARQUIVO_PEDIDOS,
    dtype={
        "order_id": "string",
        "customer_id": "string",
        "order_status": "string"
    },
    parse_dates=colunas_data
)

print("Pedidos extraídos:", len(pedidos))


# ==========================================
# 3. VALIDAÇÃO INICIAL
# ==========================================

print("\n=== VALIDAÇÃO INICIAL ===")

duplicados = pedidos["order_id"].duplicated().sum()
print("order_id duplicados:", duplicados)

if duplicados:
    raise ValueError(
        "Existem order_id duplicados."
    )

campos_obrigatorios = [
    "order_id",
    "customer_id",
    "order_status",
    "order_purchase_timestamp"
]

if pedidos[campos_obrigatorios].isna().any().any():
    raise ValueError(
        "Existem campos obrigatórios nulos."
    )


# ==========================================
# 4. TRANSFORMAÇÕES
# ==========================================

print("\n=== TRANSFORMAÇÃO ===")

pedidos["data_compra_sk"] = (
    pedidos["order_purchase_timestamp"]
    .dt.strftime("%Y%m%d")
    .astype(int)
)

# Tempo entre a compra e a entrega ao cliente,
# medido em dias, com duas casas decimais.
pedidos["tempo_entrega_dias"] = (
    (
        pedidos["order_delivered_customer_date"]
        - pedidos["order_purchase_timestamp"]
    ).dt.total_seconds() / 86400
).round(2)

# Comparação por DATA, não por horário.
# Uma entrega na data estimada não é atraso.
tem_entrega = (
    pedidos["order_delivered_customer_date"].notna()
)

tem_previsao = (
    pedidos["order_estimated_delivery_date"].notna()
)

tem_comparacao = tem_entrega & tem_previsao

pedidos["entrega_atrasada"] = pd.NA

pedidos.loc[
    tem_comparacao,
    "entrega_atrasada"
] = (
    pedidos.loc[
        tem_comparacao,
        "order_delivered_customer_date"
    ].dt.normalize().gt(
        pedidos.loc[
            tem_comparacao,
            "order_estimated_delivery_date"
        ].dt.normalize()
    )
)

print(
    "Pedidos sem entrega real:",
    (~tem_entrega).sum()
)

print(
    "Pedidos com comparação válida:",
    tem_comparacao.sum()
)

print(
    "Pedidos atrasados:",
    pedidos["entrega_atrasada"].eq(True).sum()
)

# Verificar durações negativas
duracoes_negativas = (
    pedidos["tempo_entrega_dias"] < 0
).sum()

print(
    "Durações negativas:",
    duracoes_negativas
)

if duracoes_negativas:
    raise ValueError(
        "Existem tempos de entrega negativos."
    )


# ==========================================
# 5. CONSULTAR DIMENSÕES
# ==========================================

print("\n=== CONSULTANDO DIMENSÕES ===")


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

    datas = consultar_dataframe(
        conexao,
        """
        SELECT data_sk
        FROM dw.dim_tempo
        """
    )


# ==========================================
# 6. RELACIONAR CHAVES
# ==========================================

pedidos = pedidos.merge(
    clientes,
    on="customer_id",
    how="left",
    validate="many_to_one"
)

pedidos = pedidos.merge(
    datas.rename(
        columns={"data_sk": "data_compra_sk"}
    ),
    on="data_compra_sk",
    how="left",
    validate="many_to_one",
    indicator="validacao_data"
)

clientes_faltantes = pedidos["cliente_sk"].isna().sum()

datas_faltantes = (
    pedidos["validacao_data"] != "both"
).sum()

print(
    "Clientes sem correspondência:",
    clientes_faltantes
)

print(
    "Datas sem correspondência:",
    datas_faltantes
)

if clientes_faltantes or datas_faltantes:
    raise ValueError(
        "Existem pedidos sem correspondência "
        "nas dimensões."
    )


# ==========================================
# 7. PREPARAR REGISTROS
# ==========================================

print("\n=== PREPARANDO REGISTROS ===")


def timestamp_ou_none(valor):
    if pd.isna(valor):
        return None

    return valor.to_pydatetime()


def decimal_ou_none(valor):
    if pd.isna(valor):
        return None

    return Decimal(str(valor))


def booleano_ou_none(valor):
    if pd.isna(valor):
        return None

    return bool(valor)


registros = []

for linha in pedidos.itertuples(index=False):

    registros.append((
        str(linha.order_id),
        int(linha.cliente_sk),
        int(linha.data_compra_sk),
        str(linha.order_status),
        timestamp_ou_none(
            linha.order_purchase_timestamp
        ),
        timestamp_ou_none(
            linha.order_approved_at
        ),
        timestamp_ou_none(
            linha.order_delivered_carrier_date
        ),
        timestamp_ou_none(
            linha.order_delivered_customer_date
        ),
        timestamp_ou_none(
            linha.order_estimated_delivery_date
        ),
        decimal_ou_none(
            linha.tempo_entrega_dias
        ),
        booleano_ou_none(
            linha.entrega_atrasada
        )
    ))

print("Registros preparados:", len(registros))


# ==========================================
# 8. CARGA NO POSTGRESQL
# ==========================================

print("\n=== CARGA NO POSTGRESQL ===")

sql_insert = """
    INSERT INTO dw.fato_pedidos (
        order_id,
        cliente_sk,
        data_compra_sk,
        order_status,
        data_compra,
        data_aprovacao,
        data_envio_transportadora,
        data_entrega_cliente,
        data_entrega_estimada,
        tempo_entrega_dias,
        entrega_atrasada
    )
    VALUES %s
    ON CONFLICT (order_id) DO NOTHING;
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
            FROM dw.fato_pedidos;
        """)

        total_banco = cursor.fetchone()[0]

        if total_banco != len(pedidos):
            raise ValueError(
                "Quantidade de pedidos no banco "
                "diferente da origem."
            )

print("Pedidos no banco:", total_banco)
print("\n=== CARGA FINALIZADA COM SUCESSO ===")
