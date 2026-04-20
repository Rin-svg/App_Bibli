import customtkinter as ctk  # Importation de CustomTkinter
from PIL import Image  # Pour gérer le logo proprement
from tkinter import messagebox
from Inscription import ouvrir_inscription
from database import supprimer_membre, verifier_alertes_critiques
from stock import lancer_stock
from transactions import ouvrir_transactions
from licence import verifier_validite, FenetreLicence
import ctypes
from utils import ressource_path
from ai_manager import generer_recap_vocal
from statistiques import ouvrir_statistiques, afficher_top_livres_graph

# Configuration du thème moderne
ctk.set_appearance_mode("dark")  # Modes: "System" (standard), "Dark", "Light"
ctk.set_default_color_theme("blue")  # Themes: "blue" (standard), "green", "dark-blue"


# --- FONCTIONS ---


# --- Fonction de gestion des alertes ---
def afficher_notifications_auto():
        stocks, retards = verifier_alertes_critiques()

        # Si rien à signaler, on quitte
        if not stocks and not retards:
            return

        # Création de la fenêtre de notifications
        notif_win = ctk.CTkToplevel()
        notif_win.title("Centre de Notifications")
        notif_win.geometry("400x500")
        notif_win.attributes('-topmost', True)  # Toujours au premier plan

        # Titre
        ctk.CTkLabel(notif_win, text="\U0001F514 ALERTES SYSTÈME", font=("Segoe UI Emoji", 18, "bold"), text_color="#e74c3c").pack(
            pady=15)

        # Zone défilante pour les alertes
        scroll_frame = ctk.CTkScrollableFrame(notif_win, width=350, height=350)
        scroll_frame.pack(padx=10, pady=10, fill="both", expand=True)

        # --- Section Stocks ---
        if stocks:
            ctk.CTkLabel(scroll_frame, text="\U0001F4E6 Stocks Faibles", font=("Segoe UI Emoji", 14, "underline")).pack(anchor="w",
                                                                                                       pady=5)
            for titre, qte in stocks:
                ctk.CTkLabel(scroll_frame, text=f"• {titre} (Reste : {qte})", text_color="#f39c12").pack(anchor="w",
                                                                                                         padx=10)

        # --- Section Retards ---
        if retards:
            ctk.CTkLabel(scroll_frame, text="\u23F3 Retards de retour", font=("Segoe UI Emoji", 14, "underline")).pack(anchor="w",
                                                                                                          pady=(15, 5))
            for membre, livre in retards:
                ctk.CTkLabel(scroll_frame, text=f"• {membre} : {livre}", text_color="#e74c3c").pack(anchor="w", padx=10)

        # Bouton de fermeture
        ctk.CTkButton(notif_win, text="J'ai compris", command=notif_win.destroy).pack(pady=10)



def supprimer_membre_action():
    # Utilisation du dialogue standard de customtkinter
    matricule = ctk.CTkInputDialog(text="Entrez le Matricule à supprimer :", title="Suppression").get_input()
    if matricule:
        confirm = messagebox.askyesno("Attention", f"Supprimer le membre {matricule} ?")
        if confirm:
            if supprimer_membre(matricule):
                messagebox.showinfo("Succès", "Membre supprimé avec succès.")
            else:
                messagebox.showerror("Erreur", "Impossible de supprimer (Matricule inexistant).")


# --- LA FONCTION PRINCIPALE MODERNE ---

