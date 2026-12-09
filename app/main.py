# Point d'entrée de l'API de la bibliothèque
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import models  # importé pour que la table Livre soit connue
from app.database import creer_tables


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Actions exécutées au démarrage et à l'arrêt de l'API."""
    creer_tables()  # au démarrage : création des tables si besoin
    yield  # l'API tourne et répond aux requêtes


# Création de l'application FastAPI
app = FastAPI(
    title="API Bibliothèque",
    description="Backend du catalogue de livres (LOG3550, Devoir 2)",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/sante")
def sante():
    """Vérifie que l'API fonctionne."""
    return {"statut": "ok"}