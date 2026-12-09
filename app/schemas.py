# Schémas d'échange : ce que le client envoie et ce que l'API renvoie
from datetime import date

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models import Categorie

# Règle de l'ISBN : exactement 10 chiffres ou exactement 13 chiffres
ISBN_REGEX = r"^([0-9]{10}|[0-9]{13})$"

# Exemple de livre affiché dans la page /docs
EXEMPLE_LIVRE = {
    "titre": "Gouverneurs de la rosée",
    "auteur": "Jacques Roumain",
    "annee": 1944,
    "categorie": "roman",
    "isbn": "9780000000001",
    "disponible": True,
}


def verifier_annee(annee):
    """Refuse une année située dans le futur."""
    annee_en_cours = date.today().year
    if annee is not None and annee > annee_en_cours:
        raise ValueError(f"L'année doit être au plus {annee_en_cours}")
    return annee


class LivreBase(BaseModel):
    """Champs communs à LivreCreate et LivreRead."""

    titre: str = Field(min_length=2, max_length=200, description="Titre du livre")
    auteur: str = Field(min_length=2, max_length=200, description="Nom de l'auteur")
    annee: int = Field(ge=1450, description="Année de publication (de 1450 à l'année en cours)")
    categorie: Categorie = Field(description="Catégorie du livre")
    isbn: str | None = Field(default=None, pattern=ISBN_REGEX, description="ISBN de 10 ou 13 chiffres (facultatif)")
    disponible: bool = Field(default=True, description="Le livre peut-il être emprunté ?")

    @field_validator("annee")
    @classmethod
    def annee_pas_dans_le_futur(cls, valeur):
        return verifier_annee(valeur)


class LivreCreate(LivreBase):
    """Données envoyées pour créer ou remplacer un livre (sans id)."""

    model_config = ConfigDict(json_schema_extra={"examples": [EXEMPLE_LIVRE]})


class LivreUpdate(BaseModel):
    """Modification partielle : tous les champs sont facultatifs."""

    titre: str | None = Field(default=None, min_length=2, max_length=200)
    auteur: str | None = Field(default=None, min_length=2, max_length=200)
    annee: int | None = Field(default=None, ge=1450)
    categorie: Categorie | None = None
    isbn: str | None = Field(default=None, pattern=ISBN_REGEX)
    disponible: bool | None = None

    model_config = ConfigDict(json_schema_extra={"examples": [{"disponible": False}]})

    @field_validator("annee")
    @classmethod
    def annee_pas_dans_le_futur(cls, valeur):
        return verifier_annee(valeur)



    @field_validator("titre", "auteur", "annee", "categorie", "disponible")
    @classmethod
    def pas_de_null(cls, valeur):
        if valeur is None:
            raise ValueError("Ce champ ne peut pas être null")
        return valeur    


class LivreRead(LivreBase):
    """Livre renvoyé par l'API, avec son identifiant."""

    id: int

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={"examples": [{"id": 1, **EXEMPLE_LIVRE}]},
    )