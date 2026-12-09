# Connexion à la base de données SQLite et livres de départ
from sqlmodel import Session, SQLModel, create_engine, select

from app.models import Categorie, Livre

# Adresse de la base : un fichier bibliotheque.db dans le dossier du projet
DATABASE_URL = "sqlite:///./bibliotheque.db"

# Le moteur : l'objet qui communique avec la base de données
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

# Livres ajoutés automatiquement au premier démarrage
LIVRES_DE_DEPART = [
    {"titre": "Gouverneurs de la rosée", "auteur": "Jacques Roumain", "annee": 1944,
     "categorie": Categorie.roman, "isbn": "9780000000010"},
    {"titre": "Compère Général Soleil", "auteur": "Jacques Stephen Alexis", "annee": 1955,
     "categorie": Categorie.roman, "isbn": "9780000000027"},
    {"titre": "Les Arbres musiciens", "auteur": "Jacques Stephen Alexis", "annee": 1957,
     "categorie": Categorie.roman},
    {"titre": "L'Odeur du café", "auteur": "Dany Laferrière", "annee": 1991,
     "categorie": Categorie.roman, "isbn": "9780000000034", "disponible": False},
    {"titre": "Ainsi parla l'oncle", "auteur": "Jean Price-Mars", "annee": 1928,
     "categorie": Categorie.autre, "isbn": "9780000000041"},
    {"titre": "Les Jacobins noirs", "auteur": "C. L. R. James", "annee": 1938,
     "categorie": Categorie.histoire, "isbn": "9780000000058"},
    {"titre": "Une brève histoire du temps", "auteur": "Stephen Hawking", "annee": 1988,
     "categorie": Categorie.science, "isbn": "9780000000065"},
    {"titre": "Le langage C", "auteur": "Brian Kernighan et Dennis Ritchie", "annee": 1978,
     "categorie": Categorie.informatique, "disponible": False},
]


def creer_tables():
    """Crée les tables dans la base si elles n'existent pas encore."""
    SQLModel.metadata.create_all(engine)


def charger_livres_depart():
    """Ajoute les livres de départ seulement si la table est vide."""
    with Session(engine) as session:
        premier_livre = session.exec(select(Livre)).first()
        if premier_livre is None:
            for donnees in LIVRES_DE_DEPART:
                session.add(Livre(**donnees))
            session.commit()


def get_session():
    """Fournit une session à chaque requête, puis la ferme automatiquement."""
    with Session(engine) as session:
        yield session