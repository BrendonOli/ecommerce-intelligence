
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter


# ==========================================================
# 1. CONFIGURAÇÃO E CARREGAMENTO DOS DADOS
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "raw"

pedidos = pd.read_csv(
    DATA_DIR / "olist_orders_dataset.csv"
)

itens = pd.read_csv(
    DATA_DIR / "olist_order_items_dataset.csv"
)

print("\n=== DADOS CARREGADOS ===")
print("Pedidos:", len(pedidos))
print("Itens:", len(itens))


# ==========================================================
# 2. JUNÇÃO DAS TABELAS
# ==========================================================

vendas = pd.merge(
    itens,
    pedidos[
        [
            "order_id",
            "order_purchase_timestamp",
            "order_status"
        ]
    ],
    on="order_id",
    how="left",
    validate="many_to_one"
)

print("\n=== JUNÇÃO DAS TABELAS ===")

print("Registros após merge:", len(vendas))

print(
    "Pedidos sem correspondência:",
    vendas["order_status"].isna().sum()
)

# Validar se a junção preservou todos os itens
assert len(vendas) == len(itens), (
    "Erro: quantidade de itens alterada após o merge."
)


# ==========================================================
# 3. FILTRAGEM E INDICADORES COMERCIAIS
# ==========================================================

vendas_entregues = vendas[
    vendas["order_status"] == "delivered"
].copy()

print("\n=== PEDIDOS ENTREGUES ===")

print("Itens:", len(vendas_entregues))

print(
    "Pedidos únicos:",
    vendas_entregues["order_id"].nunique()
)

valor_produtos = vendas_entregues["price"].sum()

quantidade_pedidos = (
    vendas_entregues["order_id"].nunique()
)

ticket_medio = (
    valor_produtos / quantidade_pedidos
    if quantidade_pedidos > 0 else float("nan")
)

print("\n=== INDICADORES COMERCIAIS ===")

print(
    f"Valor dos produtos: R$ {valor_produtos:,.2f}"
)

print(
    f"Quantidade de pedidos: {quantidade_pedidos}"
)

print(
    f"Ticket médio: R$ {ticket_medio:,.2f}"
)


# ==========================================================
# 4. TRATAMENTO DAS DATAS E EVOLUÇÃO MENSAL
# ==========================================================

vendas_entregues["data_compra"] = pd.to_datetime(
    vendas_entregues["order_purchase_timestamp"],
    errors="coerce"
)

vendas_entregues["ano_mes"] = (
    vendas_entregues["data_compra"]
    .dt.to_period("M")
)

print("\n=== PERÍODO DOS DADOS ===")

print(
    "Primeira compra:",
    vendas_entregues["data_compra"].min()
)

print(
    "Última compra:",
    vendas_entregues["data_compra"].max()
)

# Agrupar as vendas por mês
vendas_mensais = (
    vendas_entregues
    .dropna(subset=["ano_mes"])
    .groupby("ano_mes")
    .agg(
        valor_produtos=("price", "sum"),
        quantidade_pedidos=("order_id", "nunique")
    )
    .reset_index()
    .sort_values("ano_mes")
)

# Calcular ticket médio mensal
vendas_mensais["ticket_medio"] = (
    vendas_mensais["valor_produtos"]
    / vendas_mensais["quantidade_pedidos"]
)

print("\n=== EVOLUÇÃO MENSAL ===")

print(
    vendas_mensais.round({
        "valor_produtos": 2,
        "ticket_medio": 2
    }).to_string(index=False)
)


# ==========================================================
# 5. CRESCIMENTO MENSAL E DECOMPOSIÇÃO DO CRESCIMENTO
# ==========================================================

# Selecionar período principal de análise
analise_mom = vendas_mensais[
    vendas_mensais["ano_mes"] >= pd.Period("2017-01")
].copy()

analise_mom = (
    analise_mom
    .sort_values("ano_mes")
    .reset_index(drop=True)
)

# Verificar continuidade dos meses
periodos_esperados = pd.period_range(
    start=analise_mom["ano_mes"].min(),
    end=analise_mom["ano_mes"].max(),
    freq="M"
)

assert analise_mom["ano_mes"].tolist() == list(
    periodos_esperados
), "Existem meses ausentes na série temporal."

# Crescimento do valor dos produtos
analise_mom["crescimento_mom"] = (
    analise_mom["valor_produtos"]
    .pct_change(fill_method=None)
    .mul(100)
)

# Crescimento da quantidade de pedidos
analise_mom["crescimento_pedidos"] = (
    analise_mom["quantidade_pedidos"]
    .pct_change(fill_method=None)
    .mul(100)
)

# Crescimento do ticket médio
analise_mom["crescimento_ticket"] = (
    analise_mom["ticket_medio"]
    .pct_change(fill_method=None)
    .mul(100)
)

print("\n=== ANÁLISE DOS COMPONENTES ===")

colunas_analise = [
    "ano_mes",
    "valor_produtos",
    "quantidade_pedidos",
    "ticket_medio",
    "crescimento_mom",
    "crescimento_pedidos",
    "crescimento_ticket"
]

resultado = analise_mom[colunas_analise].copy()

# Arredondar apenas para apresentação
resultado = resultado.round({
    "valor_produtos": 2,
    "ticket_medio": 2,
    "crescimento_mom": 2,
    "crescimento_pedidos": 2,
    "crescimento_ticket": 2
})

print(resultado.to_string(index=False))


# ==========================================================
# 6. VISUALIZAÇÃO DA EVOLUÇÃO MENSAL
# ==========================================================

grafico = analise_mom.copy()

grafico["mes"] = grafico["ano_mes"].astype(str)

fig, ax = plt.subplots(figsize=(14, 6))

ax.plot(
    grafico["mes"],
    grafico["valor_produtos"],
    marker="o",
    linewidth=2.5,
    markersize=6,
    color="#2563EB"
)

ax.set_title(
    "Evolução Mensal do Valor dos Produtos - Olist",
    fontsize=16,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Mês da compra")
ax.set_ylabel("Valor dos produtos (R$)")


# Formatação do eixo Y em milhares ou milhões
def formatar_moeda(valor, pos):
    if abs(valor) >= 1_000_000:
        return f"R$ {valor / 1_000_000:.1f} mi"
    else:
        return f"R$ {valor / 1_000:.0f} mil"


ax.yaxis.set_major_formatter(
    FuncFormatter(formatar_moeda)
)


ax.tick_params(axis="x", rotation=45)

ax.grid(
    axis="y",
    linestyle="--",
    alpha=0.3
)

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

plt.tight_layout()


# ==========================================================
# 7. EXPORTAÇÃO DO GRÁFICO E DOS RESULTADOS
# ==========================================================

PASTA_GRAFICOS = (
    BASE_DIR / "documentation" / "graficos"
)

PASTA_GRAFICOS.mkdir(
    parents=True,
    exist_ok=True
)

# Salvar gráfico em alta resolução
fig.savefig(
    PASTA_GRAFICOS / "evolucao_mensal_vendas.png",
    dpi=300,
    bbox_inches="tight"
)

# Salvar tabela analítica para documentação
PASTA_RESULTADOS = (
    BASE_DIR / "data" / "processed"
)

PASTA_RESULTADOS.mkdir(
    parents=True,
    exist_ok=True
)

resultado.to_csv(
    PASTA_RESULTADOS / "analise_mensal_vendas.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\n=== ARQUIVOS EXPORTADOS ===")

print("Gráfico salvo em:", PASTA_GRAFICOS)
print("Tabela salva em:", PASTA_RESULTADOS)

print("\n=== ANÁLISE FINALIZADA ===")

plt.show()
