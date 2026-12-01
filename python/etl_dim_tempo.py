
from pathlib import Path

import pandas as pd
from psycopg2.extras import execute_values

from conexao_postgres import conectar_postgres


# ==========================================
# 1. CONFIGURAR CAMINHOS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

ARQUIVO_PEDIDOS = (
    BASE_DIR
    / "data"
    / "raw"
    / "olist_orders_dataset.csv"
)


# ==========================================
# 2. EXTRAIR DATAS DOS PEDIDOS
# ==========================================

print("=== EXTRAÇÃO DAS DATAS ===")

pedidos = pd.read_csv(
    ARQUIVO_PEDIDOS,
    usecols=["order_purchase_timestamp"],
    parse_dates=["order_purchase_timestamp"]
)

print("Pedidos extraídos:", len(pedidos))

datas_compra = pedidos[
    "order_purchase_timestamp"
].dropna()

if datas_compra.empty:
    raise ValueError(
        "Nenhuma data de compra válida foi encontrada."
    )

data_inicial = datas_compra.min().normalize()
data_final = datas_compra.max().normalize()

print("Primeira data:", data_inicial.date())
print("Última data:", data_final.date())


# ==========================================
# 3. GERAR CALENDÁRIO COMPLETO
# ==========================================

print("\n=== GERAÇÃO DO CALENDÁRIO ===")

calendario = pd.DataFrame({
    "data_completa": pd.date_range(
        start=data_inicial,
        end=data_final,
        freq="D"
    )
})

calendario["data_sk"] = (
    calendario["data_completa"]
    .dt.strftime("%Y%m%d")
    .astype(int)
)

calendario["ano"] = (
    calendario["data_completa"].dt.year
)

calendario["mes"] = (
    calendario["data_completa"].dt.month
)

calendario["trimestre"] = (
    calendario["data_completa"].dt.quarter
)

calendario["dia"] = (
    calendario["data_completa"].dt.day
)

calendario["dia_semana"] = (
    calendario["data_completa"].dt.dayofweek + 1
)

nomes_meses = {
    1: "Janeiro",
    2: "Fevereiro",
    3: "Março",
    4: "Abril",
    5: "Maio",
    6: "Junho",
    7: "Julho",
    8: "Agosto",
    9: "Setembro",
    10: "Outubro",
    11: "Novembro",
    12: "Dezembro"
}

calendario["nome_mes"] = (
    calendario["mes"].map(nomes_meses)
)

calendario["fim_semana"] = (
    calendario["dia_semana"].isin([6, 7])
)

print("Datas geradas:", len(calendario))
print("Datas duplicadas:",
      calendario["data_sk"].duplicated().sum())


# ==========================================
# 4. PREPARAR REGISTROS
# ==========================================

colunas = [
    "data_sk",
    "data_completa",
    "ano",
    "mes",
    "trimestre",
    "dia",
    "dia_semana",
    "nome_mes",
    "fim_semana"
]

calendario = calendario[colunas].copy()

# Converter tipos do Pandas para tipos
# nativos do Python, compatíveis com psycopg2.

registros = []

for linha in calendario.itertuples(index=False):
    registros.append((
        int(linha.data_sk),
        linha.data_completa.date(),
        int(linha.ano),
        int(linha.mes),
        int(linha.trimestre),
        int(linha.dia),
        int(linha.dia_semana),
        str(linha.nome_mes),
        bool(linha.fim_semana)
    ))


# ==========================================
# 5. CARREGAR NO POSTGRESQL
# ==========================================

print("\n=== CARGA NO POSTGRESQL ===")

sql_insert = """
    INSERT INTO dw.dim_tempo (
        data_sk,
        data_completa,
        ano,
        mes,
        trimestre,
        dia,
        dia_semana,
        nome_mes,
        fim_semana
    )
    VALUES %s
    ON CONFLICT (data_sk) DO NOTHING;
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
            SELECT
                COUNT(*),
                MIN(data_completa),
                MAX(data_completa)
            FROM dw.dim_tempo;
        """)

        resultado = cursor.fetchone()

        total_banco = resultado[0]
        primeira_data_banco = resultado[1]
        ultima_data_banco = resultado[2]

        # Validar antes de confirmar a transação
        if (
            total_banco != len(calendario)
            or primeira_data_banco != data_inicial.date()
            or ultima_data_banco != data_final.date()
        ):
            raise ValueError(
                "A dimensão Tempo não corresponde "
                "ao calendário gerado."
            )

print("Datas no banco:", total_banco)
print("Primeira data no banco:", primeira_data_banco)
print("Última data no banco:", ultima_data_banco)

print("\n=== CARGA FINALIZADA COM SUCESSO ===")
