import os
import tkinter as tk
from tkinter import messagebox
import cv2
from datetime import datetime
import time
from database import inserer_membre
from utils import generer_pdf_carte, generer_id_membre_aleatoire # Ajout de l'import
from PIL import Image, ImageDraw, ImageFont, ImageOps
import qrcode
from validations import valider_age, valider_sexe, valider_telephone
import ctypes
from utils import ressource_path

# --- CONFIGURATION STYLE PREMIUM ---
COLOR_BLACK = "#0A0A0A"
COLOR_GOLD = "#D4AF37"
COLOR_WHITE = "#FFFFFF"
CHEMIN_POLICE = "Farmhouse.otf"
CHEMIN_LOGO = "logo.png"


def charger_font(taille):
    try:
        return ImageFont.truetype(CHEMIN_POLICE, taille)
    except:
        return ImageFont.load_default()


def creer_visuel_carte(matricule, nom, prenom, photo_path):
    """Génère la carte Premium Black & Gold avec correction du masque"""
    largeur, hauteur = 600, 350
    carte = Image.new('RGB', (largeur, hauteur), COLOR_BLACK)
    draw = ImageDraw.Draw(carte)

    # 1. DÉCORATIONS DORÉES
    draw.polygon([(0, 0), (180, 0), (0, 180)], fill="#1A1A1A")
    draw.line([(0, 180), (180, 0)], fill=COLOR_GOLD, width=3)
    draw.rectangle([10, 10, largeur - 10, hauteur - 10], outline=COLOR_GOLD, width=2)

    # 2. LOGO (En haut à droite)
    if os.path.exists(CHEMIN_LOGO):
        logo = Image.open(CHEMIN_LOGO).convert("RGBA")
        logo.thumbnail((70, 70))
        carte.paste(logo, (largeur - 90, 30), logo)

    # 3. PHOTO CIRCULAIRE (Correction de l'erreur de région)
    try:
        photo = Image.open(photo_path).convert("RGBA")
        diametre = 150
        photo = ImageOps.fit(photo, (diametre, diametre), centering=(0.5, 0.5))

        mask = Image.new('L', (diametre, diametre), 0)
        draw_mask = ImageDraw.Draw(mask)
        draw_mask.ellipse((0, 0, diametre, diametre), fill=255)

        carte.paste(photo, (largeur - 200, 100), mask)
        draw.ellipse((largeur - 202, 98, largeur - 48, 252), outline=COLOR_GOLD, width=4)
    except Exception as e:
        print(f"Erreur photo: {e}")
        draw.ellipse((largeur - 200, 100, largeur - 50, 250), outline=COLOR_GOLD, width=2)

    # 4. TEXTES
    draw.text((160, 20), "MEMBER CARD", fill=COLOR_GOLD, font=charger_font(80))
    draw.text((120, 80), f"{nom.upper()}", fill=COLOR_WHITE, font=charger_font(90))
    draw.text((120, 135), f"{prenom.upper()}", fill=COLOR_WHITE, font=charger_font(90))
    draw.line([(105, 205), (320, 205)], fill=COLOR_GOLD, width=5)
    draw.text((220, 200), f"ID: {matricule}", fill=COLOR_GOLD, font=charger_font(65))

    # 5. QR CODE
    qr = qrcode.QRCode(box_size=4, border=1)
    qr.add_data(f"ID:{matricule}")
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="black", back_color="white").convert("RGB")
    carte.paste(qr_img, (15, 235))

    draw.text((150, 265), "CETTE CARTE EST A USAGE\nPERSONNEL UNIQUEMENT", fill=COLOR_WHITE, font=charger_font(45))

    if not os.path.exists("cartes"): os.makedirs("cartes")
    chemin_final = os.path.abspath(f"cartes/carte_{matricule}.jpg")
    carte.save(chemin_final, quality=95)
    return chemin_final


