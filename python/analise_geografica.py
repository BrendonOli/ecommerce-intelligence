
from pathlib import Path
import pandas as pd

# ==========================================================
# 1. CONFIGURAÇÃO E CARREGAMENTO
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "raw"

pedidos = pd.read_csv(
    DATA_DIR / "olist_orders_dataset.csv"
)

clientes = pd.read_csv(
    DATA_DIR / "olist_customers_dataset.csv"
)

itens = pd.read_csv(
    DATA_DIR / "olist_order_items_dataset.csv"
)

print("\n=== DADOS CARREGADOS ===")

print("Pedidos:", len(pedidos))
print("Clientes:", len(clientes))
print("Itens:", len(itens))


# ==========================================================
# 2. RELACIONAR PEDIDOS E CLIENTES
# ==========================================================

pedidos_clientes = pedidos.merge(
    clientes[
        [
            "customer_id",
            "customer_state",
            "customer_city"
        ]
    ],
    on="customer_id",
    how="left",
    validate="many_to_one"
)

print("\n=== VALIDAÇÃO PEDIDOS E CLIENTES ===")

print("Registros:", len(pedidos_clientes))

print(
    "Pedidos sem estado:",
    pedidos_clientes["customer_state"].isna().sum()
)


# ==========================================================
# 3. RELACIONAR OS ITENS
# ==========================================================

vendas = itens.merge(
    pedidos_clientes[
        [
            "order_id",
            "order_status",
            "customer_state",
            "customer_city"
        ]
    ],
    on="order_id",
    how="left",
    validate="many_to_one"
)

# Considerar apenas pedidos entregues
vendas = vendas[
    vendas["order_status"] == "delivered"
].copy()

print("\n=== VALIDAÇÃO DAS VENDAS ===")

print("Itens entregues:", len(vendas))

print(
    "Pedidos únicos:",
    vendas["order_id"].nunique()
)

assert len(vendas) == 110197, (
    "Quantidade inesperada de itens entregues."
)


# ==========================================================
# 4. RANKING DOS ESTADOS
# ==========================================================

ranking_estados = (
    vendas
    .groupby("customer_state")
    .agg(
        valor_produtos=("price", "sum"),
        quantidade_pedidos=("order_id", "nunique"),
        quantidade_itens=("order_id", "size")
    )
    .sort_values(
        "valor_produtos",
        ascending=False
    )
    .reset_index()
)

ranking_estados["ticket_medio"] = (
    ranking_estados["valor_produtos"]
    / ranking_estados["quantidade_pedidos"]
)

ranking_estados["participacao_pct"] = (
    ranking_estados["valor_produtos"]
    / vendas["price"].sum()
    * 100
)

print("\n=== TOP 10 ESTADOS ===")

print(
    ranking_estados.head(10).round({
        "valor_produtos": 2,
        "ticket_medio": 2,
        "participacao_pct": 2
    }).to_string(index=False)
)


# ==========================================================
# 5. VALIDAÇÃO DOS TOTAIS
# ==========================================================

valor_total = vendas["price"].sum()

valor_por_estado = ranking_estados[
    "valor_produtos"
].sum()

print("\n=== CONFERÊNCIA DOS VALORES ===")

print(f"Valor total: R$ {valor_total:,.2f}")

print(
    f"Soma por estado: R$ {valor_por_estado:,.2f}"
)

print(
    "Diferença:",
    round(valor_total - valor_por_estado, 2)
)



# ==========================================================
# 6. GRÁFICO TOP 10 ESTADOS
# ==========================================================

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

top10_estados = (
    ranking_estados
    .head(10)
    .sort_values("valor_produtos")
    .copy()
)

fig, ax = plt.subplots(figsize=(12, 7))

ax.barh(
    top10_estados["customer_state"],
    top10_estados["valor_produtos"],
    color="#2563EB"
)

ax.set_title(
    "Top 10 Estados por Valor dos Produtos - Olist",
    fontsize=15,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Valor dos produtos (R$)")
ax.set_ylabel("Estado do cliente")


# Formatação automática: milhares ou milhões

def formatar_moeda(valor, pos):
    if valor == 0:
        return "R$ 0"
    elif abs(valor) >= 1_000_000:
        return f"R$ {valor / 1_000_000:.1f} mi"
    else:
        return f"R$ {valor / 1_000:.0f} mil"



ax.xaxis.set_major_formatter(
    FuncFormatter(formatar_moeda)
)

ax.grid(
    axis="x",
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
    PASTA_GRAFICOS / "top10_estados.png",
    dpi=300,
    bbox_inches="tight"
)

PASTA_RESULTADOS = BASE_DIR / "data" / "processed"

PASTA_RESULTADOS.mkdir(
    parents=True,
    exist_ok=True
)

ranking_estados.to_csv(
    PASTA_RESULTADOS / "ranking_estados.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\n=== ARQUIVOS EXPORTADOS ===")
print("Gráfico:", PASTA_GRAFICOS / "top10_estados.png")
print("Tabela:", PASTA_RESULTADOS / "ranking_estados.csv")

plt.show()
