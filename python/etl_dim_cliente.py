
from pathlib import Path

import pandas as pd
from psycopg2.extras import execute_values

from conexao_postgres import conectar_postgres


# ==========================================
# 1. CONFIGURAR CAMINHOS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data" / "raw"

ARQUIVO_CLIENTES = (
    DATA_DIR / "olist_customers_dataset.csv"
)


# ==========================================
# 2. EXTRAÇÃO DOS DADOS
# ==========================================

print("=== EXTRAÇÃO DOS DADOS ===")

clientes = pd.read_csv(
    ARQUIVO_CLIENTES,
    dtype={
        "customer_id": "string",
        "customer_unique_id": "string",
        "customer_zip_code_prefix": "string",
        "customer_city": "string",
        "customer_state": "string"
    }
)

print("Registros extraídos:", len(clientes))
print("Colunas:", len(clientes.columns))


# ==========================================
# 3. VALIDAÇÃO E TRANSFORMAÇÃO
# ==========================================

print("\n=== VALIDAÇÃO DOS DADOS ===")

print(
    "customer_id duplicados:",
    clientes["customer_id"].duplicated().sum()
)

print(
    "customer_id nulos:",
    clientes["customer_id"].isna().sum()
)

print(
    "customer_unique_id nulos:",
    clientes["customer_unique_id"].isna().sum()
)

# Campos obrigatórios no banco
campos_obrigatorios = [
    "customer_id",
    "customer_unique_id"
]

if clientes[campos_obrigatorios].isna().any().any():
    raise ValueError(
        "Existem identificadores obrigatórios nulos."
    )

if clientes["customer_id"].duplicated().any():
    raise ValueError(
        "Existem customer_id duplicados."
    )

# Preparar os nomes das colunas para a dimensão
clientes_tratados = clientes.rename(
    columns={
        "customer_zip_code_prefix":
            "customer_zip_code_prefix",
        "customer_city": "customer_city",
        "customer_state": "customer_state"
    }
).copy()

# Converter valores ausentes para None,
# compatível com NULL no PostgreSQL
clientes_tratados = clientes_tratados.astype(object)
clientes_tratados = clientes_tratados.where(
    pd.notna(clientes_tratados),
    None
)

print(
    "Registros preparados:",
    len(clientes_tratados)
)


# ==========================================
# 4. PREPARAR REGISTROS PARA CARGA
# ==========================================

colunas = [
    "customer_id",
    "customer_unique_id",
    "customer_zip_code_prefix",
    "customer_city",
    "customer_state"
]

registros = list(
    clientes_tratados[colunas].itertuples(
        index=False,
        name=None
    )
)


# ==========================================
# 5. CARREGAR NO POSTGRESQL
# ==========================================

print("\n=== CARGA NO POSTGRESQL ===")

sql_insert = """
    INSERT INTO dw.dim_cliente (
        customer_id,
        customer_unique_id,
        customer_zip_code_prefix,
        customer_city,
        customer_state
    )
    VALUES %s
    ON CONFLICT (customer_id) DO NOTHING;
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
            FROM dw.dim_cliente;
        """)

        total_banco = cursor.fetchone()[0]

print(
    "Registros na dimensão:",
    total_banco
)

if total_banco != len(clientes_tratados):
    raise ValueError(
        "A quantidade de registros no banco "
        "não corresponde à quantidade do CSV."
    )

print("\n=== CARGA FINALIZADA COM SUCESSO ===")
