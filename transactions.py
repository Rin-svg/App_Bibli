import tkinter as tk
from tkinter import messagebox, ttk, simpledialog
import cv2
from pyzbar.pyzbar import decode
# Import de la nouvelle fonction groupée
from database import (verifier_membre_par_matricule, effectuer_transaction_groupee,
                      get_solde_bibliotheque, get_tous_livres)
import ctypes
from utils import ressource_path


def ouvrir_transactions(role):
    fenetre = tk.Toplevel()
    fenetre.title("Module de Transactions")
    fenetre.geometry("1000x700")
    fenetre.configure(bg="#FDFEFE")
    # Gestion de l'icône
    try:
        fenetre.iconbitmap(ressource_path("logo.ico"))
    except:
        pass

    myappid = 'monentreprise.monapp.version.1'
    try:
        ctypes.windll.shell32.Separameteriseitheremptyorinvalid.lID(myappid)
    except:
        pass

    # Variables de session
    membre_actuel = tk.StringVar(value="Scanner une carte...")
    matricule_detecte = tk.StringVar()
    panier_liste = []  # Liste de tuples (id, titre, qte, prix_u)

    # --- ZONE SCANNER (Inchangée) ---
    def scanner_qr():
            cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                messagebox.showerror("Erreur", "Impossible d'accéder à la caméra.")
                return

            # Création explicite de la fenêtre pour éviter qu'elle ne soit considérée comme "fermée" au départ
            cv2.namedWindow("SCANNER CARTE MEMBRE", cv2.WINDOW_NORMAL)

            def update_frame():
                ret, frame = cap.read()
                if ret:
                    # Analyse des codes
                    for code in decode(frame):
                        donnee = code.data.decode('utf-8')
                        if "ID:" in donnee:
                            m = donnee.split("ID:")[-1].strip()
                            res = verifier_membre_par_matricule(m)
                            if res:
                                matricule_detecte.set(m)
                                membre_actuel.set(f"Membre : {res[0]} {res[1]} (ID: {m})")
                                fermer_scanner()
                                return

                    # Affichage
                    cv2.imshow("SCANNER CARTE MEMBRE", frame)

                # ATTENTION : On attend que la fenêtre soit réellement créée avant de vérifier sa visibilité
                try:
                    # waitKey est obligatoire pour qu'OpenCV traite l'affichage
                    key = cv2.waitKey(1) & 0xFF
                    # On vérifie si 'q' est pressé
                    if key == ord('q'):
                        fermer_scanner()
                        return

                    # Vérification de la visibilité de la fenêtre (avec une sécurité)
                    # On ne ferme que si la fenêtre a été visible au moins une fois et qu'elle ne l'est plus
                    if cv2.getWindowProperty("SCANNER CARTE MEMBRE", cv2.WND_PROP_VISIBLE) < 1:
                        # Petit délai pour éviter la fermeture instantanée au lancement
                        fermer_scanner()
                        return
                except:
                    pass

                # Rappel de la fonction
                fenetre.after(10, update_frame)

            def fermer_scanner():
                if cap.isOpened():
                    cap.release()
                cv2.destroyAllWindows()

            update_frame()

    # --- EN-TÊTE IDENTIFICATION ---
    frame_membre = tk.LabelFrame(fenetre, text="Identification", bg="white", padx=10, pady=10)
    frame_membre.pack(fill="x", padx=20, pady=10)
    tk.Label(frame_membre, textvariable=membre_actuel, font=("Arial", 12, "bold"), bg="white").pack(side="left")
    tk.Button(frame_membre, text=" SCANNER CARTE", command=scanner_qr, bg="#3498DB", fg="white").pack(side="right")

    # --- ZONE CENTRALE (DEUX COLONNES) ---
    panneaux = tk.Frame(fenetre, bg="#FDFEFE")
    panneaux.pack(fill="both", expand=True, padx=20)

    # 1. Colonne Gauche : Bibliothèque
    cadre_gauche = tk.Frame(panneaux, bg="#FDFEFE")
    cadre_gauche.pack(side="left", fill="both", expand=True)

    tk.Label(cadre_gauche, text="Livres disponibles", bg="#FDFEFE", font=("Arial", 10, "bold")).pack()
    tableau = ttk.Treeview(cadre_gauche, columns=("ID", "Titre", "Prix", "Stock"), show="headings", height=10)
    for col in ("ID", "Titre", "Prix", "Stock"): tableau.heading(col, text=col)
    tableau.pack(fill="both", expand=True)

    # 2. Colonne Droite : Panier
    cadre_droite = tk.Frame(panneaux, bg="#FDFEFE")
    cadre_droite.pack(side="right", fill="both", expand=True, padx=(20, 0))

    tk.Label(cadre_droite, text="Votre Panier", bg="#FDFEFE", font=("Arial", 10, "bold")).pack()
    tableau_panier = ttk.Treeview(cadre_droite, columns=("Titre", "Qte", "Total"), show="headings", height=10)
    for col in ("Titre", "Qte", "Total"): tableau_panier.heading(col, text=col)
    tableau_panier.pack(fill="both", expand=True)

    # --- LOGIQUE PANIER ---
    def rafraichir_livres():
        for i in tableau.get_children(): tableau.delete(i)
        for l in get_tous_livres():
            tableau.insert("", "end", values=(l[0], l[1], l[5], l[3]))

    def ajouter_au_panier():
        selection = tableau.selection()
        if not selection:
            messagebox.showwarning("Selection", "Choisissez un livre à gauche !")
            return

        item = tableau.item(selection)['values']
        id_l, titre, prix_v, stock = item[0], item[1], float(item[2]), int(item[3])

        if stock <= 0:
            messagebox.showerror("Stock", "Livre épuisé !")
            return

        qte = simpledialog.askinteger("Quantité", f"Combien d'exemplaires pour '{titre}' ?",
                                      minvalue=1, maxvalue=stock)
        if qte:
            panier_liste.append((id_l,titre, qte, prix_v))
            tableau_panier.insert("", "end", values=(titre, qte, f"{prix_v * qte} FCFA"))

    def vider_panier():
        panier_liste.clear()
        for i in tableau_panier.get_children(): tableau_panier.delete(i)

    tk.Button(cadre_gauche, text="AJOUTER AU PANIER >>", bg="#3498DB", fg="white", command=ajouter_au_panier).pack(
        pady=5)
    tk.Button(cadre_droite, text="VIDER LE PANIER", bg="#E74C3C", fg="white", command=vider_panier).pack(pady=5)

    # --- VALIDATION FINALE ---
    def valider_action(type_trans):
        m = matricule_detecte.get()
        total_global = sum(float(item[3]) * int(item[2]) for item in panier_liste)

        if type_trans == 'EMPRUNT':
            total_global = total_global/2

        if not panier_liste:
            messagebox.showwarning("Attention", "Le panier est vide !")
            return

        if type_trans == 'EMPRUNT' and not m:
            messagebox.showerror("Accès Refusé", "L'emprunt nécessite un scan de carte.")
            return

        if not m: m = "CLIENT_PASSAGER"

        # On appelle la fonction groupée qui gère le 50% pour l'emprunt et la facture
        if effectuer_transaction_groupee(m, panier_liste, type_trans):
            messagebox.showinfo("Succès", f"Transaction {type_trans} réussie !")
            vider_panier()
            rafraichir_livres()
            maj_solde()
        else:
            messagebox.showerror("Erreur", "La transaction a échoué.")

    # --- BOUTONS D'ACTIONS ---
    frame_actions = tk.Frame(fenetre, bg="#FDFEFE")
    frame_actions.pack(pady=20)

    tk.Button(frame_actions, text="\U0001F6D2 VENDRE PANIER", bg="#27AE60", fg="white", width=20, font=("Segoe UI Emoji", 10, "bold"),
              command=lambda: valider_action('VENTE')).grid(row=0, column=0, padx=10)
    tk.Button(frame_actions, text="\U0001F502 EMPRUNTER PANIER", bg="#F39C12", fg="white", width=20, font=("Segoe UI Emoji", 10, "bold"),
              command=lambda: valider_action('EMPRUNT')).grid(row=0, column=1, padx=10)

    # --- SOLDE ---
    lbl_solde = tk.Label(fenetre, text="", font=("Arial", 14, "bold"), fg="#2C3E50", bg="#FDFEFE")
    lbl_solde.pack(pady=10)

    def maj_solde():
        if role == "ADMIN":
            s = get_solde_bibliotheque()
            lbl_solde.config(text=f"SOLDE TOTAL : {s} FCFA")
        else:
            lbl_solde.config(text="Solde : Masqué (Gestionnaire)")

    rafraichir_livres()
    maj_solde()
