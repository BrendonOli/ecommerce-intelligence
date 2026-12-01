
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "raw"

pedidos = pd.read_csv(
    DATA_DIR / "olist_orders_dataset.csv"
)

itens = pd.read_csv(
    DATA_DIR / "olist_order_items_dataset.csv"
)

produtos = pd.read_csv(
    DATA_DIR / "olist_products_dataset.csv"
)

categorias = pd.read_csv(
    DATA_DIR / "product_category_name_translation.csv"
)

print("\n=== DADOS CARREGADOS ===")

print("Pedidos:", len(pedidos))
print("Itens:", len(itens))
print("Produtos:", len(produtos))
print("Categorias traduzidas:", len(categorias))

# Relacionar itens com pedidos
vendas = itens.merge(
    pedidos[["order_id", "order_status"]],
    on="order_id",
    how="left",
    validate="many_to_one"
)

# Selecionar somente pedidos entregues
vendas = vendas[
    vendas["order_status"] == "delivered"
].copy()

# Adicionar informações dos produtos
vendas = vendas.merge(
    produtos[
        ["product_id", "product_category_name"]
    ],
    on="product_id",
    how="left",
    validate="many_to_one"
)

# Adicionar nomes traduzidos das categorias
vendas = vendas.merge(
    categorias,
    on="product_category_name",
    how="left",
    validate="many_to_one"
)

print("\n=== VALIDAÇÃO DAS JUNÇÕES ===")

print("Registros finais:", len(vendas))

print(
    "Produtos sem categoria:",
    vendas["product_category_name"].isna().sum()
)

print(
    "Registros sem tradução:",
    vendas[
        "product_category_name_english"
    ].isna().sum()
)

assert len(vendas) == 110197, (
    "A quantidade de itens entregues mudou."
)


# Preservar categorias sem tradução
vendas["categoria_analise"] = (
    vendas["product_category_name_english"]
    .fillna(
        vendas["product_category_name"]
    )
    .fillna("sem_categoria")
)

ranking_categorias = (
    vendas
    .groupby("categoria_analise")
    .agg(
        valor_produtos=("price", "sum"),
        quantidade_itens=("order_id", "size"),
        quantidade_pedidos=("order_id", "nunique")
    )
    .sort_values(
        "valor_produtos",
        ascending=False
    )
    .reset_index()
)

ranking_categorias["participacao_pct"] = (
    ranking_categorias["valor_produtos"]
    / vendas["price"].sum()
    * 100
)

print("\n=== TOP 10 CATEGORIAS ===")

print(
    ranking_categorias.head(10).round({
        "valor_produtos": 2,
        "participacao_pct": 2
    }).to_string(index=False)
)



# ==========================================================
# 5. ANÁLISE DO VALOR MÉDIO POR ITEM
# ==========================================================

ranking_categorias["valor_medio_item"] = (
    ranking_categorias["valor_produtos"]
    / ranking_categorias["quantidade_itens"]
)

print("\n=== VALOR MÉDIO POR ITEM - TOP 10 ===")

print(
    ranking_categorias[
        [
            "categoria_analise",
            "quantidade_itens",
            "valor_produtos",
            "valor_medio_item"
        ]
    ]
    .head(10)
    .round({
        "valor_produtos": 2,
        "valor_medio_item": 2
    })
    .to_string(index=False)
)



# ==========================================================
# 6. GRÁFICO DAS 10 PRINCIPAIS CATEGORIAS
# ==========================================================

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

# Selecionar as 10 categorias com maior valor
top10 = ranking_categorias.head(10).copy()

# Inverter a ordem para apresentar a maior no topo
top10 = top10.sort_values("valor_produtos")

fig, ax = plt.subplots(figsize=(12, 7))

ax.barh(
    top10["categoria_analise"],
    top10["valor_produtos"],
    color="#2563EB"
)

ax.set_title(
    "Top 10 Categorias por Valor dos Produtos - Olist",
    fontsize=15,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Valor dos produtos (R$)")
ax.set_ylabel("Categoria")


# Formatar valores em milhares ou milhões
def formatar_moeda(valor, pos):
    if abs(valor) >= 1_000_000:
        return f"R$ {valor / 1_000_000:.1f} mi"
    else:
        return f"R$ {valor / 1_000:.0f} mil"


ax.xaxis.set_major_formatter(
    FuncFormatter(formatar_moeda)
)

ax.grid(axis="x", linestyle="--", alpha=0.25)
ax.set_axisbelow(True)

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

plt.tight_layout()

# Salvar gráfico
PASTA_GRAFICOS = (
    BASE_DIR / "documentation" / "graficos"
)

PASTA_GRAFICOS.mkdir(
    parents=True,
    exist_ok=True
)

fig.savefig(
    PASTA_GRAFICOS / "top10_categorias.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()
