import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_NAME = os.getenv("DB_NAME")
    DB_USER = os.getenv("DB_USER")
    DB_PASS = os.getenv("DB_PASS")
    DB_PORT = os.getenv("DB_PORT", "5432")

    @staticmethod
    def validar_config():
        if not all([Config.DB_NAME, Config.DB_USER, Config.DB_PASS]):
            raise ValueError("Faltan variables de entorno en el archivo .env")