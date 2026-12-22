"""Implémentation MySQL (base distante)."""
import os
from contextlib import contextmanager

import mysql.connector
from mysql.connector.constants import ClientFlag

from base_dao import BaseDAO, DAOError
from models import Client, Produit


class MySQLDAO(BaseDAO):
    def __init__(self):
        self.config = {
            "host": os.getenv("MYSQL_HOST", "127.0.0.1"),
            "port": int(os.getenv("MYSQL_PORT", "3306")),
            "user": os.getenv("MYSQL_USER", "root"),
            "password": os.getenv("MYSQL_PASSWORD", ""),
            "connection_timeout": 5,
            # rowcount compte les lignes trouvées, même si le prix est inchangé
            "client_flags": [ClientFlag.FOUND_ROWS],
        }
        with self._curseur(base=None) as cur:
            cur.execute("CREATE DATABASE IF NOT EXISTS boutique "
                        "CHARACTER SET utf8mb4")
        with self._curseur() as cur:
            cur.execute("""CREATE TABLE IF NOT EXISTS produits (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nom VARCHAR(100) NOT NULL,
                prix DECIMAL(10,2) NOT NULL CHECK (prix >= 0))""")
            cur.execute("""CREATE TABLE IF NOT EXISTS clients (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nom VARCHAR(100) NOT NULL,
                email VARCHAR(150) NOT NULL UNIQUE)""")

    @contextmanager
    def _curseur(self, base="boutique"):
        connexion = None
        try:
            options = dict(self.config)
            if base:
                options["database"] = base
            connexion = mysql.connector.connect(**options)
            yield connexion.cursor()
            connexion.commit()
        except mysql.connector.Error as e:
            raise DAOError(f"MySQL : {e}") from e
        finally:
            if connexion:  # fermer sans commit annule la transaction
                connexion.close()

    def ajouter_produit(self, produit):
        with self._curseur() as cur:
            cur.execute("INSERT INTO produits (nom, prix) VALUES (%s, %s)",
                        (produit.nom, produit.prix))
            produit.id = cur.lastrowid
        return produit

    def lister_produits(self):
        with self._curseur() as cur:
            cur.execute("SELECT id, nom, prix FROM produits ORDER BY id")
            return [Produit(*ligne) for ligne in cur.fetchall()]

    def modifier_prix(self, id_produit, prix):
        with self._curseur() as cur:
            cur.execute("UPDATE produits SET prix = %s WHERE id = %s",
                        (prix, id_produit))
            return cur.rowcount == 1

    def ajouter_client(self, client):
        with self._curseur() as cur:
            cur.execute("INSERT INTO clients (nom, email) VALUES (%s, %s)",
                        (client.nom, client.email))
            client.id = cur.lastrowid
        return client

    def lister_clients(self):
        with self._curseur() as cur:
            cur.execute("SELECT id, nom, email FROM clients ORDER BY id")
            return [Client(*ligne) for ligne in cur.fetchall()]

    def rechercher_client_par_email(self, email):
        with self._curseur() as cur:
            cur.execute("SELECT id, nom, email FROM clients WHERE email = %s",
                        (email.strip(),))
            ligne = cur.fetchone()
            return Client(*ligne) if ligne else None