def lancer_menu(role):
    # Initialisation de la fenêtre CustomTkinter
    root = ctk.CTk()
    root.title(f"GROUPE7 LIBRARY - {role}")
    root.after(1000, afficher_notifications_auto)

    # Gestion de l'icône
    try:
        root.iconbitmap(ressource_path("logo.ico"))
    except:
        pass

    myappid = 'monentreprise.monapp.version.1'
    try:
        ctypes.windll.shell32.Separameteriseitheremptyorinvalid.lID(myappid)
    except:
        pass

    root.geometry("900x750")

    # FONCTION DE CHANGEMENT DE SESSION
    def basculer_interface(root):
        root.destroy()
        nouvelle_racine = ctk.CTk()
        try:
            from login import LoginApp
            app = LoginApp(nouvelle_racine)
            nouvelle_racine.mainloop()
        except Exception as e:
            print(f"Erreur lors du retour au login : {e}")

    # Fonction pour changer le mode (Sombre / Clair)
    def changer_theme():
        if ctk.get_appearance_mode() == "Dark":
            ctk.set_appearance_mode("Light")
        else:
            ctk.set_appearance_mode("Dark")

    # --- Fonction pour la gestion des statistiques graphiques ---
    def voir_stat():
    # Création d'une fenêtre de statistiques
        fenetre_classement = ctk.CTkToplevel()
        fenetre_classement.title("Top 5 des Livres")
        fenetre_classement.geometry("600x450")
        fenetre_classement.attributes('-topmost', True)  # Garder au premier plan

    # Création du cadre (frame) qui accueillera le graphique
        frame_graphique = ctk.CTkFrame(fenetre_classement)
        frame_graphique.pack(fill="both", expand=True, padx=20, pady=20)
        afficher_top_livres_graph(frame_graphique)


    # --- DESIGN DU HEADER ---
    header = ctk.CTkFrame(root, height=100, corner_radius=0)
    header.pack(fill="x", side="top")

    # Utiliser pack avec side="left" ou "right" pour garder les éléments aux extrémités
    btn_theme = ctk.CTkButton(header, text="Light/Night", width=50, command=changer_theme)
    btn_theme.pack(side="left", padx=20, pady=20)

    lbl_titre = ctk.CTkLabel(header, text="PANNEAU DE GESTION", font=("Roboto", 24, "bold"))
    lbl_titre.pack(side="left", expand=True)  # expand=True centrera le titre entre les deux boutons

    btn_session = ctk.CTkButton(header, text="CHANGER SESSION", fg_color="#D4Af37", text_color="black",
                                command=lambda: basculer_interface(root))
    btn_session.pack(side="right", padx=20, pady=20)

    # --- CORPS PRINCIPAL ---
    # On utilise fill="both" et expand=True pour que le cadre occupe tout l'espace
    corps = ctk.CTkFrame(root, fg_color="transparent")
    corps.pack(expand=True, fill="both", padx=40, pady=20)

    # --- CONFIGURATION DU POIDS DES COLONNES (C'est ça qui rend l'appli responsive) ---
    # On dit que les colonnes 0 et 1 doivent grandir de la même façon
    corps.grid_columnconfigure(0, weight=1)
    corps.grid_columnconfigure(1, weight=1)

    # On donne aussi du poids aux lignes pour que les boutons s'étalent en hauteur
    corps.grid_rowconfigure(0, weight=1)  # Ligne du logo
    corps.grid_rowconfigure(1, weight=1)  # Ligne boutons 1
    corps.grid_rowconfigure(2, weight=1)  # Ligne boutons 2
    corps.grid_rowconfigure(3, weight=1)  # Ligne bouton IA

    # --- AJOUT DU LOGO AU CENTRE ---
    try:
        logo_img = ctk.CTkImage(light_image=Image.open("logo.png"),
                                dark_image=Image.open("logo.png"),
                                size=(150, 150))
        logo_label = ctk.CTkLabel(corps, image=logo_img, text="")
        # sticky="nsew" permet à l'élément de s'étirer dans toutes les directions
        logo_label.grid(row=0, column=0, columnspan=2, pady=10, sticky="nsew")
    except:
        pass

    est_admin = (role.upper() == "ADMIN")

    # --- GRILLE DES BOUTONS ---
    # Inscription
    btn_inscr = ctk.CTkButton(corps, text="\u270F INSCRIPTION MEMBRE", font=("Segoe UI Emoji", 14, "bold"),
                              height=60, command=ouvrir_inscription)
    btn_inscr.grid(row=1, column=0, padx=15, pady=10, sticky="ew")  # ew = stretch horizontal

    # Transactions
    btn_trans = ctk.CTkButton(corps, text="\u21BB EMPRUNTS / VENTES", font=("Segoe UI Emoji", 14, "bold"),
                              fg_color="#27ae60", hover_color="#219150",
                              height=60, command=lambda: ouvrir_transactions(role))
    btn_trans.grid(row=1, column=1, padx=15, pady=10, sticky="ew")

    # Stock
    btn_stock = ctk.CTkButton(corps, text="\U0001F4E6 GESTION DU STOCK", font=("Segoe UI Emoji", 14, "bold"),
                              fg_color="#8e44ad", hover_color="#732d91",
                              height=60, state="normal" if est_admin else "disabled",
                              command=lambda: lancer_stock(role))
    btn_stock.grid(row=2, column=0, padx=15, pady=10, sticky="ew")

    # Suppression
    btn_suppr = ctk.CTkButton(corps, text="\U0001F5D1 SUPPRESSION MEMBRE", font=("Segoe UI Emoji", 14, "bold"),
                              fg_color="#c0392b", hover_color="#a93226",
                              height=60, command=supprimer_membre_action)
    btn_suppr.grid(row=2, column=1, padx=15, pady=10, sticky="ew")

    # IA (Recap)
    btn_ia = ctk.CTkButton(corps, text="\U0001F4CA RECAPITULATIF VOCAL", font=("Segoe UI Emoji", 16, "bold"),
                           fg_color="#16a085", hover_color="#13856e",
                           height=70, state="normal" if est_admin else "disabled",
                           command=generer_recap_vocal)
    btn_ia.grid(row=3, column=1, pady=15, sticky="ew")
    #Statistiques Hommes/Femmes
    btn_stats = ctk.CTkButton(corps, text="\U0001F4C9 VOIR STATISTIQUES", font=("Segoe UI Emoji", 14, "bold"),
                              fg_color="#f39c12", hover_color="#d35400",
                              width=300, height=60, command=ouvrir_statistiques)
    btn_stats.grid(row=3, column=0, padx=20, pady=15, sticky="ew")

    #statistiques livres
    btn_stat2 = ctk.CTkButton(
        corps,
        text="\U0001F4CA TABLEAU DE BORD",
        command=voir_stat  # On appelle la fonction du module stats_manager
    )
    btn_stat2.grid(row=4, column=1, sticky="ew", padx=20, pady=10)

    # Pied de page
    info_role = f"Session actuelle : {role} | Droits : {'Illimités' if est_admin else 'Limités'}"
    lbl_footer = ctk.CTkLabel(root, text=info_role, font=("Arial", 11, "italic"), text_color="gray")
    lbl_footer.pack(side="bottom", pady=10)

    root.mainloop()


# --- LANCEMENT ---
if __name__ == "__main__":
    from login import LoginApp

    if verifier_validite():
        # Note: Ton LoginApp devra aussi être converti en ctk.CTk() pour un look cohérent
        root = ctk.CTk()
        app = LoginApp(root)
        root.mainloop()
    else:
        root = ctk.CTk()
        app = FenetreLicence(root)
        root.mainloop()
