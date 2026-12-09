# Routes (points d'accès) pour gérer les livres
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, col, or_, select

from app.database import get_session
from app.models import Categorie, Livre
from app.schemas import LivreCreate, LivreRead, LivreUpdate

router = APIRouter(prefix="/livres", tags=["Livres"])


# Descriptions des erreurs, affichées dans /docs
ERREUR_404 = {404: {"description": "Livre introuvable",
                    "content": {"application/json": {"example": {"detail": "Aucun livre avec l'id 99"}}}}}
ERREUR_409 = {409: {"description": "ISBN déjà utilisé par un autre livre",
                    "content": {"application/json": {"example": {"detail": "Un livre avec cet ISBN existe déjà"}}}}}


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


@router.get("/{id}", response_model=LivreRead, summary="Lire un livre", responses=ERREUR_404)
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


@router.get("/{id}", response_model=LivreRead, summary="Lire un livre", responses=ERREUR_404)
def lire_livre(id: int, session: Session = Depends(get_session)):
    """Renvoie un livre à partir de son identifiant (404 s'il n'existe pas)."""
    return trouver_livre(session, id)


@router.post("", response_model=LivreRead, status_code=status.HTTP_201_CREATED, summary="Ajouter un livre", responses=ERREUR_409)
def creer_livre(donnees: LivreCreate, response: Response, session: Session = Depends(get_session)):
    """Crée un livre. L'identifiant est généré par la base (409 si l'ISBN existe déjà)."""
    livre = Livre(**donnees.model_dump())
    livre = enregistrer(session, livre)
    response.headers["Location"] = f"/livres/{livre.id}"
    return livre



@router.put("/{id}", response_model=LivreRead, summary="Remplacer un livre", responses={**ERREUR_404, **ERREUR_409})
def remplacer_livre(id: int, donnees: LivreCreate, session: Session = Depends(get_session)):
    """Remplace tous les champs d'un livre (404 s'il n'existe pas, 409 si l'ISBN est déjà pris)."""
    livre = trouver_livre(session, id)
    for champ, valeur in donnees.model_dump().items():
        setattr(livre, champ, valeur)
    return enregistrer(session, livre)


@router.patch("/{id}", response_model=LivreRead, summary="Modifier une partie d'un livre", responses={**ERREUR_404, **ERREUR_409})
def modifier_livre(id: int, donnees: LivreUpdate, session: Session = Depends(get_session)):
    """Modifie seulement les champs envoyés (404 s'il n'existe pas, 409 si l'ISBN est déjà pris)."""
    livre = trouver_livre(session, id)
    for champ, valeur in donnees.model_dump(exclude_unset=True).items():
        setattr(livre, champ, valeur)
    return enregistrer(session, livre)


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT, summary="Supprimer un livre", responses=ERREUR_404)
def supprimer_livre(id: int, session: Session = Depends(get_session)):
    """Supprime un livre (204 si réussi, 404 s'il n'existe pas)."""
    livre = trouver_livre(session, id)
    session.delete(livre)
    session.commit()
    