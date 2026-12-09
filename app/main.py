# Point d'entrée de l'API de la bibliothèque
from fastapi import FastAPI

# Création de l'application FastAPI
app = FastAPI(
    title="API Bibliothèque",
    description="Backend du catalogue de livres (LOG3550, Devoir 2)",
    version="1.0.0",
)


@app.get("/sante")
def sante():
    """Vérifie que l'API fonctionne."""
    return {"statut": "ok"}