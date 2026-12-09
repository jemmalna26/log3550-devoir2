# Tests automatiques de l'API (base de test séparée, en mémoire)
import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

from app.database import get_session
from app.main import app

# Livre utilisé dans les tests
LIVRE = {
    "titre": "Gouverneurs de la rosée",
    "auteur": "Jacques Roumain",
    "annee": 1944,
    "categorie": "roman",
    "isbn": "9780000000001",
}


@pytest.fixture(name="client")
def client_fixture():
    """Client de test relié à une base SQLite en mémoire, vide au début de chaque test."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)

    def get_session_test():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = get_session_test
    client = TestClient(app)
    yield client
    app.dependency_overrides.clear()


def creer_livre(client, **modifications):
    """Raccourci : envoie un POST /livres avec le livre de test (éventuellement modifié)."""
    return client.post("/livres", json={**LIVRE, **modifications})


def test_sante(client):
    reponse = client.get("/sante")
    assert reponse.status_code == 200
    assert reponse.json() == {"statut": "ok"}


def test_creer_livre(client):
    reponse = creer_livre(client)
    assert reponse.status_code == 201
    livre = reponse.json()
    assert livre["id"] is not None
    assert livre["titre"] == LIVRE["titre"]
    assert livre["disponible"] is True
    assert reponse.headers["location"] == f"/livres/{livre['id']}"


def test_lire_livre(client):
    id = creer_livre(client).json()["id"]
    reponse = client.get(f"/livres/{id}")
    assert reponse.status_code == 200
    assert reponse.json()["auteur"] == "Jacques Roumain"


def test_liste_filtree(client):
    creer_livre(client)
    creer_livre(client, titre="Une brève histoire du temps", auteur="Stephen Hawking",
                annee=1988, categorie="science", isbn=None)

    reponse = client.get("/livres", params={"categorie": "science"})
    assert reponse.status_code == 200
    assert len(reponse.json()) == 1
    assert reponse.json()[0]["auteur"] == "Stephen Hawking"

    reponse = client.get("/livres", params={"q": "roumain"})
    assert len(reponse.json()) == 1


def test_limite_maximale_100(client):
    reponse = client.get("/livres", params={"limit": 500})
    assert reponse.status_code == 422


def test_remplacer_livre_put(client):
    id = creer_livre(client).json()["id"]
    nouveau = {"titre": "Les Arbres musiciens", "auteur": "Jacques Stephen Alexis",
               "annee": 1957, "categorie": "roman"}
    reponse = client.put(f"/livres/{id}", json=nouveau)
    assert reponse.status_code == 200
    assert reponse.json()["titre"] == "Les Arbres musiciens"
    assert reponse.json()["isbn"] is None  # remplacement complet


def test_modifier_livre_patch(client):
    id = creer_livre(client).json()["id"]
    reponse = client.patch(f"/livres/{id}", json={"disponible": False})
    assert reponse.status_code == 200
    assert reponse.json()["disponible"] is False
    assert reponse.json()["titre"] == LIVRE["titre"]  # le reste ne change pas


def test_supprimer_livre(client):
    id = creer_livre(client).json()["id"]
    reponse = client.delete(f"/livres/{id}")
    assert reponse.status_code == 204
    assert client.get(f"/livres/{id}").status_code == 404


def test_livre_absent_404(client):
    reponse = client.get("/livres/999")
    assert reponse.status_code == 404
    assert "999" in reponse.json()["detail"]


def test_validation_422(client):
    reponse = creer_livre(client, titre="A", annee=3000)
    assert reponse.status_code == 422
    champs_en_erreur = [erreur["loc"][-1] for erreur in reponse.json()["detail"]]
    assert "titre" in champs_en_erreur
    assert "annee" in champs_en_erreur


def test_isbn_en_double_409(client):
    creer_livre(client)
    reponse = creer_livre(client, titre="Un autre titre")
    assert reponse.status_code == 409