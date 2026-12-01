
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

print("\n=== DADOS CARREGADOS ===")
print("Pedidos:", len(pedidos))
print("Clientes:", len(clientes))


# ==========================================================
# 2. RELACIONAMENTO COM OS CLIENTES
# ==========================================================

pedidos_clientes = pedidos.merge(
    clientes[
        ["customer_id", "customer_state"]
    ],
    on="customer_id",
    how="left",
    validate="many_to_one"
)

print("\n=== VALIDAÇÃO DA JUNÇÃO ===")
print("Registros:", len(pedidos_clientes))
print(
    "Pedidos sem estado:",
    pedidos_clientes["customer_state"].isna().sum()
)

assert len(pedidos_clientes) == len(pedidos)


# ==========================================================
# 3. TRATAMENTO DAS DATAS
# ==========================================================

colunas_datas = [
    "order_purchase_timestamp",
    "order_delivered_customer_date",
    "order_estimated_delivery_date"
]

for coluna in colunas_datas:
    pedidos_clientes[coluna] = pd.to_datetime(
        pedidos_clientes[coluna],
        errors="coerce"
    )


# ==========================================================
# 4. FILTRAGEM DAS ENTREGAS VÁLIDAS
# ==========================================================

entregas = pedidos_clientes[
    (pedidos_clientes["order_status"] == "delivered")
    & pedidos_clientes["order_purchase_timestamp"].notna()
    & pedidos_clientes["order_delivered_customer_date"].notna()
    & pedidos_clientes["order_estimated_delivery_date"].notna()
].copy()

# Tempo de entrega em dias
entregas["tempo_entrega_dias"] = (
    (
        entregas["order_delivered_customer_date"]
        - entregas["order_purchase_timestamp"]
    ).dt.total_seconds()
    / 86400
)

# Considerar atraso por data de calendário
entregas["atrasado"] = (
    entregas["order_delivered_customer_date"].dt.normalize()
    >
    entregas["order_estimated_delivery_date"].dt.normalize()
)

# Excluir durações negativas, caso existam
duracoes_negativas = (
    entregas["tempo_entrega_dias"] < 0
).sum()

print("\n=== VALIDAÇÃO DAS ENTREGAS ===")

print("Entregas com datas válidas:", len(entregas))
print("Durações negativas:", duracoes_negativas)

entregas = entregas[
    entregas["tempo_entrega_dias"] >= 0
].copy()

print("Entregas após validação:", len(entregas))

print(
    "Entregas atrasadas:",
    entregas["atrasado"].sum()
)

print(
    "Taxa de atraso:",
    f"{entregas['atrasado'].mean() * 100:.2f}%"
)

print(
    "Tempo médio de entrega:",
    f"{entregas['tempo_entrega_dias'].mean():.2f} dias"
)


# ==========================================================
# 5. INDICADORES LOGÍSTICOS POR ESTADO
# ==========================================================

logistica_estados = (
    entregas
    .groupby("customer_state")
    .agg(
        total_entregas=("order_id", "nunique"),
        entregas_atrasadas=("atrasado", "sum"),
        tempo_medio_dias=("tempo_entrega_dias", "mean")
    )
    .reset_index()
)

# Calcular taxa de atraso por estado
logistica_estados["taxa_atraso_pct"] = (
    logistica_estados["entregas_atrasadas"]
    / logistica_estados["total_entregas"]
    * 100
)

# Ordenar pela maior taxa de atraso
ranking_atrasos = (
    logistica_estados
    .sort_values(
        "taxa_atraso_pct",
        ascending=False
    )
)

print("\n=== TOP 10 ESTADOS POR TAXA DE ATRASO ===")

print(
    ranking_atrasos.head(10).round({
        "tempo_medio_dias": 2,
        "taxa_atraso_pct": 2
    }).to_string(index=False)
)


# ==========================================================
# 6. ESTADOS COM MAIOR TEMPO MÉDIO DE ENTREGA
# ==========================================================

