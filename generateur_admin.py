0import hashlib


def generer_cle_pour_client(machine_id):
    """
    Cette fonction doit être EXACTEMENT la même que celle dans utils.py
    pour que la clé corresponde.
    """
    sel_secret = "MA_BIBLIO_SECURE_2026"  # Le même grain de sel que dans ton code
    combinaison = machine_id + sel_secret
    cle_hash = hashlib.sha256(combinaison.encode()).hexdigest().upper()

    # On retourne le format XXXX-XXXX-XXXX
    return f"{cle_hash[:4]}-{cle_hash[4:8]}-{cle_hash[8:12]}"


# --- PETITE INTERFACE SIMPLE ---
print("=== GÉNÉRATEUR DE LICENCES (ADMIN) ===")
while True:
    id_client = input("\nCollez l'ID Machine du client (ou 'q' pour quitter) : ").strip()

    if id_client.lower() == 'q':
        break

    if id_client:
        cle_finale = generer_cle_pour_client(id_client)
        print(f"CLÉ À ENVOYER AU CLIENT : {cle_finale}")
    else:
        print("bErreur : L'ID ne peut pas être vide.")
