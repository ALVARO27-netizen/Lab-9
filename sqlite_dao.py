"""Implémentation SQLite (base embarquée)."""
import sqlite3
from contextlib import contextmanager

from base_dao import BaseDAO, DAOError
from models import Client, Produit


class SQLiteDAO(BaseDAO):
    def __init__(self, chemin="boutique.db"):
        self.chemin = chemin
        with self._curseur() as cur:
            cur.execute("""CREATE TABLE IF NOT EXISTS produits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nom TEXT NOT NULL,
                prix REAL NOT NULL CHECK (prix >= 0))""")
            cur.execute("""CREATE TABLE IF NOT EXISTS clients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nom TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE COLLATE NOCASE)""")

    @contextmanager
    def _curseur(self):
        """Ouvre, valide ou annule, puis ferme toujours la connexion."""
        connexion = None
        try:
            connexion = sqlite3.connect(self.chemin)
            with connexion:  # commit ou rollback automatique
                yield connexion.cursor()
        except sqlite3.Error as e:
            raise DAOError(f"SQLite : {e}") from e
        finally:
            if connexion:
                connexion.close()

    def ajouter_produit(self, produit):
        with self._curseur() as cur:
            cur.execute("INSERT INTO produits (nom, prix) VALUES (?, ?)",
                        (produit.nom, produit.prix))
            produit.id = cur.lastrowid
        return produit

    def lister_produits(self):
        with self._curseur() as cur:
            cur.execute("SELECT id, nom, prix FROM produits ORDER BY id")
            return [Produit(*ligne) for ligne in cur.fetchall()]

    def modifier_prix(self, id_produit, prix):
        with self._curseur() as cur:
            cur.execute("UPDATE produits SET prix = ? WHERE id = ?",
                        (prix, id_produit))
            return cur.rowcount == 1

    def ajouter_client(self, client):
        with self._curseur() as cur:
            cur.execute("INSERT INTO clients (nom, email) VALUES (?, ?)",
                        (client.nom, client.email))
            client.id = cur.lastrowid
        return client

    def lister_clients(self):
        with self._curseur() as cur:
            cur.execute("SELECT id, nom, email FROM clients ORDER BY id")
            return [Client(*ligne) for ligne in cur.fetchall()]

    def rechercher_client_par_email(self, email):
        with self._curseur() as cur:
            cur.execute("SELECT id, nom, email FROM clients WHERE email = ?",
                        (email.strip(),))
            ligne = cur.fetchone()
            return Client(*ligne) if ligne else None
