from google import genai
from tkinter import messagebox
from gtts import gTTS
import pygame
import threading
from database import creer_connexion


# --- Configuration Gemini ---
# Correction : Initialisation correcte du client
client = genai.Client(api_key="AIzaSyDyaLVAruIx46jr2vqHpdXlb9wYMqRwvgo")


def lire_texte_audio(texte):
    """Transforme le texte en voix et le joue"""
    try:
        # Initialisation de pygame mixer avant tout
        pygame.mixer.init()

        tts = gTTS(text=texte, lang='fr')
        filename = "recap_audio.mp3"
        tts.save(filename)

        pygame.mixer.music.load(filename)
        pygame.mixer.music.play()

        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(10)

        pygame.mixer.quit()  # Libère le fichier après lecture
    except Exception as e:
        print(f"Erreur lecture audio : {e}")


def generer_recap_vocal():
    try:
        conn = creer_connexion()
        # On s'assure d'avoir dictionary=True pour manipuler des noms de colonnes clairs
        cursor = conn.cursor(dictionary=True)

        # 1. Requête SQL sans filtre temporel strict pour être sûr de capturer tes ventes
        query = """
            SELECT l.titre, t.montant, m.nom 
            FROM transactions t
            LEFT JOIN livres l ON t.livres_id = l.id 
            LEFT JOIN membre m ON t.membre_matricule = m.matricule
        """
        cursor.execute(query)
        transactions = cursor.fetchall()
        conn.close()

        # --- ÉTAPE DE DEBUG CONSOLE ---
        print(f"Nombre de ventes récupérées pour l'IA : {len(transactions)}")

        # 2. Vérification critique
        # Si 'transactions' est vide ici, l'erreur vient de la jointure (JOIN)
        if not transactions or len(transactions) == 0:
            messagebox.showinfo("IA", "Le curseur SQL est vide. Vérifiez les IDs dans vos tables.")
            return

        # 3. Préparation propre des données
        # On transforme la liste de dictionnaires en un texte lisible pour l'IA
        resume_ventes = ""
        total_ca = 0
        for t in transactions:
            total_ca += float(t['montant'])
            resume_ventes += f"- Livre: {t['titre']}, Prix: {t['montant']}€, Client: {t['nom']}\n"

        prompt = f"""
        Tu es l'assistant vocal de ma bibliothèque. Voici les données brutes :
        TOTAL CA : {total_ca}FRANC C FA
        LISTE DES VENTES :
        {resume_ventes}

        Rédige un récapitulatif et des conseils chaleureux de 3 phrases maximum pour une lecture vocale.
        """

        # 4. Appel Gemini
        response = client.models.generate_content(
            model="gemini-3-flash-preview",
            contents=prompt
        )

        # 5. Vérification de la réponse IA
        if response and response.text:
            print("IA : Génération réussie. Lancement de l'audio...")
            threading.Thread(target=lire_texte_audio, args=(response.text,), daemon=True).start()
        else:
            print("IA : Gemini a renvoyé une réponse vide.")

    except Exception as e:
        print(f"ERREUR IA MANAGER : {e}")
        messagebox.showerror("Erreur IA", f"Détails : {e}")
