import mysql.connector
from mysql.connector import Error
from utils import generer_facture
from tkinter import messagebox


def creer_connexion():
    try:
        conn = mysql.connector.connect(
            host='localhost',
            user='root',
            password=''
        )
        if conn.is_connected():
            cursor = conn.cursor()

            cursor.execute("CREATE DATABASE IF NOT EXISTS bibliotheque_db")
            cursor.execute("USE bibliotheque_db")

            cursor.execute("""
             CREATE TABLE IF NOT EXISTS membre (
             matricule VARCHAR(50) PRIMARY KEY,
             nom VARCHAR(100),
             prenom VARCHAR(100),
             telephone VARCHAR(20),
             sexe CHAR,
             profession VARCHAR(100),
             age INT,
             photo VARCHAR(255),
             QRcode VARCHAR(100),
             date_inscription TIMESTAMP DEFAULT CURRENT_TIMESTAMP
             )
        """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS livres(
            id INT AUTO_INCREMENT PRIMARY KEY,
            titre VARCHAR(150),
            auteur VARCHAR(150),
            stock INT,
            prix_achat DECIMAL(10,2),
            prix_vente DECIMAL(10,2),
            nb_vends INT DEFAULT 0,
            nb_emprunt INT DEFAULT 0
            )
        """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS transactions(
            id INT AUTO_INCREMENT PRIMARY KEY,
            membre_matricule INT,
            livres_id INT,
            type_action ENUM('VENTE', 'EMPRUNT' , 'RETOUR'),
            montant INT,
            date_action TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (membre_matricule) REFERENCES membre(matricule),
            FOREIGN KEY (livres_id) REFERENCES livres(id)
            )
        """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS licence(
            id INT AUTO_INCREMENT PRIMARY KEY,
            statut VARCHAR(20), 
            date_debut DATETIME,
            date_fin DATETIME, 
            cle_activee BOOLEAN
            )
        """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS Utilisateurs(
            id INT AUTO_INCREMENT PRIMARY KEY,
            identifiant VARCHAR(50) UNIQUE, 
            mot_de_passe VARCHAR(100),
            role VARCHAR(20) 
            )
        """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS ventes(
            id_vente INT AUTO_INCREMENT PRIMARY KEY,
            titre_livre VARCHAR(50) UNIQUE, 
            prix INT,
            id_membre VARCHAR(50),
            date_vente DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (id_membre) REFERENCES membre(matricule) 
            )
        """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS emprunts (
            id_emprunt INT AUTO_INCREMENT PRIMARY KEY,
            id_membre VARCHAR(50),
            id_livre INT,          
            date_sortie DATE NOT NULL,
            date_retour_prevue DATE NOT NULL,
            date_retour_reelle DATE DEFAULT NULL,
            statut ENUM('en cours', 'rendu', 'perdu') DEFAULT 'en cours',
            FOREIGN KEY (id_membre) REFERENCES membre(matricule) ON DELETE CASCADE,
            FOREIGN KEY (id_livre) REFERENCES livres(id) ON DELETE CASCADE
            )
        """)


        print("Base de données et tables pretes")
        return conn

    except Error as e:
        print(f"Erreur lors de la connextion a MYSQL: {e}")
        return None

def inserer_membre(matricule, nom, prenom, telephone, sexe, profession, age, photo, qrcode_path, date_ins=None):
    conn = creer_connexion()
    if conn:
        try:
            cursor = conn.cursor()
            sql = """INSERT INTO membre (matricule, nom, prenom, telephone, sexe, profession, age, photo, QRcode, date_inscription)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, IFNULL(%s, NOW()))"""
            valeurs = (matricule, nom, prenom, telephone, sexe, profession, age, photo, qrcode_path, date_ins)

            cursor.execute(sql, valeurs)
            conn.commit() #important pour valider l'ecriture en base

            #on recupere le matricule qui vient d'etre auto-genere
            print(f"Membre insere avec le matricule : {matricule}")
            return matricule

        except Error as e:
            print(f"Erreur d'insertion : {e}")
            return None
        finally:
            conn.close()


