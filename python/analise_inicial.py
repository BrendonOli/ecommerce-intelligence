# Objetivo:
""" 
- Quantas Linhas e Colunas existem em cada tabela?
- Quais são os nomes das colunas?
- Quais tipos de dados encontramos?
- Existem valores ausentes?
- Existem registros duplicados? """


from pathlib import Path 
import pandas as pd 

# Localizar a pasta dos dados

BASE_DIR = Path(__file__).resolve().parent.parent 
DATA_DIR = BASE_DIR/"data"/"raw"

# Encontrar os arquivos CSV

arquivos = sorted(DATA_DIR.glob("*.csv"))

print("=== ANÁLISE INICIAL - OLIST ===")

if not arquivos:
  raise FileNotFoundError(
    f"Nenhum CSV encontrado em {DATA_DIR}"
  )

# Analisar cada arquivo

for arquivo in arquivos:
  print(f"\n{'=' * 60}")
  print(f"ARQUIVO: {arquivo.name}")

  df = pd.read_csv(arquivo)

  print(f"Linhas: {df.shape[0]}")
  print(f"Colunas: {df.shape[1]}")

  print("\nNomes das Colunas: ")
  print(df.columns.tolist())

  print("\nTipos de dados:")
  print(df.dtypes)

  print("\nValores ausentes por coluna:")
  print(df.isnull().sum())

  print("\nLinhas totalmente duplicadas:")
  print(df.duplicated().sum())


print("\n=== ANÁLISE FINALIZADA ===")



# Conclusão:

""" 
- Geolocalização - 261.831 linhas duplicadas
  . A tabela possui 1.000.163 registros, dos quais aproximadamente 26,2% são duplicatas exatas além da primeira ocorrência.

- Avaliaçções - muitos comentários ausentes
 . 88,3% dos títulos e 58,7% dos textos das avaliações estão vazios. Isso não significa necessariamente um erro: Clientes podem avaliar sem escrever comentários.

- Pedidos - datas de entregue ausentes
  . 2965 pedidos não possuem data de entrega ao cliente. Precisamos verificar se foram cancelados, ainda não entregues ou apresentam inconsistências.

- Foram encontrado 610 produtos sem categoria e dois sem informações de peso e dimensões. Dado que pode afetar análises comerciais e logísticas. 
"""