# Connexion à la base de données SQLite
from sqlmodel import SQLModel, Session, create_engine

# Adresse de la base : un fichier bibliotheque.db dans le dossier du projet
DATABASE_URL = "sqlite:///./bibliotheque.db"

# Le moteur : l'objet qui communique avec la base de données
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})


def creer_tables():
    """Crée les tables dans la base si elles n'existent pas encore."""
    SQLModel.metadata.create_all(engine)


def get_session():
    """Fournit une session à chaque requête, puis la ferme automatiquement."""
    with Session(engine) as session:
        yield session