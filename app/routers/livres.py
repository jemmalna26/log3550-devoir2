# Routes (points d'accès) pour gérer les livres
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, col, or_, select

from app.database import get_session
from app.models import Categorie, Livre
from app.schemas import LivreCreate, LivreRead

router = APIRouter(prefix="/livres", tags=["Livres"])


def trouver_livre(session: Session, id: int) -> Livre:
    """Cherche un livre par son id, ou renvoie une erreur 404."""
    livre = session.get(Livre, id)
    if livre is None:
        raise HTTPException(status_code=404, detail=f"Aucun livre avec l'id {id}")
    return livre


def enregistrer(session: Session, livre: Livre) -> Livre:
    """Enregistre le livre dans la base, ou renvoie 409 si l'ISBN existe déjà."""
    session.add(livre)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(status_code=409, detail="Un livre avec cet ISBN existe déjà")
    session.refresh(livre)
    return livre


@router.get("", response_model=list[LivreRead], summary="Lister les livres")
def lister_livres(
    q: str | None = Query(default=None, description="Texte cherché dans le titre ou l'auteur"),
    categorie: Categorie | None = Query(default=None, description="Filtrer par catégorie"),
    disponible: bool | None = Query(default=None, description="Filtrer par disponibilité"),
    skip: int = Query(default=0, ge=0, description="Nombre de livres à sauter (pagination)"),
    limit: int = Query(default=20, ge=1, le=100, description="Nombre maximum de livres renvoyés (100 au plus)"),
    session: Session = Depends(get_session),
):
    """Renvoie la liste des livres, avec des filtres facultatifs et une pagination."""
    requete = select(Livre)
    if q:
        requete = requete.where(or_(col(Livre.titre).contains(q), col(Livre.auteur).contains(q)))
    if categorie is not None:
        requete = requete.where(Livre.categorie == categorie)
    if disponible is not None:
        requete = requete.where(Livre.disponible == disponible)
    requete = requete.offset(skip).limit(limit)
    return session.exec(requete).all()


@router.get("/{id}", response_model=LivreRead, summary="Lire un livre")
def lire_livre(id: int, session: Session = Depends(get_session)):
    """Renvoie un livre à partir de son identifiant (404 s'il n'existe pas)."""
    return trouver_livre(session, id)


@router.post("", response_model=LivreRead, status_code=status.HTTP_201_CREATED, summary="Ajouter un livre")
def creer_livre(donnees: LivreCreate, response: Response, session: Session = Depends(get_session)):
    """Crée un livre. L'identifiant est généré par la base (409 si l'ISBN existe déjà)."""
    livre = Livre(**donnees.model_dump())
    livre = enregistrer(session, livre)
    response.headers["Location"] = f"/livres/{livre.id}"
    return livre