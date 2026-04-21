# 📚 Groupe7 Library

Système de gestion de bibliothèque complet avec interface graphique, gestion des membres, transactions, stock de livres, statistiques et récapitulatif vocal par intelligence artificielle.

---

## 🗂️ Table des matières

- [Aperçu](#aperçu)
- [Fonctionnalités](#fonctionnalités)
- [Architecture du projet](#architecture-du-projet)
- [Prérequis](#prérequis)
- [Installation](#installation)
- [Configuration](#configuration)
- [Utilisation](#utilisation)
- [Système de licences](#système-de-licences)
- [Sécurité](#sécurité)
- [Base de données](#base-de-données)

---

## Aperçu

**Groupe7 Library** est une application de bureau développée en Python avec `CustomTkinter`. Elle permet à une bibliothèque de gérer ses membres, son stock de livres, ses transactions (ventes et emprunts), et de visualiser ses statistiques — le tout depuis une interface moderne en mode clair/sombre.

---

## Fonctionnalités

### 👥 Gestion des membres
- Inscription avec capture photo via webcam
- Génération automatique d'un matricule unique (ex : `MEM-A82X`)
- Création d'une carte membre premium en format JPG et PDF (noir & or)
- Intégration d'un QR code personnel sur la carte
- Suppression de membre avec confirmation
- Validation des champs (âge, sexe, téléphone)

### 📖 Gestion du stock
- Ajout, modification et suppression de livres
- Recherche par titre ou auteur
- Suivi du stock en temps réel
- Alertes automatiques au démarrage pour les livres dont le stock est inférieur à 5

### 💳 Transactions
- Scan de carte membre via QR code (caméra)
- Système de panier multi-articles
- Deux types de transactions : **VENTE** (plein tarif) et **EMPRUNT** (50% du prix)
- Génération automatique d'une facture `.txt` à chaque transaction
- Affichage du solde total de la bibliothèque (réservé à l'administrateur)

### 📊 Statistiques
- Graphique camembert de la répartition Hommes / Femmes des membres
- Graphique en barres horizontales du Top 5 des livres les plus empruntés/vendus

### 🤖 Récapitulatif vocal (IA)
- Analyse des transactions via l'API **Gemini** (Google AI)
- Génération d'un résumé en français et lecture vocale via `gTTS` + `pygame`
- Fonctionnalité réservée aux administrateurs

### 🔔 Notifications système
- Fenêtre d'alertes automatique au lancement
- Signalement des livres en rupture de stock et des emprunts en retard

### 🔑 Gestion des sessions
- Écran de sélection de session avec tuiles utilisateurs
- Rôles : **ADMIN** (droits illimités) et **GESTIONNAIRE** (droits limités)
- Création et suppression de comptes protégées par codes secrets

---

## Architecture du projet

```
groupe7-library/
│
├── main.py               # Point d'entrée principal, menu de navigation
├── login.py              # Écran de sélection et gestion des sessions
├── Inscription.py        # Module d'inscription des membres (webcam, carte, QR)
├── transactions.py       # Module de ventes et d'emprunts
├── stock.py              # Gestion du stock de livres
├── statistiques.py       # Graphiques Matplotlib intégrés (membres & livres)
├── ai_manager.py         # Récapitulatif vocal via Gemini + gTTS
├── database.py           # Toutes les opérations MySQL
├── validations.py        # Validation des champs de formulaire
├── utils.py              # Génération PDF, factures, QR codes, ID machine
├── licence.py            # Système de licence avec clé machine
├── generateur_admin.py   # Outil console pour générer des clés client
│
├── cartes/               # Cartes membres générées (JPG + PDF)
├── factures/             # Factures de transactions (.txt)
├── photos/               # Photos des membres capturées
├── qrcodes/              # QR codes générés
│
├── logo.png              # Logo de l'application
├── logo.ico              # Icône de l'application
└── Farmhouse.otf         # Police utilisée pour les cartes membres
```

---

## Prérequis

- Python **3.9+**
- MySQL Server (WAMP, XAMPP ou installation standalone)
- Webcam (pour la capture photo et le scan QR)

---

## Installation

### 1. Cloner le projet

```bash
git clone https://github.com/votre-repo/groupe7-library.git
cd groupe7-library
```

### 2. Installer les dépendances Python

```bash
pip install customtkinter pillow opencv-python pyzbar mysql-connector-python \
            reportlab qrcode gtts pygame matplotlib google-genai
```

### 3. Démarrer MySQL

Assurez-vous que votre serveur MySQL est actif. La base de données `bibliotheque_db` et toutes les tables sont créées **automatiquement** au premier lancement.

> Paramètres par défaut : `host=localhost`, `user=root`, `password=""`  
> Pour changer ces paramètres, modifiez la fonction `creer_connexion()` dans `database.py` et la fonction `connect_db()` dans `stock.py`.

### 4. Lancer l'application

```bash
python main.py
```

---

## Configuration

### Clé API Gemini (Récapitulatif vocal)

Dans `ai_manager.py`, remplacez la clé par la vôtre :

```python
client = genai.Client(api_key="VOTRE_CLE_API_GEMINI")
```

Obtenez une clé sur [Google AI Studio](https://aistudio.google.com/).

### Codes secrets

Ces codes sont définis directement dans le code source. **Modifiez-les avant tout déploiement.**

| Fichier | Variable | Valeur par défaut | Utilisation |
|---|---|---|---|
| `login.py` | `master_code` | `ADMIN123` | Supprimer un compte utilisateur |
| `login.py` | `code_verif` | `SUPER2024` | Accorder les droits Admin |
| `utils.py` | `sel_secret` | `MA_BIBLIO_SECURE_2026` | Génération des clés de licence |

---

## Utilisation

### Première connexion

Au premier lancement, créez un compte depuis l'écran de sélection de session en cliquant sur **"+"**. Choisissez le rôle **ADMIN** en fournissant le code super admin.

### Rôles et accès

| Fonctionnalité | GESTIONNAIRE | ADMIN |
|---|:---:|:---:|
| Inscription membre | ✅ | ✅ |
| Transactions (vente/emprunt) | ✅ | ✅ |
| Suppression membre | ✅ | ✅ |
| Voir statistiques | ✅ | ✅ |
| Gestion du stock | ❌ | ✅ |
| Récapitulatif vocal IA | ❌ | ✅ |
| Voir le solde total | ❌ | ✅ |

### Générer une clé de licence pour un client

Depuis un terminal, lancez l'outil administrateur :

```bash
python generateur_admin.py
```

Collez l'ID machine du client (affiché dans la fenêtre d'activation) pour obtenir sa clé personnalisée.

---

## Système de licences

L'application intègre un système de protection par licence liée à la machine :

1. **Période d'essai** : 1 minute après le premier lancement (configurable dans `licence.py`)
2. **Activation** : L'utilisateur transmet son **ID Machine** à l'administrateur
3. **Génération** : L'admin utilise `generateur_admin.py` pour générer la clé correspondante
4. **Validation** : La clé est liée au SHA-256 de l'ID machine + un sel secret — elle ne fonctionne que sur cette machine

---

## Sécurité

> ⚠️ Ce projet est destiné à un usage en réseau local. Plusieurs points sont à renforcer pour un déploiement en production.

Points d'attention actuels :
- Les mots de passe utilisateurs sont stockés **en clair** dans la base de données — envisagez un hashage `bcrypt`
- Les codes secrets (ADMIN123, SUPER2024) sont en dur dans le code source — externalisez-les dans un fichier `.env`
- La clé API Gemini est en clair dans `ai_manager.py` — utilisez une variable d'environnement

```python
# Exemple : lire depuis l'environnement
import os
api_key = os.environ.get("GEMINI_API_KEY")
```

---

## Base de données

La base `bibliotheque_db` contient les tables suivantes, créées automatiquement :

| Table | Description |
|---|---|
| `membre` | Informations des membres inscrits |
| `livres` | Catalogue du stock de livres |
| `transactions` | Historique des ventes et emprunts |
| `emprunts` | Suivi des emprunts avec dates de retour |
| `utilisateurs` | Comptes de connexion (ADMIN / GESTIONNAIRE) |
| `licence` | Statut et dates de la licence logicielle |
| `ventes` | Table complémentaire de suivi des ventes |

---

## 👨‍💻 Auteurs

Projet développé par le **Groupe 7**.
