
from pathlib import Path
from decimal import Decimal

import pandas as pd
from psycopg2.extras import execute_values

from conexao_postgres import conectar_postgres


# ==========================================
# 1. CONFIGURAÇÕES
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

CAMINHO_CSV = (
    BASE_DIR / "data" / "raw" /
    "olist_order_payments_dataset.csv"
)

TOTAL_ESPERADO = 103886
VALOR_ESPERADO = Decimal("16008872.12")


# ==========================================
# 2. EXTRAÇÃO
# ==========================================

print("\n========== EXTRAÇÃO ==========")

df = pd.read_csv(
    CAMINHO_CSV,
    dtype={
        "order_id": "string",
        "payment_sequential": "int64",
        "payment_type": "string",
        "payment_installments": "int64",
        "payment_value": "string"
    }
)

print("Registros extraídos:", len(df))


# ==========================================
# 3. VALIDAÇÕES
# ==========================================

print("\n========== VALIDAÇÕES ==========")

if len(df) != TOTAL_ESPERADO:
    raise ValueError("Quantidade inesperada de registros.")

if df.isnull().any().any():
    raise ValueError("Existem valores ausentes.")

if df.duplicated(
    subset=["order_id", "payment_sequential"]
).any():
    raise ValueError("Existem chaves compostas duplicadas.")

if (df["payment_installments"] < 0).any():
    raise ValueError("Existem parcelas negativas.")

df["payment_value"] = df["payment_value"].map(Decimal)

if (df["payment_value"] < 0).any():
    raise ValueError("Existem pagamentos negativos.")

total_csv = sum(df["payment_value"], Decimal("0"))

if total_csv != VALOR_ESPERADO:
    raise ValueError(
        f"Total financeiro inesperado: {total_csv}"
    )

print("Chaves compostas: OK")
print("Valores ausentes: OK")
print("Parcelas negativas: 0")
print("Pagamentos negativos: 0")
print("Total financeiro:", total_csv)


# ==========================================
# 4. PREPARAR REGISTROS
# ==========================================

registros = list(
    df[
        [
            "order_id",
            "payment_sequential",
            "payment_type",
            "payment_installments",
            "payment_value"
        ]
    ].itertuples(index=False, name=None)
)


# ==========================================
# 5. CARGA NO POSTGRESQL
# ==========================================

print("\n========== CARGA ==========")

conexao = conectar_postgres()

try:
    with conexao:
        with conexao.cursor() as cursor:

            # Substitui os dados da tabela fato.
            # O rollback protege a carga em caso de erro.
            cursor.execute(
                "TRUNCATE TABLE dw.fato_pagamentos;"
            )

            sql = """
                INSERT INTO dw.fato_pagamentos (
                    order_id,
                    payment_sequential,
                    payment_type,
                    payment_installments,
                    payment_value
                )
                VALUES %s
            """

            execute_values(
                cursor,
                sql,
                registros,
                page_size=1000
            )

            # Validação dentro da transação
            cursor.execute("""
                SELECT
                    COUNT(*),
                    COUNT(DISTINCT order_id),
                    SUM(payment_value)
                FROM dw.fato_pagamentos;
            """)

            quantidade, pedidos, total_banco = (
                cursor.fetchone()
            )

            if quantidade != TOTAL_ESPERADO:
                raise ValueError(
                    "Quantidade divergente no PostgreSQL."
                )

            if total_banco != VALOR_ESPERADO:
                raise ValueError(
                    "Valor financeiro divergente."
                )

            print("Registros carregados:", quantidade)
            print("Pedidos distintos:", pedidos)
            print("Valor total:", total_banco)

    print("\nETL CONCLUÍDO COM SUCESSO!")

except Exception:
    conexao.rollback()
    raise

finally:
    conexao.close()
