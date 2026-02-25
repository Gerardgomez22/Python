import json
import datetime
from src.conexion_db import ConexionDB

class AuthDAO:
    def __init__(self):
        self.conn = ConexionDB.get_conexion()

    def registrar_usuario(self, username, phrase, log_data):
        cursor = self.conn.cursor()
        cursor.execute("INSERT INTO usuarios_voz (username, passphrase) VALUES (%s, %s) RETURNING id", (username, phrase))
        uid = cursor.fetchone()[0]
        cursor.execute("INSERT INTO log_accesos_voz (usuario_id, resultado_json) VALUES (%s, %s)", (uid, json.dumps(log_data)))
        self.conn.commit()

    def intentar_login(self, username, frase, datos):
        cursor = self.conn.cursor()
        cursor.execute("SELECT id, passphrase, intentos_fallidos, bloqueado_hasta FROM usuarios_voz WHERE username = %s", (username,))
        user = cursor.fetchone()
        if not user: return "Usuario no encontrado"
        uid, pw, fallos, bloqueo = user
        if bloqueo and bloqueo > datetime.datetime.now(): return f"Bloqueado hasta {bloqueo}" 
        
        if frase == pw:
            cursor.execute("UPDATE usuarios_voz SET intentos_fallidos = 0, bloqueado_hasta = NULL WHERE id = %s", (uid,))
            log = {"status": "OK", "confianza": datos['confianza'], "latencia": datos['latencia']}
            cursor.execute("INSERT INTO log_accesos_voz (usuario_id, resultado_json) VALUES (%s, %s)", (uid, json.dumps(log)))
            self.conn.commit()
            return "Acceso Concedido"
        else:
            n_fallos = fallos + 1
            if n_fallos >= 3:
                bloqueo_ts = datetime.datetime.now() + datetime.timedelta(minutes=5)
                cursor.execute("UPDATE usuarios_voz SET intentos_fallidos = %s, bloqueado_hasta = %s WHERE id = %s", (n_fallos, bloqueo_ts, uid))
            else:
                cursor.execute("UPDATE usuarios_voz SET intentos_fallidos = %s WHERE id = %s", (n_fallos, uid))
            log = {"status": "FAIL", "frase_intentada": frase, "intentos_restantes": 3 - n_fallos} 
            cursor.execute("INSERT INTO log_accesos_voz (usuario_id, resultado_json) VALUES (%s, %s)", (uid, json.dumps(log)))
            self.conn.commit()
            return "Frase Incorrecta"

    def obtener_auditoria(self):
        query = "SELECT u.username, l.resultado_json FROM log_accesos_voz l JOIN usuarios_voz u ON l.usuario_id = u.id WHERE l.resultado_json->>'status' = 'FAIL' OR (l.resultado_json->>'confianza')::float < 0.6"
        cur = self.conn.cursor()
        cur.execute(query)
        return cur.fetchall()