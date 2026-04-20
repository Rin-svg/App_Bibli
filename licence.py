import tkinter as tk
from tkinter import messagebox
from datetime import datetime, timedelta
from database import creer_connexion
import ctypes
from utils import ressource_path, get_machine_id, generer_cle_depuis_id


def verifier_validite():
    conn = creer_connexion()
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT date_debut, date_fin, cle_activee FROM licence")
        info = cursor.fetchone()

        if not info:
            print("Periode d'essai")
            query = "INSERT INTO licence(date_debut, cle_activee) VALUES (%s, %s)"
            cursor.execute(query, (datetime.now(), 0))
            conn.commit()
            return True

        date_debut, date_fin, est_active = info

        if est_active == 1:
            return True  # Licence illimitée

        if date_debut:
            # Calcul du temps restant (Ici réglé sur 1 minute pour tes tests)
            temps_ecoule = datetime.now() - date_debut
            if temps_ecoule > timedelta(minutes=1):
                print("Temps d'essai depasse.")
                return False  # Temps expiré
        return True
    except Exception as e:
        print(f"Erreur lors de la verification : {e}")
        return False
    finally:
        cursor.close()
        conn.close()


class FenetreLicence:
    def __init__(self, root):
        self.root = root
        self.root.title("Activation du Logiciel")
        root.iconbitmap(ressource_path("logo.ico"))
        myappid = 'monentreprise.monapp.version.1'
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
        self.root.geometry("450x400")  # Légèrement agrandi pour l'ID
        self.root.configure(bg="#2C3E50")

        tk.Label(self.root, text="VOTRE ESSAI A EXPIRÉ", font=("Arial", 14, "bold"),
                 bg="#2C3E50", fg="#E74C3C").pack(pady=15)

        # --- NOUVEAU : Affichage de l'ID Machine ---
        self.id_pc = get_machine_id()
        tk.Label(self.root, text="Veuillez transmettre cet ID à l'administrateur :",
                 bg="#2C3E50", fg="#BDC3C7", font=("Arial", 9)).pack()

        # Champ ID en lecture seule pour que l'utilisateur puisse le copier
        self.ent_id = tk.Entry(self.root, width=40, font=("Courier", 10), justify="center")
        self.ent_id.insert(0, self.id_pc)
        self.ent_id.config(state="readonly")
        self.ent_id.pack(pady=5)

        tk.Label(self.root, text="Entrez votre clé d'activation :", bg="#2C3E50", fg="white").pack(pady=10)
        self.ent_cle = tk.Entry(self.root, width=30, font=("Courier", 12), justify="center")
        self.ent_cle.pack(pady=5)

        tk.Button(self.root, text="ACTIVER LE LOGICIEL", bg="#27AE60", fg="white",
                  font=("Arial", 10, "bold"), padx=20,
                  command=self.activer).pack(pady=25)

    def activer(self):
        # --- NOUVEAU : Comparaison avec la clé dynamique ---
        cle_saisie = self.ent_cle.get().strip()
        cle_attendue = generer_cle_depuis_id(self.id_pc)

        if cle_saisie == cle_attendue:
            try:
                conn = creer_connexion()
                cursor = conn.cursor()
                cursor.execute("UPDATE licence SET cle_activee = TRUE")
                conn.commit()
                conn.close()
                messagebox.showinfo("Succès", "Logiciel activé définitivement !")
                self.root.destroy()
            except Exception as e:
                messagebox.showerror("Erreur", f"Erreur base de données : {e}")
        else:
            messagebox.showerror("Erreur", "Clé invalide pour cette machine.")
