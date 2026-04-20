from tkinter import messagebox
import re

def valider_age(age_str):
    try:
        age = int(age_str)
        if 5 <= age <= 100:
            return True
        messagebox.showerror("Erreur Âge", "L'âge doit être compris entre 5 et 100 ans.")
    except ValueError:
        messagebox.showerror("Erreur Âge", "Veuillez entrer un nombre entier pour l'âge.")
    return False

def valider_sexe(sexe_str):
    if sexe_str.upper() in ['M', 'F']:
        return True
    messagebox.showerror("Erreur Sexe", "Le sexe doit être 'M' ou 'F'.")
    return False

def valider_telephone(tel_str):
    # Nettoie les espaces et vérifie si c'est uniquement des chiffres
    tel_clean = tel_str.replace(" ", "").replace(".", "")
    if tel_clean.isdigit() and (8 <= len(tel_clean) <= 15):
        return True
    messagebox.showerror("Erreur Téléphone", "Numéro invalide (8 à 15 chiffres requis).")
    return False

def valider_prix(prix_str):
    try:
        # Remplace la virgule par un point pour la conversion
        prix = float(prix_str.replace(',', '.'))
        if prix >= 0:
            return True
        messagebox.showerror("Erreur Prix", "Le prix ne peut pas être négatif.")
    except ValueError:
        messagebox.showerror("Erreur Prix", "Le prix doit être un nombre valide.")
    return False

def valider_stock(stock_str):
    try:
        # Remplace la virgule par un point pour la conversion
        stock = int(stock_str.replace(',', '.'))
        if stock > 0:
            return True
        messagebox.showerror("Erreur stock", "Le stock ne peut pas être négatif.")
    except ValueError:
        messagebox.showerror("Erreur stock", "Le stock doit être un nombre valide.")
    return False
