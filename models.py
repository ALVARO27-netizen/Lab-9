"""Classes métier."""
import math


class Produit:
    def __init__(self, id, nom, prix):
        nom = nom.strip()
        prix = float(prix)
        if not nom:
            raise ValueError("Le nom du produit est obligatoire.")
        if not math.isfinite(prix) or prix < 0:
            raise ValueError("Le prix doit être un nombre positif ou nul.")
        self.id, self.nom, self.prix = id, nom, prix

    def __str__(self):
        return f"Produit #{self.id} : {self.nom} - {self.prix:.2f} DH"


class Client:
    def __init__(self, id, nom, email):
        nom, email = nom.strip(), email.strip()
        if not nom:
            raise ValueError("Le nom du client est obligatoire.")
        if "@" not in email:
            raise ValueError("Adresse email invalide.")
        self.id, self.nom, self.email = id, nom, email

    def __str__(self):
        return f"Client #{self.id} : {self.nom} <{self.email}>"
