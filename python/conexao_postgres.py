
from pathlib import Path
import os

import psycopg2
from dotenv import load_dotenv


# ==========================================
# 1. LOCALIZAR A RAIZ DO PROJETO
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

# Carregar as configurações do arquivo .env
load_dotenv(BASE_DIR / ".env")


# ==========================================
# 2. CONFIGURAR A CONEXÃO
# ==========================================

def conectar_postgres():

    conexao = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        connect_timeout=10
    )

    return conexao


# ==========================================
# 3. TESTAR A CONEXÃO
# ==========================================

def testar_conexao():

    print("=== TESTE DE CONEXÃO POSTGRESQL ===")

    try:
        with conectar_postgres() as conexao:

            with conexao.cursor() as cursor:

                cursor.execute("""
                    SELECT
                        current_database(),
                        current_user,
                        version();
                """)

                resultado = cursor.fetchone()

                print("Conexão realizada com sucesso!")
                print("Banco:", resultado[0])
                print("Usuário:", resultado[1])
                print("Versão:", resultado[2])

    except psycopg2.Error as erro:

        print("Erro ao conectar ao PostgreSQL.")
        print("Detalhes:", erro)


# ==========================================
# 4. EXECUÇÃO PRINCIPAL
# ==========================================

if __name__ == "__main__":
    testar_conexao()
