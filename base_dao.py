"""Interface commune aux deux bases."""
from abc import ABC, abstractmethod


class DAOError(Exception):
    """Erreur de base de données, quel que soit le moteur."""


class BaseDAO(ABC):
    @abstractmethod
    def ajouter_produit(self, produit): ...

    @abstractmethod
    def lister_produits(self): ...

    @abstractmethod
    def modifier_prix(self, id_produit, prix): ...

    @abstractmethod
    def ajouter_client(self, client): ...

    @abstractmethod
    def lister_clients(self): ...

    @abstractmethod
    def rechercher_client_par_email(self, email): ...
