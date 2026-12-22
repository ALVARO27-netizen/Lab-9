"""Menu en ligne de commande pour tester les opérations."""
from base_dao import DAOError
from models import Client, Produit

MENU = """
1. Ajouter un produit        4. Ajouter un client
2. Lister les produits       5. Lister les clients
3. Modifier un prix          6. Rechercher un client par email
0. Quitter"""


def choisir_base():
    while True:
        choix = input("Base : 1) SQLite  2) MySQL  0) Quitter : ").strip()
        if choix == "0":
            return None
        try:
            if choix == "1":
                from sqlite_dao import SQLiteDAO
                return SQLiteDAO()
            if choix == "2":
                # importé ici : SQLite marche même sans le pilote MySQL
                from mysql_dao import MySQLDAO
                return MySQLDAO()
            print("Choix invalide.")
        except ImportError:
            print("Installez le pilote : pip install mysql-connector-python")
        except DAOError as e:
            print(f"Base non accessible. {e}")


def afficher(elements):
    if not elements:
        print("Aucun résultat.")
    for element in elements:
        print(element)


def executer(dao, choix):
    if choix == "1":
        produit = Produit(None, input("Nom : "), input("Prix : "))
        print("Ajouté :", dao.ajouter_produit(produit))
    elif choix == "2":
        afficher(dao.lister_produits())
    elif choix == "3":
        id_produit = int(input("Id du produit : "))
        # Produit sert ici à valider le nouveau prix
        prix = Produit(None, "validation", input("Nouveau prix : ")).prix
        trouve = dao.modifier_prix(id_produit, prix)
        print("Prix modifié." if trouve else "Produit introuvable.")
    elif choix == "4":
        client = Client(None, input("Nom : "), input("Email : "))
        print("Ajouté :", dao.ajouter_client(client))
    elif choix == "5":
        afficher(dao.lister_clients())
    elif choix == "6":
        client = dao.rechercher_client_par_email(input("Email : "))
        print(client or "Client introuvable.")
    else:
        print("Choix invalide.")


def main():
    try:
        dao = choisir_base()
        while dao:
            print(MENU)
            choix = input("Votre choix : ").strip()
            if choix == "0":
                break
            try:
                executer(dao, choix)
            except ValueError as e:
                print(f"Saisie invalide : {e}")
            except DAOError as e:
                print(f"Erreur : {e}")
    except (KeyboardInterrupt, EOFError):
        print()
    print("Au revoir.")


if __name__ == "__main__":
    main()
