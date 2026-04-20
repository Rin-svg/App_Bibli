import tkinter as tk
from tkinter import messagebox, ttk
import mysql.connector
from database import modifier_livre_db
from validations import valider_prix, valider_stock
import ctypes
from utils import ressource_path


def connect_db():
    return mysql.connector.connect(host="localhost", user="root", password="", database="bibliotheque_db")


class StockApp:
    def __init__(self, root, role):
        self.root = root
        self.root.title("Gestion du Stock")
        self.root.geometry("1000x600")
        self.role = role
        try:
            root.iconbitmap(ressource_path("logo.ico"))
        except:
            pass

        myappid = 'monentreprise.monapp.version.1'
        try:
            ctypes.windll.shell32.Separameteriseitheremptyorinvalid.lID(myappid)
        except:
            pass

        # --- Zone de Saisie (Gauche) ---
        frame_input = tk.Frame(root, bg="#BDC3C7", width=300)
        frame_input.pack(side="left", fill="y")

        tk.Label(frame_input, text="GESTION LIVRE", bg="#BDC3C7", font=("Arial", 14, "bold")).pack(pady=20)

        self.ent_titre = self.creer_champ(frame_input, "Titre du livre")
        self.ent_auteur = self.creer_champ(frame_input, "Auteur")
        self.ent_stock = self.creer_champ(frame_input, "Quantité (Stock)")
        self.ent_prix = self.creer_champ(frame_input, "Prix Vente (FCFA)")

        # Boutons d'action (Stocké dans self.btn_action pour pouvoir le modifier)
        self.btn_action = tk.Button(frame_input, text="AJOUTER LE LIVRE", bg="#27AE60", fg="white",
                                    font=("Arial", 10, "bold"),
                                    command=self.ajouter_livre)
        self.btn_action.pack(pady=10, fill="x", padx=20)

        # NOUVEAU : Bouton pour déclencher la modification
        tk.Button(frame_input, text="MODIFIER SÉLECTION", bg="#F39C12", fg="white", font=("Arial", 10, "bold"),
                  command=self.preparer_modification).pack(pady=5, fill="x", padx=20)

        tk.Button(frame_input, text="SUPPRIMER SÉLECTION", bg="#C0392B", fg="white", font=("Arial", 10, "bold"),
                  command=self.supprimer_livre).pack(pady=10, fill="x", padx=20)

        # --- Zone de Liste (Droite) ---
        frame_list = tk.Frame(root, bg="white")
        frame_list.pack(side="right", fill="both", expand=True)

        # Barre de recherche
        frame_search = tk.Frame(frame_list)
        frame_search.pack(fill="x", padx=10, pady=10)
        tk.Label(frame_search, text="Rechercher :").pack(side="left")
        self.ent_recherche = tk.Entry(frame_search)
        self.ent_recherche.pack(side="left", padx=5)
        tk.Button(frame_search, text="🔍", command=self.rechercher_livre).pack(side="left")
        tk.Button(frame_search, text="Actualiser", command=self.charger_donnees).pack(side="left", padx=5)

        # Tableau (Treeview)
        cols = ("ID", "Titre", "Auteur", "Stock", "Prix")
        self.tree = ttk.Treeview(frame_list, columns=cols, show="headings")
        for col in cols:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)

        self.charger_donnees()

    def creer_champ(self, parent, texte):
        tk.Label(parent, text=texte, bg="#BDC3C7", anchor="w").pack(fill="x", padx=20, pady=(10, 0))
        entry = tk.Entry(parent)
        entry.pack(fill="x", padx=20, pady=5)
        return entry

    def charger_donnees(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("SELECT id, titre, auteur, stock, prix_vente FROM livres")
        for row in cursor.fetchall():
            self.tree.insert("", "end", values=row)
        conn.close()

    def vider_champs(self):
        self.ent_titre.delete(0, tk.END)
        self.ent_auteur.delete(0, tk.END)
        self.ent_stock.delete(0, tk.END)
        self.ent_prix.delete(0, tk.END)

    def ajouter_livre(self):
        try:
            conn = connect_db()
            cursor = conn.cursor()
            sql = "INSERT INTO livres (titre, auteur, stock, prix_vente) VALUES (%s, %s, %s, %s)"
            val = (self.ent_titre.get(), self.ent_auteur.get(), valider_stock(self.ent_stock.get()), valider_prix(self.ent_prix.get()))
            cursor.execute(sql, val)
            conn.commit()
            conn.close()
            messagebox.showinfo("Succès", "Livre ajouté !")
            self.vider_champs()
            self.charger_donnees()
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur d'ajout : {e}")

    def supprimer_livre(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Attention", "Veuillez sélectionner un livre à supprimer.")
            return

        if messagebox.askyesno("Confirmation", "Voulez-vous vraiment supprimer ce livre ?"):
            id_livre = self.tree.item(selection[0])['values'][0]
            conn = connect_db()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM livres WHERE id = %s", (id_livre,))
            conn.commit()
            conn.close()
            self.charger_donnees()

    def rechercher_livre(self):
        recherche = self.ent_recherche.get()
        if not recherche: return

        for row in self.tree.get_children():
            self.tree.delete(row)

        conn = connect_db()
        cursor = conn.cursor()
        sql = "SELECT id, titre, auteur, stock, prix_vente FROM livres WHERE titre LIKE %s OR auteur LIKE %s"
        val = (f"%{recherche}%", f"%{recherche}%")
        cursor.execute(sql, val)
        for row in cursor.fetchall():
            self.tree.insert("", "end", values=row)
        conn.close()

    def preparer_modification(self):
        # Utilisation de self.tree (le tableau configuré)
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Attention", "Veuillez sélectionner un livre à modifier.")
            return

        # Récupérer les données actuelles de la ligne sélectionnée
        item = self.tree.item(selection)
        valeurs = item['values']  # [ID, Titre, Auteur, Stock, Prix]

        # Remplir les champs avec les données pour modification
        self.vider_champs()
        self.ent_titre.insert(0, valeurs[1])
        self.ent_auteur.insert(0, valeurs[2])
        self.ent_stock.insert(0, valeurs[3])
        self.ent_prix.insert(0, valeurs[4])

        # Transformer le bouton Ajouter en bouton Confirmer
        self.btn_action.config(text="CONFIRMER MODIFICATION", bg="#F39C12",
                               command=lambda: self.sauvegarder_modification(valeurs[0]))

    def sauvegarder_modification(self, id_livre):
        titre = self.ent_titre.get()
        auteur = self.ent_auteur.get()
        stock = self.ent_stock.get()
        prix = self.ent_prix.get()

        if not titre or not auteur:
            messagebox.showerror("Erreur", "Tous les champs sont requis.")
            return

        # Appel SQL vers la fonction dans database.py
        if modifier_livre_db(id_livre, titre, auteur, stock, prix):
            messagebox.showinfo("Succès", "Livre mis à jour avec succès !")
            self.charger_donnees()
            # Remettre le bouton en mode "Ajouter"
            self.btn_action.config(text="AJOUTER LE LIVRE", bg="#27AE60", command=self.ajouter_livre)
            self.vider_champs()
        else:
            messagebox.showerror("Erreur", "Échec de la modification.")


# Fonction appelée par main.py
def lancer_stock(role):
    fen = tk.Toplevel()
    app = StockApp(fen, role)
