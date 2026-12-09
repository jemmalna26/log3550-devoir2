# Description de la table Livre dans la base de données
from enum import Enum

from sqlmodel import Field, SQLModel


class Categorie(str, Enum):
    """Liste des catégories autorisées pour un livre."""

    roman = "roman"
    science = "science"
    histoire = "histoire"
    informatique = "informatique"
    autre = "autre"


class Livre(SQLModel, table=True):
    """Table des livres enregistrés dans SQLite."""

    id: int | None = Field(default=None, primary_key=True)
    titre: str = Field(max_length=200)
    auteur: str = Field(max_length=200)
    annee: int
    categorie: Categorie
    isbn: str | None = Field(default=None, unique=True, index=True)
    disponible: bool = Field(default=True)