def supprimer_membre(matricule):
    try:
        # Remplacez par vos paramètres de connexion réels
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="bibliotheque_db"
        )
        cursor = conn.cursor()

        # Vérification si le membre existe
        cursor.execute("SELECT nom FROM membre WHERE matricule = %s", (matricule,))
        resultat = cursor.fetchone()

        if resultat:
            cursor.execute("DELETE FROM membre WHERE matricule = %s", (matricule,))
            conn.commit()
            conn.close()
            return True, f"Le membre {resultat[0]} a été supprimé avec succès."
        else:
            conn.close()
            return False, "Matricule introuvable."

    except mysql.connector.Error as err:
        return False, f"Erreur : {err}"


def ajouter_livre(titre, auteur, stock, prix):
    conn = creer_connexion()
    if conn:
        cursor = conn.cursor()
        sql = "INSERT INTO livres (titre, auteur, stock, prix_vente) VALUES (%s, %s, %s, %s)"
        cursor.execute(sql, (titre, auteur, stock, prix))
        conn.commit()
        conn.close()
        return True
    return False


def supprimer_livre_db(id_livre):
    conn = creer_connexion()
    if conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM livres WHERE id = %s", (id_livre,))
        conn.commit()
        conn.close()
        return True
    return False


def get_tous_livres(recherche=""):
    conn = creer_connexion()
    if conn:
        cursor = conn.cursor()
        if recherche:
            sql = "SELECT * FROM livres WHERE titre LIKE %s OR auteur LIKE %s"
            cursor.execute(sql, (f"%{recherche}%", f"%{recherche}%"))
        else:
            cursor.execute("SELECT * FROM livres")
        return cursor.fetchall()  # Retourne une liste de livres
    return []


# 2. GESTION DES TRANSACTIONS & SOLDE
def enregistrer_transaction(matricule, id_livre, type_action, montant):
    # type_action = 'VENTE' ou 'EMPRUNT'
    conn = creer_connexion()
    if conn:
        cursor = conn.cursor()
        try:
            # 1. Enregistrer dans l'historique
            sql_trans = "INSERT INTO transactions (membre_matricule, livre_id, type_action, montant) VALUES (%s, %s, %s, %s)"
            cursor.execute(sql_trans, (matricule, id_livre, type_action, montant))

            # 2. Mettre à jour le stock et les compteurs
            if type_action == 'VENTE':
                sql_update = "UPDATE livres SET stock = stock - 1, nb_vends = nb_vends + 1 WHERE id = %s"
            else:  # EMPRUNT
                sql_update = "UPDATE livres SET stock = stock - 1, nb_emprunt = nb_emprunt + 1 WHERE id = %s"

            cursor.execute(sql_update, (id_livre,))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Erreur Transaction : {e}")
            conn.rollback()
            return False
    return False


def get_solde_bibliotheque():
    conn = creer_connexion()
    if conn:
        cursor = conn.cursor()
        # Calcule le total : (Prix du livre * Nombre vendus) pour tous les livres
        cursor.execute("SELECT SUM(prix_vente * nb_vends) FROM livres")
        result = cursor.fetchone()
        conn.close()
        return result[0] if result[0] else 0.0
    return 0.0


def verifier_membre_par_matricule(matricule):
    conn = creer_connexion()
    cursor = conn.cursor()
    cursor.execute("SELECT nom, prenom FROM membre WHERE matricule = %s", (matricule,))
    res = cursor.fetchone()
    conn.close()
    return res


def effectuer_transaction_groupee(matricule, panier, type_action):
    """
    Traite plusieurs articles d'un coup.
    panier: liste de tuples (id_livre, qte, prix_vente_unitaire)
    type_action: 'VENTE', 'EMPRUNT' ou 'RETOUR'
    """
    conn = creer_connexion()
    if not conn:
        return False

    cursor = conn.cursor()
    total_facture = 0

    try:
        for id_livre,titre, qte, prix_u in panier:
            # --- LOGIQUE DE PRIX ---
            # Si c'est un emprunt, le prix est divisé par 2
            prix_final = float(prix_u)
            if type_action == 'EMPRUNT':
                prix_final = prix_final / 2

            montant_ligne = prix_final * qte
            total_facture += montant_ligne

            # 1. Insertion dans la table transactions
            sql_trans = """INSERT INTO transactions (membre_matricule, livres_id, type_action, montant) 
                           VALUES (%s, %s, %s, %s)"""
            cursor.execute(sql_trans, (matricule, id_livre, type_action, montant_ligne))

            # 2. Mise à jour des stocks et des compteurs (pour le solde)
            if type_action == 'VENTE':
                sql_update = """UPDATE livres SET stock = stock - %s, 
                                nb_vends = nb_vends + %s WHERE id = %s"""
                cursor.execute(sql_update, (qte, qte, id_livre))

            elif type_action == 'EMPRUNT':
                sql_update = """UPDATE livres SET stock = stock - %s, 
                                nb_emprunt = nb_emprunt + %s WHERE id = %s"""
                cursor.execute(sql_update, (qte, qte, id_livre))

            elif type_action == 'RETOUR':
                sql_update = "UPDATE livres SET stock = stock + %s WHERE id = %s"
                cursor.execute(sql_update, (qte, id_livre))

        # 3. Validation de toutes les opérations
        conn.commit()

        # 4. Génération de la facture (Appel vers utils.py)
        # On passe le panier et le total calculé
        generer_facture(matricule, panier, total_facture, type_action)

        return True

    except Exception as e:
        print(f"Erreur lors de la transaction groupée : {e}")
        conn.rollback()
        return False
    finally:
        conn.close()