def ouvrir_inscription():
    fenetre_ins = tk.Toplevel()
    fenetre_ins.title("Inscription Nouveau Membre")
    fenetre_ins.geometry("480x820")
    try:
        fenetre_ins.iconbitmap(ressource_path("logo.ico"))
    except:
        pass

    myappid = 'monentreprise.monapp.version.1'
    try:
        ctypes.windll.shell32.Separameteriseitheremptyorinvalid.lID(myappid)
    except:
        pass

    chemin_photo_global = {"path": None}

    # --- NOUVEAUTÉ : GÉNÉRATION DE L'ID DÈS L'OUVERTURE ---
    matricule = generer_id_membre_aleatoire()

    def creer_label_entry(texte):
        tk.Label(fenetre_ins, text=texte, font=("Arial", 10, "bold")).pack(pady=2)
        entree = tk.Entry(fenetre_ins, width=35, font=("Arial", 11))
        entree.pack(pady=5)
        return entree

    # Affichage du matricule pour info
    tk.Label(fenetre_ins, text=f"MATRICULE ATTRIBUÉ : {matricule}",
             font=("Arial", 12, "bold"), fg="#D35400").pack(pady=10)

    ent_nom = creer_label_entry("NOM DU MEMBRE :")
    ent_prenom = creer_label_entry("PRÉNOM DU MEMBRE :")
    ent_tel = creer_label_entry("TÉLÉPHONE :")
    ent_age = creer_label_entry("ÂGE :")
    ent_prof = creer_label_entry("PROFESSION :")
    ent_sexe = creer_label_entry("SEXE (M/F) :")

    def verifier_tout_le_formulaire():
        nom = ent_nom.get()
        tel = ent_tel.get()
        age = ent_age.get()
        sexe = ent_sexe.get()

        if len(nom.strip()) < 2:
            messagebox.showerror("Erreur", "Le nom est trop court.")
            return False
        if not valider_telephone(tel):
            return False
        if not valider_age(age):
            return False
        if not valider_sexe(sexe):
            return False
        return True

    lbl_statu = tk.Label(fenetre_ins, text="AUCUNE PHOTO CAPTURÉE", fg="red")
    lbl_statu.pack(pady=5)

    def capture_photo():
        nom = ent_nom.get().strip()
        if not nom:
            messagebox.showwarning("Attention", "Veuillez saisir le nom avant la photo.")
            return
        cap = cv2.VideoCapture(0)
        while True:
            ret, frame = cap.read()
            cv2.imshow("Webcam - 'S' pour Capturer", frame)
            key = cv2.waitKey(1) & 0xFF
            if key == ord('s'):
                if not os.path.exists("photos"): os.makedirs("photos")
                chemin = f"photos/{nom}.jpg"
                cv2.imwrite(chemin, frame)
                chemin_photo_global["path"] = chemin
                lbl_statu.config(text="Photo capturée !", fg="green")
                break
            elif key == ord('q'):
                break
        cap.release()
        cv2.destroyAllWindows()

    def finaliser():
        if verifier_tout_le_formulaire():
            n, p, t, a, s, prof = ent_nom.get().strip(), ent_prenom.get().strip(), ent_tel.get().strip(), ent_age.get().strip(), ent_sexe.get().strip(), ent_prof.get().strip()
            photo = chemin_photo_global["path"]

            if not (n and p and t and a and s and photo):
                messagebox.showerror("Erreur", "Tous les champs et la photo sont obligatoires !")
                return

            date_inscription = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

            # --- MODIFICATION : On passe matricule_genere en premier argument ---
            reussite = inserer_membre(matricule, n, p, t, s, prof, a, photo, date_inscription)

            if reussite:
                try:
                    # Création visuels avec l'ID alphanumérique
                    chemin_carte = creer_visuel_carte(matricule, n, p, photo)
                    generer_pdf_carte(matricule, n, p, photo)

                    time.sleep(0.7)

                    messagebox.showinfo("Succès", f"Inscription réussie !\nID : {matricule}")

                    if os.path.exists(chemin_carte):
                        os.startfile(chemin_carte)

                    fenetre_ins.destroy()
                except Exception as e:
                    messagebox.showerror("Erreur", f"Échec fichiers : {e}")
            else:
                messagebox.showerror("Erreur", "L'insertion en base de données a échoué.")

    tk.Button(fenetre_ins, text="📸 OUVRIR WEBCAM", command=capture_photo, bg="#3498db", fg="white",
              font=("Arial", 10, "bold"), pady=8).pack(pady=10)
    tk.Button(fenetre_ins, text="✅ VALIDER L'INSCRIPTION", command=finaliser, bg="#27ae60", fg="white",
              font=("Arial", 11, "bold"), pady=12).pack(pady=20)
