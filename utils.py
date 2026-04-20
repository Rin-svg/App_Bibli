from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from datetime import datetime
import qrcode
import os
import sys
import subprocess
import hashlib
import uuid
import secrets
import string
from tkinter import messagebox

# --- NOUVELLES FONCTIONNALITÉS : LICENCE ET ID ---

def get_machine_id():
    """Récupère l'identifiant unique de la machine (UUID Windows)"""
    try:
        # On tente de récupérer l'UUID matériel via Windows
        cmd = 'powershell -command "Get-CimInstance -ClassName Win32_ComputerSystemProduct | Select-Object -ExpandProperty UUID"'
        uuid_machine = subprocess.check_output(cmd, shell=True).decode().strip()
        if not uuid_machine or "UUID" in uuid_machine:
            raise Exception("ID non trouvé")
        return uuid_machine
    except:
        # Solution de secours basée sur l'adresse MAC
        return str(uuid.getnode())

def generer_cle_depuis_id(machine_id):
    """Génère une clé de licence unique basée sur l'ID machine"""
    sel_secret = "MA_BIBLIO_SECURE_2026" # Ton grain de sel secret
    combinaison = machine_id + sel_secret
    cle_hash = hashlib.sha256(combinaison.encode()).hexdigest().upper()
    # Formatage de la clé : XXXX-XXXX-XXXX
    return f"{cle_hash[:4]}-{cle_hash[4:8]}-{cle_hash[8:12]}"

def generer_id_membre_aleatoire():
    """Génère un ID membre unique type : MEM-A82X"""
    alphabet = string.ascii_uppercase + string.digits
    # On évite les caractères confus (0 et O, 1 et I) pour la lisibilité
    alphabet_lisible = "".join([c for c in alphabet if c not in '0OI1'])
    suffixe = ''.join(secrets.choice(alphabet_lisible) for _ in range(4))
    return f"MEM-{suffixe}"

# --- FONCTION CACHÉE POUR CRÉER LE QR CODE ---
def verifier_et_creer_qr(nom, matricule):
    if not os.path.exists("qrcodes"):
        os.makedirs("qrcodes")

    qr_path = f"qrcodes/qr_{nom}.png"

    if not os.path.exists(qr_path):
        qr = qrcode.make(f"Matricule: {matricule} | Membre: {nom}")
        qr.save(qr_path)


    return qr_path


# --- FONCTION PRINCIPALE POUR LE PDF ---
def generer_pdf_carte(matricule, nom, prenom, photo_path):
    nom_pdf = f"cartes/carte_{matricule}.pdf"
    if not os.path.exists("cartes"):
        os.makedirs("cartes")

    qr_path = verifier_et_creer_qr(nom, matricule)
    width, height = 300, 180
    c = canvas.Canvas(nom_pdf, pagesize=(width, height))

    c.setFillColor(HexColor("#F4D03F"))
    c.rect(0, 0, width, height, fill=1, stroke=0)

    c.setFillColor(HexColor("#FFFFFF"))
    c.roundRect(15, 15, 130, 150, 8, fill=1, stroke=0)
    c.roundRect(155, 15, 130, 150, 8, fill=1, stroke=0)

    c.setStrokeColor(HexColor("#D4AC0D"))
    c.setLineWidth(3)
    c.line(150, 15, 150, 165)

    try:
        if photo_path and os.path.exists(photo_path):
            c.setStrokeColor(HexColor("#BDC3C7"))
            c.setLineWidth(1)
            c.rect(35, 60, 90, 90, stroke=1, fill=0)
            img = ImageReader(photo_path)
            c.drawImage(img, 36, 61, width=88, height=88, mask='auto')
        else:
            c.setFillColor(HexColor("#ECF0F1"))
            c.rect(35, 60, 90, 90, fill=1, stroke=0)
    except:
        pass

    c.setFillColor(HexColor("#2C3E50"))
    c.setFont("Helvetica-Bold", 10)
    c.drawCentredString(80, 40, "MEMBRE")
    c.setFont("Helvetica", 8)
    c.drawCentredString(80, 28, f"ID: {matricule}")

    c.setFillColor(HexColor("#D35400"))
    c.setFont("Helvetica-Bold", 11)
    c.drawString(165, 145, "GROUPE7 LIBRARY")

    c.setStrokeColor(HexColor("#F4D03F"))
    c.setLineWidth(1)
    c.line(165, 140, 275, 140)

    c.setFillColor(HexColor("#2C3E50"))
    c.setFont("Helvetica", 8)
    c.drawString(165, 125, "NOM :")
    c.setFont("Helvetica-Bold", 10)
    c.drawString(165, 113, nom.upper())

    c.setFont("Helvetica", 8)
    c.drawString(165, 95, "PRÉNOM :")
    c.setFont("Helvetica-Bold", 10)
    c.drawString(165, 83, prenom)

    if os.path.exists(qr_path):
        c.drawImage(qr_path, 230, 25, width=45, height=45, mask='auto')

    c.save()
    try:
        os.startfile(nom_pdf)
    except:
        print(f"PDF créé : {nom_pdf}")

    return nom_pdf

def generer_facture(matricule, panier, total_global, type_action):
    if not os.path.exists("factures"):
        os.makedirs("factures")

    nom_fichier = f"factures/Facture_{matricule}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"

    try:
        with open(nom_fichier, "w", encoding="utf-8") as f:
            f.write("==========================================\n")
            f.write("           LIBRARY GROUPE 7           \n")
            f.write("==========================================\n")
            f.write(f"Date    : {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n")
            f.write(f"Membre  : {matricule}\n")
            f.write(f"Type    : {type_action}\n")
            f.write("------------------------------------------\n")
            f.write(f"{'Article':<20} {'Qté':<5} {'Total':<10}\n")
            f.write("------------------------------------------\n")

            for article in panier:
                id_art = article[0]
                titre = str(article[1])[:18]
                qte = article[2]
                prix_u = float(article[3])

                if type_action == 'EMPRUNT':
                    prix_u = prix_u / 2

                sous_total = prix_u * qte
                f.write(f"{titre:<20} {qte:<5} {sous_total:<10.2f}\n")

            f.write("------------------------------------------\n")
            f.write(f"TOTAL A PAYER : {total_global:.2f} FCFA\n")
            f.write("==========================================\n")
            f.write("      Merci de votre confiance !          \n")
            f.write("==========================================\n")

        os.startfile(os.path.abspath(nom_fichier))
        return True
    except Exception as e:
        print(f"Erreur lors de la création de la facture : {e}")
        return False


def ressource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

def valider_donnees(age, sexe, stock, prix, telephone):
    try:
        if int(age) < 5 or int(age) > 100:
            return False, "Âge invalide (doit être entre 5 et 100)."
    except ValueError:
        return False, "L'âge doit être un nombre."

    if sexe.upper() not in ['M', 'F']:
        return False, "Le sexe doit être 'M' ou 'F'."

    if "." in str(stock) or "," in str(stock):
        return False, "Le stock ne peut pas avoir de virgule."
    try:
        if int(stock) < 0:
            return False, "Le stock ne peut pas être négatif."
    except ValueError:
        return False, "Le stock doit être un nombre entier."

    tel_clean = str(telephone).strip().replace(" ", "")
    if not tel_clean.isdigit() or len(tel_clean) < 8:
        return False, "Numéro de téléphone invalide."

    return True, "OK"