def recuperer_utilisateurs():
    conn = creer_connexion()
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT identifiant, role FROM Utilisateurs")
        rows = cursor.fetchall()
        conn.close()
        return rows
def modifier_livre_db(id_livre, titre, auteur, stock, prix):
    conn = creer_connexion()
    if conn:
        try:
            cursor = conn.cursor()
            sql = """UPDATE livres 
                     SET titre = %s, auteur = %s, stock = %s, prix_vente = %s 
                     WHERE id = %s"""
            cursor.execute(sql, (titre, auteur, stock, prix, id_livre))
            conn.commit()
            return True
        except Exception as e:
            print(f"Erreur modification livre : {e}")
            return False
        finally:
            conn.close()
    return False


def obtenir_stats_sexe():
    try:
        conn = creer_connexion()
        cursor = conn.cursor()
        # On récupère le compte groupé par sexe
        cursor.execute("SELECT sexe, COUNT(*) FROM membre GROUP BY sexe")
        resultats = cursor.fetchall()
        conn.close()

        # On transforme ça en dictionnaire pour Python
        # Exemple : {'Masculin': 10, 'Féminin': 15}
        return {sexe: total for sexe, total in resultats}
    except Exception as e:
        print(f"Erreur stats : {e}")
        return {}


def verifier_alertes_critiques():
    try:
        conn = creer_connexion()
        cursor = conn.cursor()

        # 1. Livres en rupture (stock < 5)
        cursor.execute("SELECT titre, stock FROM livres WHERE stock < 5")
        stocks = cursor.fetchall()

        # 2. Retards (Date de retour dépassée et livre non rendu)
        # On suppose une table 'emprunts' avec 'date_retour' et 'statut'
        cursor.execute("""
            SELECT m.nom, l.titre 
            FROM emprunts e
            JOIN membre m ON e.id_membre = m.matricule
            JOIN livres l ON e.id_livre = l.id
            WHERE e.date_retour_prevue < CURDATE() AND e.statut = 'en cours'
        """)
        retards = cursor.fetchall()

        conn.close()
        return stocks, retards
    except Exception as e:
        print(f"Erreur scan alertes : {e}")
        return [], []

def obtenir_top_livres():
    try:
        conn = creer_connexion()
        cursor = conn.cursor()
        # On joint la table livres pour avoir les titres au lieu des IDs
        query = """
            SELECT l.titre, SUM(t.montant) as total 
            FROM transactions t
            JOIN livres l ON t.livres_id = l.id
            GROUP BY l.titre
            ORDER BY total DESC
            LIMIT 5
        """
        cursor.execute(query)
        res = cursor.fetchall()
        conn.close()
        return res # Retourne une liste de tuples [('Titre', 12), ...]
    except:
        return []


def enregistrer_emprunt(matricule, id_livre, duree_jours=14):
    from datetime import datetime, timedelta
    date_sortie = datetime.now().date()
    date_prevue = date_sortie + timedelta(days=duree_jours)

    try:
        conn = creer_connexion()
        cursor = conn.cursor()
        sql = "INSERT INTO emprunts (id_membre, id_livre, date_sortie, date_retour_prevue) VALUES (%s, %s, %s, %s)"
        cursor.execute(sql, (matricule, id_livre, date_sortie, date_prevue))

        # Très important : On diminue le stock du livre
        cursor.execute("UPDATE livres SET stock = stock - 1 WHERE id = %s", (id_livre,))

        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Erreur emprunt : {e}")
        return False


creer_connexion()