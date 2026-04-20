from tkinter import messagebox
import customtkinter as ctk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from database import obtenir_stats_sexe, obtenir_top_livres



def ouvrir_statistiques():
    # 1. Récupérer les données
    stats = obtenir_stats_sexe()

    if not stats:
        messagebox.showwarning("Stats", "Aucune donnée disponible pour le graphique.")
        return

    # 2. Créer une nouvelle fenêtre (Toplevel)
    fenetre_stats = ctk.CTkToplevel()
    fenetre_stats.title("Statistiques des Membres")
    fenetre_stats.geometry("500x500")
    fenetre_stats.attributes('-topmost', True)  # Garder au dessus

    # 3. Créer la figure Matplotlib
    labels = list(stats.keys())
    values = list(stats.values())
    couleurs = ['#3498db', '#e74c3c']  # Bleu pour Homme, Rouge pour Femme (ajuste selon tes textes)

    fig, ax = plt.subplots(figsize=(5, 4), dpi=100)
    # Appliquer un style sombre à Matplotlib si tu es en Dark Mode
    if ctk.get_appearance_mode() == "Dark":
        fig.patch.set_facecolor('#2b2b2b')
        ax.set_facecolor('#2b2b2b')
        plt.rcParams['text.color'] = 'white'

    ax.pie(values, labels=labels, autopct='%1.1f%%', startangle=140, colors=couleurs)
    ax.set_title("Répartition Hommes / Femmes", pad=20)

    # 4. Intégrer le graphique dans CustomTkinter
    canvas = FigureCanvasTkAgg(fig, master=fenetre_stats)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True, padx=20, pady=20)

    # Bouton pour fermer
    btn_fermer = ctk.CTkButton(fenetre_stats, text="Fermer", command=fenetre_stats.destroy)
    btn_fermer.pack(pady=10)


def afficher_top_livres_graph(parent_frame):
    data = obtenir_top_livres()
    if not data: return

    titres = [item[0] for item in data]
    scores = [item[1] for item in data]

    fig, ax = plt.subplots(figsize=(5, 3))
    fig.patch.set_facecolor('#2b2b2b')
    ax.set_facecolor('#2b2b2b')

    # Graphique en barres horizontales
    bars = ax.barh(titres, scores, color='#1abc9c')
    ax.set_title("Top 5 des Livres les plus lus", color="white")
    ax.tick_params(axis='both', colors='white')

    # On enlève les bordures inutiles
    for spine in ax.spines.values():
        spine.set_visible(False)

    canvas = FigureCanvasTkAgg(fig, master=parent_frame)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)

