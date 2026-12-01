# Objetivo:

""" 
- Válida a quantidade de CSVs está correta.
- Válida se os nomes, colunas e conteúdos estão corretos.
"""


from pathlib import Path

# Localiza a pasta principal do projeto

BASE_DIR = Path(__file__).resolve().parent.parent 

# Define onde estão os arquivos originais

DATA_DIR = BASE_DIR/"data"/"raw"

#Encontra todos os arquivos csv

arquivos = sorted(DATA_DIR.glob("*.csv"))

print("=== E-COMMERCE INTELIGENCE ===")

print(f"Arquivos CSV encontrados: {len(arquivos)}")

for arquivo in arquivos:
  print(f" - {arquivo.name}")

if len(arquivos) == 9:
  print("\nQuantidade esperada de arquivos encontrada")
else:
  print("\nAtenção: confira os arquivos da pasta raw.")