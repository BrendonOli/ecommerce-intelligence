
from pathlib import Path
import pandas as pd

# ==========================================================
# 1. CONFIGURAÇÃO E CARREGAMENTO DOS DADOS
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "raw"

pedidos = pd.read_csv(
    DATA_DIR / "olist_orders_dataset.csv"
)

clientes = pd.read_csv(
    DATA_DIR / "olist_customers_dataset.csv"
)

print("\n=== DADOS CARREGADOS ===")

print("Pedidos:", len(pedidos))
print("Clientes:", len(clientes))

print("\n=== IDENTIFICADORES ===")

print(
    "customer_id únicos:",
    clientes["customer_id"].nunique()
)

print(
    "customer_unique_id únicos:",
    clientes["customer_unique_id"].nunique()
)



# ==========================================================
# 2. RELACIONAMENTO PEDIDOS E CLIENTES
# ==========================================================

pedidos_clientes = pedidos.merge(
    clientes[
        [
            "customer_id",
            "customer_unique_id"
        ]
    ],
    on="customer_id",
    how="left",
    validate="many_to_one"
)

print("\n=== VALIDAÇÃO DA JUNÇÃO ===")

print(
    "Pedidos após merge:",
    len(pedidos_clientes)
)

print(
    "Pedidos sem cliente único:",
    pedidos_clientes[
        "customer_unique_id"
    ].isna().sum()
)

assert len(pedidos_clientes) == len(pedidos), (
    "A quantidade de pedidos foi alterada."
)



# ==========================================================
# 3. CLIENTES COM PEDIDOS ENTREGUES
# ==========================================================

pedidos_entregues = pedidos_clientes[
    pedidos_clientes["order_status"] == "delivered"
].copy()

print("\n=== PEDIDOS ENTREGUES ===")

print(
    "Pedidos entregues:",
    pedidos_entregues["order_id"].nunique()
)

print(
    "Clientes únicos:",
    pedidos_entregues[
        "customer_unique_id"
    ].nunique()
)


# ==========================================================
# 4. QUANTIDADE DE PEDIDOS POR CLIENTE
# ==========================================================

pedidos_por_cliente = (
    pedidos_entregues
    .groupby("customer_unique_id")
    .agg(
        quantidade_pedidos=("order_id", "nunique")
    )
    .reset_index()
)

# Clientes que fizeram exatamente um pedido
clientes_unicos = (
    pedidos_por_cliente[
        pedidos_por_cliente["quantidade_pedidos"] == 1
    ]
    .shape[0]
)

# Clientes que fizeram dois ou mais pedidos
clientes_recorrentes = (
    pedidos_por_cliente[
        pedidos_por_cliente["quantidade_pedidos"] >= 2
    ]
    .shape[0]
)

total_clientes = len(pedidos_por_cliente)

taxa_recompra = (
    clientes_recorrentes / total_clientes * 100
    if total_clientes > 0 else 0
)

print("\n=== ANÁLISE DE RECORRÊNCIA ===")

print("Total de clientes únicos:", total_clientes)

print(
    "Clientes com apenas 1 pedido:",
    clientes_unicos
)

print(
    "Clientes com 2 ou mais pedidos:",
    clientes_recorrentes
)

print(
    f"Taxa de recompra: {taxa_recompra:.2f}%"
)

print(
    "Máximo de pedidos por cliente:",
    pedidos_por_cliente["quantidade_pedidos"].max()
)

assert (
    clientes_unicos + clientes_recorrentes
    == total_clientes
), "A classificação dos clientes não fecha."



# ==========================================================
# 5. DISTRIBUIÇÃO DA FREQUÊNCIA DE COMPRA
# ==========================================================

frequencia_compras = (
    pedidos_por_cliente["quantidade_pedidos"]
    .value_counts()
    .sort_index()
    .reset_index()
)

frequencia_compras.columns = [
    "quantidade_pedidos",
    "quantidade_clientes"
]

frequencia_compras["participacao_pct"] = (
    frequencia_compras["quantidade_clientes"]
    / total_clientes
    * 100
)

print("\n=== FREQUÊNCIA DE COMPRA ===")

print(
    frequencia_compras.round({
        "participacao_pct": 2
    }).to_string(index=False)
)

# Conferência dos totais
assert (
    frequencia_compras["quantidade_clientes"].sum()
    == total_clientes
), "A distribuição não corresponde ao total de clientes."




# ==========================================================
# 6. GRÁFICO DE FREQUÊNCIA DE COMPRA
# ==========================================================

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

fig, ax = plt.subplots(figsize=(12, 6))

barras = ax.bar(
    frequencia_compras["quantidade_pedidos"],
    frequencia_compras["quantidade_clientes"],
    color="#2563EB"
)

ax.set_title(
    "Distribuição da Frequência de Compra - Olist",
    fontsize=15,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Quantidade de pedidos por cliente")
ax.set_ylabel("Quantidade de clientes")

ax.set_xticks(
    frequencia_compras["quantidade_pedidos"]
)

# Escala linear (não logarítmica)
ax.set_yscale("linear")

# Formatação com separador de milhares
ax.yaxis.set_major_formatter(
    FuncFormatter(
        lambda valor, pos: f"{valor:,.0f}".replace(",", ".")
    )
)

# Exibir os valores acima das barras
for barra in barras:
    altura = barra.get_height()

    ax.annotate(
        f"{int(altura):,}".replace(",", "."),
        xy=(
            barra.get_x() + barra.get_width() / 2,
            altura
        ),
        xytext=(0, 4),
        textcoords="offset points",
        ha="center",
        va="bottom",
        fontsize=9
    )

# Espaço para os rótulos
ax.set_ylim(
    0,
    frequencia_compras["quantidade_clientes"].max() * 1.12
)

ax.grid(
    axis="y",
    linestyle="--",
    alpha=0.25
)

ax.set_axisbelow(True)

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

plt.tight_layout()



# ==========================================================
# 7. EXPORTAÇÃO
# ==========================================================

PASTA_GRAFICOS = (
    BASE_DIR / "documentation" / "graficos"
)

PASTA_GRAFICOS.mkdir(
    parents=True,
    exist_ok=True
)

fig.savefig(
    PASTA_GRAFICOS / "frequencia_compra_clientes.png",
    dpi=300,
    bbox_inches="tight"
)

PASTA_RESULTADOS = BASE_DIR / "data" / "processed"

PASTA_RESULTADOS.mkdir(
    parents=True,
    exist_ok=True
)

frequencia_compras.to_csv(
    PASTA_RESULTADOS / "frequencia_compra_clientes.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\n=== ARQUIVOS EXPORTADOS ===")
print("Gráfico:", PASTA_GRAFICOS / "frequencia_compra_clientes.png")
print("Tabela:", PASTA_RESULTADOS / "frequencia_compra_clientes.csv")

plt.show()
