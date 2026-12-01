""" Na análise inicial foi indentificado 2965 pedidos que não possuem data de
entrega ao cliente. Vamos Verificar neste arquivo se foram cancelados, ainda não
entregues ou apresentam inconsistências."""

# Objetivo:

"""
- Descobrir quais status de pedidos estão associados à ausência de datas de entregas
"""

from pathlib import Path 
import pandas as pd 

# Localizar o arquivo de pedidos
BASE_DIR = Path(__file__).resolve().parent.parent 

CAMINHO = (
  BASE_DIR/"data"/"raw"/"olist_orders_dataset.csv"
)

# Carregar os dados

df = pd.read_csv(CAMINHO)

print("=== ANÁLISE DE PEDIDOS ===")

# Quantidade de pedidos por status

print("\n PEDIDOS POR STATUS")

print(
  df["order_status"].value_counts()
)

# Percentual por status

print("\n PERCENTUAL POR STATUS")

print(
  df["order_status"].value_counts(
    normalize=True
  ).mul(100).round(2)
)

# Pedidos sem data de entrega

print("\n PEDIDOS SEM DATA DE ENTREGA")

sem_entrega = df[
  df["order_delivered_customer_date"].isna()
]

print(f"Total: {len(sem_entrega)}")

# Status dos pedidos sem entrega

print("\n STATUS DOS PEDIDOS SEM ENTREGA")

print(
  sem_entrega["order_status"].value_counts()
)

# Pedidos entregues sem data registrada

print("\n INCONSISTÊNCIAS POTENCIAIS")

inconsistencias = df[
  (df["order_status"] == "delivered") 
  & 
  (df["order_delivered_customer_date"].isna())
] 

print(
  "Pedidos com status delivered "
  "sem data de entrega:",
  len(inconsistencias)
)



# Conclusão

""" 
- Maioria das datas ausentes está associada a pedidos que não possuem status
de entrega concluída.
  . Não devemos tratar todos os valores ausentes como erro.

- 8 pedidos com status delivered e data ausente representam uma inconsistência potencial.
  . Violam a regra.
  . Sinalizar a inconsistência e excluir esses oito registros apenas dos cálculos que exigem uma data real de entrega. 

"""