# Point d'entrée de l'API de la bibliothèque
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import models  # importé pour que la table Livre soit connue
from app.database import charger_livres_depart, creer_tables
from app.routers import livres


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Actions exécutées au démarrage et à l'arrêt de l'API."""
    creer_tables()  # au démarrage : création des tables si besoin
    charger_livres_depart()  # puis ajout des livres de départ si la table est vide
    yield  # l'API tourne et répond aux requêtes


# Création de l'application FastAPI
app = FastAPI(
    title="API Bibliothèque",
    description="Backend du catalogue de livres (LOG3550, Devoir 2)",
    version="1.0.0",
    lifespan=lifespan,
)

# Branchement des routes des livres
app.include_router(livres.router)


@app.get("/sante", tags=["Santé"], summary="Vérifier l'état de l'API")
def sante():
    """Renvoie {"statut": "ok"} si l'API fonctionne."""
    return {"statut": "ok"}