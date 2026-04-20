import tkinter as tk
from tkinter import messagebox, simpledialog
from database import creer_connexion, recuperer_utilisateurs
import ctypes
from utils import ressource_path

class LoginApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sessions - Groupe7 Library")
        self.root.geometry("1000x700")
        self.root.configure(bg="#2c3e50")

        try:
            self.root.iconbitmap(ressource_path("logo.ico"))
            myappid = 'monentreprise.monapp.version.1'
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
        except:
            pass

        tk.Label(self.root, text="SÉLECTIONNEZ UNE SESSION", font=("Arial", 26, "bold"),
                 bg="#2c3e50", fg="white").pack(pady=50)

        self.container = tk.Frame(self.root, bg="#2c3e50")
        self.container.pack(expand=True)

        self.charger_sessions()

    def charger_sessions(self):
        """Affiche les utilisateurs existants sous forme de tuiles"""
        for widget in self.container.winfo_children():
            widget.destroy()

        # Récupère la liste (doit être une liste de dictionnaires)
        utilisateurs = recuperer_utilisateurs()

        col = 0
        if utilisateurs:
            for user in utilisateurs:
                self.creer_tuile(user, 0, col)
                col += 1

        self.creer_tuile_ajout(0, col)

    def creer_tuile(self, user, row, col):
        tuile = tk.Frame(self.container, bg="#34495e", padx=25, pady=25, cursor="hand2")
        tuile.grid(row=row, column=col, padx=20, pady=20)

        # Utilisation de user['identifiant'] car dictionary=True est utilisé
        initiale = user['identifiant'][0].upper()
        lbl_avatar = tk.Label(tuile, text=initiale, font=("Arial", 40, "bold"),
                              bg="#D4Af37", fg="#2c3e50", width=2, height=1)
        lbl_avatar.pack()

        tk.Label(tuile, text=user['identifiant'].upper(), font=("Arial", 12, "bold"),
                 bg="#34495e", fg="white").pack(pady=(15, 0))

        couleur_role = "#e74c3c" if user['role'].upper() == "ADMIN" else "#3498db"
        tk.Label(tuile, text=user['role'], font=("Arial", 8, "bold"),
                 bg=couleur_role, fg="white", padx=5).pack(pady=5)

        tuile.bind("<Button-1>", lambda e: self.demander_connexion(user))
        lbl_avatar.bind("<Button-1>", lambda e: self.demander_connexion(user))
        tuile.bind("<Button-3>", lambda e: self.supprimer_utilisateur(user))

    def creer_tuile_ajout(self, row, col):
        tuile_plus = tk.Frame(self.container, bg="#2c3e50", padx=25, pady=25, cursor="hand2",
                              highlightthickness=2, highlightbackground="#D4Af37")
        tuile_plus.grid(row=row, column=col, padx=20, pady=20)

        lbl_plus = tk.Label(tuile_plus, text="+", font=("Arial", 40, "bold"),
                 bg="#2c3e50", fg="#D4Af37")
        lbl_plus.pack()
        tk.Label(tuile_plus, text="NOUVEAU", font=("Arial", 10, "bold"),
                 bg="#2c3e50", fg="white").pack()

        tuile_plus.bind("<Button-1>", lambda e: self.creer_compte())
        lbl_plus.bind("<Button-1>", lambda e: self.creer_compte())

    def demander_connexion(self, user):
        pwd = simpledialog.askstring("Connexion", f"Mot de passe pour {user['identifiant']} :", show='*')
        if pwd:
            conn = creer_connexion()
            if conn:
                # IMPORTANT: dictionary=True pour éviter l'erreur TypeError
                cursor = conn.cursor(dictionary=True)
                cursor.execute("SELECT role FROM utilisateurs WHERE identifiant=%s AND mot_de_passe=%s",
                               (user['identifiant'], pwd))
                res = cursor.fetchone()
                conn.close()

                if res:
                    self.root.destroy()
                    from main import lancer_menu
                    lancer_menu(res['role']) # Utilise la clé 'role'
                else:
                    messagebox.showerror("Erreur", "Mot de passe incorrect.")

    def supprimer_utilisateur(self, user):
        master_code = simpledialog.askstring("Admin", "Code Maître pour supprimer ce compte :", show='*')
        if master_code == "ADMIN123":
            if messagebox.askyesno("Confirmation", f"Supprimer {user['identifiant']} ?"):
                conn = creer_connexion()
                if conn:
                    cursor = conn.cursor()
                    cursor.execute("DELETE FROM utilisateurs WHERE identifiant=%s", (user['identifiant'],))
                    conn.commit()
                    conn.close()
                    self.charger_sessions()
        else:
            messagebox.showerror("Refusé", "Code Maître invalide.")

    def creer_compte(self):
        """Ouvre les dialogues pour créer un nouvel utilisateur avec sécurité Admin"""
        nom = simpledialog.askstring("Nouveau Compte", "Identifiant :")
        if not nom: return
        mdp = simpledialog.askstring("Nouveau Compte", "Mot de passe :", show='*')
        if not mdp: return

        # Par défaut, on considère que c'est un gestionnaire
        role = "GESTIONNAIRE"

        # Demander si on veut des droits Admin
        veut_admin = messagebox.askyesno("Rôle", "Souhaitez-vous accorder les droits d'ADMINISTRATEUR ?")

        if veut_admin:
            # --- VÉRIFICATION DU CODE SUPER ADMIN ---
            code_verif = simpledialog.askstring("Sécurité", "Entrez le CODE SUPER ADMIN pour valider les droits :",
                                                show='*')

            if code_verif == "SUPER2024":  # <--- Change ton code secret ici
                role = "ADMIN"
                messagebox.showinfo("Succès", "Droits Administrateur accordés.")
            else:
                messagebox.showerror("Refusé", "Code incorrect. Création annulée ou limitée.")
                return  # On arrête tout car l'autorisation a échoué

        # Si tout est OK, on enregistre dans la base de données
        conn = creer_connexion()
        if conn:
            cursor = conn.cursor()
            try:
                cursor.execute("INSERT INTO utilisateurs (identifiant, mot_de_passe, role) VALUES (%s, %s, %s)",
                               (nom, mdp, role))
                conn.commit()
                messagebox.showinfo("Succès", f"Le compte {nom} a été créé avec le rôle {role}.")
                self.charger_sessions()  # Rafraîchir l'écran
            except Exception as e:
                messagebox.showerror("Erreur", f"Impossible de créer le compte : {e}")
            finally:
                conn.close()

if __name__ == "__main__":
    root = tk.Tk()
    app = LoginApp(root)
    root.mainloop()