ranking_tempo = (
    logistica_estados
    .sort_values(
        "tempo_medio_dias",
        ascending=False
    )
)

print("\n=== TOP 10 ESTADOS POR TEMPO MÉDIO ===")

print(
    ranking_tempo.head(10).round({
        "tempo_medio_dias": 2,
        "taxa_atraso_pct": 2
    }).to_string(index=False)
)


# ==========================================================
# 7. VALIDAÇÃO DOS TOTAIS
# ==========================================================

print("\n=== VALIDAÇÃO DOS INDICADORES ===")

print(
    "Total de entregas por estado:",
    logistica_estados["total_entregas"].sum()
)

print(
    "Total de atrasos por estado:",
    logistica_estados["entregas_atrasadas"].sum()
)

assert (
    logistica_estados["total_entregas"].sum()
    == len(entregas)
), "Erro na soma das entregas por estado."

assert (
    logistica_estados["entregas_atrasadas"].sum()
    == entregas["atrasado"].sum()
), "Erro na soma dos atrasos por estado."

print("Validações concluídas com sucesso!")




# ==========================================================
# 8. GRÁFICO DE TAXA DE ATRASO POR ESTADO
# ==========================================================

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

# Filtrar estados com pelo menos 300 entregas
estados_elegiveis = logistica_estados[
    logistica_estados["total_entregas"] >= 300
].copy()

# Selecionar as 10 maiores taxas de atraso
top10_atrasos = (
    estados_elegiveis
    .sort_values("taxa_atraso_pct", ascending=False)
    .head(10)
    .sort_values("taxa_atraso_pct")
)

fig, ax = plt.subplots(figsize=(12, 7))

barras = ax.barh(
    top10_atrasos["customer_state"],
    top10_atrasos["taxa_atraso_pct"],
    color="#2563EB"
)

ax.set_title(
    "Top 10 Estados por Taxa de Atraso - Olist",
    fontsize=15,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Taxa de atraso (%)")
ax.set_ylabel("Estado do cliente")

# Formatar eixo X com porcentagem
ax.xaxis.set_major_formatter(
    FuncFormatter(
        lambda valor, pos: f"{valor:.0f}%"
    )
)

# Adicionar o percentual ao final das barras
for barra in barras:
    largura = barra.get_width()

    ax.annotate(
        f"{largura:.2f}%".replace(".", ","),
        xy=(
            largura,
            barra.get_y() + barra.get_height() / 2
        ),
        xytext=(5, 0),
        textcoords="offset points",
        va="center",
        fontsize=10
    )

# Linha de referência: taxa geral de atraso
taxa_geral = entregas["atrasado"].mean() * 100

ax.axvline(
    taxa_geral,
    color="#DC2626",
    linestyle="--",
    linewidth=2,
    label=f"Média geral: {taxa_geral:.2f}%"
)

ax.legend()

ax.set_xlim(
    0,
    top10_atrasos["taxa_atraso_pct"].max() * 1.15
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
# 9. EXPORTAÇÃO DOS RESULTADOS
# ==========================================================

PASTA_GRAFICOS = (
    BASE_DIR / "documentation" / "graficos"
)

PASTA_GRAFICOS.mkdir(
    parents=True,
    exist_ok=True
)

fig.savefig(
    PASTA_GRAFICOS / "taxa_atraso_estados.png",
    dpi=300,
    bbox_inches="tight"
)

PASTA_RESULTADOS = BASE_DIR / "data" / "processed"

PASTA_RESULTADOS.mkdir(
    parents=True,
    exist_ok=True
)

logistica_estados.to_csv(
    PASTA_RESULTADOS / "indicadores_logisticos_estados.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\n=== ARQUIVOS EXPORTADOS ===")
print("Gráfico:", PASTA_GRAFICOS / "taxa_atraso_estados.png")
print(
    "Tabela:",
    PASTA_RESULTADOS / "indicadores_logisticos_estados.csv"
)

plt.show()
