
from pathlib import Path

import pandas as pd
from psycopg2.extras import execute_values

from conexao_postgres import conectar_postgres


# ==========================================
# 1. CONFIGURAR CAMINHOS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data" / "raw"

ARQUIVO_VENDEDORES = (
    DATA_DIR / "olist_sellers_dataset.csv"
)


# ==========================================
# 2. EXTRAÇÃO DOS DADOS
# ==========================================

print("=== EXTRAÇÃO DOS DADOS ===")

vendedores = pd.read_csv(
    ARQUIVO_VENDEDORES,
    dtype={
        "seller_id": "string",
        "seller_zip_code_prefix": "string",
        "seller_city": "string",
        "seller_state": "string"
    }
)

print("Vendedores extraídos:", len(vendedores))
print("Colunas:", len(vendedores.columns))


# ==========================================
# 3. VALIDAÇÃO DOS DADOS
# ==========================================

print("\n=== VALIDAÇÃO DOS DADOS ===")

duplicados = vendedores["seller_id"].duplicated().sum()

nulos = vendedores["seller_id"].isna().sum()

print("seller_id duplicados:", duplicados)
print("seller_id nulos:", nulos)

if duplicados > 0:
    raise ValueError(
        "Existem seller_id duplicados no arquivo."
    )

if nulos > 0:
    raise ValueError(
        "Existem seller_id nulos no arquivo."
    )


# ==========================================
# 4. TRANSFORMAÇÃO
# ==========================================

print("\n=== TRANSFORMAÇÃO DOS DADOS ===")

colunas = [
    "seller_id",
    "seller_zip_code_prefix",
    "seller_city",
    "seller_state"
]

vendedores_tratados = vendedores[colunas].copy()

# Preservar NULL no PostgreSQL
vendedores_tratados = vendedores_tratados.astype(object)

vendedores_tratados = vendedores_tratados.where(
    pd.notna(vendedores_tratados),
    None
)

print(
    "Registros preparados:",
    len(vendedores_tratados)
)


# ==========================================
# 5. PREPARAR REGISTROS
# ==========================================

registros = list(
    vendedores_tratados.itertuples(
        index=False,
        name=None
    )
)


# ==========================================
# 6. CARGA NO POSTGRESQL
# ==========================================

print("\n=== CARGA NO POSTGRESQL ===")

sql_insert = """
    INSERT INTO dw.dim_vendedor (
        seller_id,
        seller_zip_code_prefix,
        seller_city,
        seller_state
    )
    VALUES %s
    ON CONFLICT (seller_id) DO NOTHING;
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
            FROM dw.dim_vendedor;
        """)

        total_banco = cursor.fetchone()[0]

print("Vendedores carregados:", total_banco)

if total_banco != len(vendedores_tratados):
    raise ValueError(
        "Quantidade de vendedores no banco "
        "não corresponde ao arquivo CSV."
    )

print("\n=== CARGA FINALIZADA COM SUCESSO ===")
