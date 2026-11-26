
import os
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()


def obter_banco():
    uri = os.getenv("MONGO_URI")
    nome_banco = os.getenv("MONGO_DB")

    if not uri or not nome_banco:
        raise ValueError("Configure MONGO_URI e MONGO_DB no arquivo .env")

    cliente = MongoClient(
        uri,
        serverSelectionTimeoutMS=5000
    )

    return cliente[nome_banco]


if __name__ == "__main__":
    try:
        banco = obter_banco()
        banco.client.admin.command("ping")
        print("Conexão com MongoDB realizada com sucesso!")

    except Exception as erro:
        print("Erro ao conectar ao MongoDB:", erro)
