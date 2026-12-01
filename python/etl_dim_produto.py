
from pathlib import Path

import pandas as pd
from psycopg2.extras import execute_values

from conexao_postgres import conectar_postgres


# ==========================================
# 1. CONFIGURAR CAMINHOS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "raw"

ARQUIVO_PRODUTOS = (
    DATA_DIR / "olist_products_dataset.csv"
)

ARQUIVO_TRADUCOES = (
    DATA_DIR / "product_category_name_translation.csv"
)


# ==========================================
# 2. EXTRAÇÃO
# ==========================================

print("=== EXTRAÇÃO DOS DADOS ===")

produtos = pd.read_csv(
    ARQUIVO_PRODUTOS,
    dtype={
        "product_id": "string",
        "product_category_name": "string"
    }
)

traducoes = pd.read_csv(
    ARQUIVO_TRADUCOES,
    dtype="string"
)

print("Produtos extraídos:", len(produtos))
print("Traduções extraídas:", len(traducoes))


# ==========================================
# 3. VALIDAÇÃO DAS CHAVES
# ==========================================

print("\n=== VALIDAÇÃO DAS CHAVES ===")

duplicados = produtos["product_id"].duplicated().sum()
nulos = produtos["product_id"].isna().sum()

print("product_id duplicados:", duplicados)
print("product_id nulos:", nulos)

if duplicados > 0 or nulos > 0:
    raise ValueError(
        "Existem problemas com os identificadores "
        "dos produtos."
    )

if traducoes["product_category_name"].duplicated().any():
    raise ValueError(
        "Existem categorias duplicadas na tabela "
        "de tradução."
    )


# ==========================================
# 4. TRANSFORMAÇÃO
# ==========================================

print("\n=== TRANSFORMAÇÃO DOS DADOS ===")

produtos_tratados = pd.merge(
    produtos,
    traducoes,
    on="product_category_name",
    how="left",
    validate="many_to_one"
)

print(
    "Produtos após a junção:",
    len(produtos_tratados)
)

print(
    "Produtos sem categoria:",
    produtos_tratados[
        "product_category_name"
    ].isna().sum()
)

print(
    "Produtos sem tradução:",
    produtos_tratados[
        "product_category_name_english"
    ].isna().sum()
)

if len(produtos_tratados) != len(produtos):
    raise ValueError(
        "A junção alterou a quantidade de produtos."
    )


# ==========================================
# 5. PREPARAR COLUNAS
# ==========================================

colunas = [
    "product_id",
    "product_category_name",
    "product_category_name_english",
    "product_name_lenght",
    "product_description_lenght",
    "product_photos_qty",
    "product_weight_g",
    "product_length_cm",
    "product_height_cm",
    "product_width_cm"
]

# O dataset Olist usa 'lenght' em vez de 'length'
# nos nomes originais de duas colunas.

produtos_tratados = produtos_tratados[colunas].copy()

# Ajustar nomes para a estrutura do PostgreSQL
produtos_tratados = produtos_tratados.rename(
    columns={
        "product_name_lenght":
            "product_name_lenght",
        "product_description_lenght":
            "product_description_lenght"
    }
)

# Converter colunas numéricas para inteiros
# preservando valores ausentes.
colunas_numericas = [
    "product_name_lenght",
    "product_description_lenght",
    "product_photos_qty",
    "product_weight_g",
    "product_length_cm",
    "product_height_cm",
    "product_width_cm"
]

for coluna in colunas_numericas:
    produtos_tratados[coluna] = pd.to_numeric(
        produtos_tratados[coluna],
        errors="raise"
    ).astype("Int64")

# Converter valores ausentes para None
produtos_tratados = produtos_tratados.astype(object)
produtos_tratados = produtos_tratados.where(
    pd.notna(produtos_tratados),
    None
)


# ==========================================
# 6. PREPARAR REGISTROS
# ==========================================

registros = list(
    produtos_tratados.itertuples(
        index=False,
        name=None
    )
)


# ==========================================
# 7. CARREGAR NO POSTGRESQL
# ==========================================

print("\n=== CARGA NO POSTGRESQL ===")

sql_insert = """
    INSERT INTO dw.dim_produto (
        product_id,
        product_category_name,
        product_category_name_english,
        product_name_lenght,
        product_description_lenght,
        product_photos_qty,
        product_weight_g,
        product_length_cm,
        product_height_cm,
        product_width_cm
    )
    VALUES %s
    ON CONFLICT (product_id) DO NOTHING;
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
            FROM dw.dim_produto;
        """)

        total_banco = cursor.fetchone()[0]

print(
    "Produtos carregados:",
    total_banco
)

if total_banco != len(produtos):
    raise ValueError(
        "A quantidade de produtos no banco "
        "não corresponde ao CSV."
    )

print("\n=== CARGA FINALIZADA COM SUCESSO ===")
