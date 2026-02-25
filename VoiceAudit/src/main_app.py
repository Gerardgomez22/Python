import tkinter as tk
from tkinter import messagebox, scrolledtext
from src.voice_service import VoiceService
from src.auth_dao import AuthDAO

class App:
    def __init__(self, root):
        self.root = root
        self.root.title("VoiceAudit Login")
        self.service = VoiceService()
        self.dao = AuthDAO()
        
        tk.Label(root, text="Nombre de Usuario:").pack(pady=5)
        self.ent_user = tk.Entry(root)
        self.ent_user.pack(pady=5)

        tk.Button(root, text="Registrar Usuario", command=self.reg, bg="#d1e7ff").pack(pady=10)
        tk.Button(root, text="Acceder con Voz", command=self.log, bg="#d1ffd1").pack(pady=10)
        tk.Button(root, text="Panel de Auditoría", command=self.audit, bg="#ffd1d1").pack(pady=10)

        self.txt = scrolledtext.ScrolledText(root, width=50, height=15)
        self.txt.pack(pady=10)

    def reg(self):
        u = self.ent_user.get()
        if not u: return
        messagebox.showinfo("Micro", "Di tu frase secreta...")
        d = self.service.escuchar()
        if d:
            log = {"status": "OK", "confianza": d['confianza'], "latencia": d['latencia']}
            self.dao.registrar_usuario(u, d['texto'], log)
            messagebox.showinfo("Éxito", f"Frase registrada: {d['texto']}")

    def log(self):
        u = self.ent_user.get()
        messagebox.showinfo("Micro", "Di tu frase de acceso...")
        d = self.service.escuchar()
        if d:
            res = self.dao.intentar_login(u, d['texto'], d)
            messagebox.showinfo("Resultado", res)

    def audit(self):
        self.txt.delete(1.0, tk.END)
        registros = self.dao.obtener_auditoria()
        for r in registros:
            self.txt.insert(tk.END, f"Usuario: {r[0]} | Info: {r[1]}\n{'-'*30}\n")

if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()