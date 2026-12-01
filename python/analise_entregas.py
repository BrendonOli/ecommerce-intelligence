# Objetivo

"""
- Responder uma das perguntas centrais do projeto:
  . Quantos pedidos chegaram depois do prazo prometido ao cliente?

- Total de entregas com datas válidas
- Quantidade de entregas atrasadas
- percentual de atrasos
- Prazo médio entre compra e entrega
- Quantidade de prazos negativos

"""

from pathlib import Path
import pandas as pd 

BASE_DIR = Path(__file__).resolve().parent.parent

CAMINHO = (
  BASE_DIR/"data"/"raw"/"olist_orders_dataset.csv"
)

df = pd.read_csv(CAMINHO)

# Converter colunas para datetime

colunas_datas = [
  "order_purchase_timestamp",
  "order_delivered_customer_date",
  "order_estimated_delivery_date"
]

for coluna in colunas_datas:
  df[coluna] = pd.to_datetime(
    df[coluna],
    errors="coerce"
  )

# Selecionar entregas concluídas com data válida

entregues = df[
  (df["order_status"] == "delivered")
  & (df["order_delivered_customer_date"].notna())
  & (df["order_estimated_delivery_date"].notna())
].copy()


# Calcular dias entre compra e entrega

entregues["prazo_entrega_dias"] = (
    entregues["order_delivered_customer_date"]
    - entregues["order_purchase_timestamp"]
).dt.total_seconds() / 86400


# Identificar atrasos por dia do calendário
entregues["atrasado"] = (
    entregues["order_delivered_customer_date"].dt.normalize()
    > entregues["order_estimated_delivery_date"].dt.normalize()
)

# Resultados
print("=== ANÁLISE LOGÍSTICA ===")

print("\nPedidos entregues com datas válidas:")
print(len(entregues))

print("\nPedidos atrasados:")
print(entregues["atrasado"].sum())

print("\nTaxa de atraso (%):")
print(round(entregues["atrasado"].mean() * 100, 2))

print("\nPrazo médio de entrega (dias):")
print(round(entregues["prazo_entrega_dias"].mean(), 2))

print("\nPedidos com prazo negativo:")
print((entregues["prazo_entrega_dias"] < 0).sum())




# Conclusão

"""
- Na base histórica analisada, 93,23% dos pedidos entregues com datas válidas chegaram até a data prevista. O prazo médio entre compra e entrega foi de 12,56 dias. Entretanto, 6534 pedidos ultrapassaram o prazo estimado, representando uma taxa de atraso de 6,77%.

Obs: Essa é uma conclusão descritiva, não uma avaliação definitiva de desempenho. Para saber se 6,77% é também não sabemos ainda quais regiões, vendedores ou categorias estão associados aos atrasos. Essas serão nossas próximas investigações.

"""