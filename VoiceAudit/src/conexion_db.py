import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

class ConexionDB:
    _instancia = None
    @classmethod
    def get_conexion(cls):
        if cls._instancia is None:
            cls._instancia = psycopg2.connect(
                host=os.getenv("DB_HOST"),
                database=os.getenv("DB_NAME"),
                user=os.getenv("DB_USER"),
                password=os.getenv("DB_PASS"),
                port=os.getenv("DB_PORT")
            )
        return cls._instancia