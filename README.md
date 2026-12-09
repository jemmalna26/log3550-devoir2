# API Bibliothèque : backend FastAPI

Devoir 2 du cours LOG3550 Développement web (ISTEAH), travail individuel.

## Description

Backend de l'application de bibliothèque du devoir 1 : une API REST écrite avec FastAPI qui gère des livres. Les livres sont validés avec Pydantic, enregistrés dans une base SQLite (SQLModel) et l'API est testée automatiquement avec pytest. Le frontend du devoir 1 (dossier `frontend`) a été modifié pour lire, ajouter et supprimer les livres par l'API avec `fetch`.

## Structure du projet

```
devoir2/
  app/
    __init__.py
    main.py          (application, CORS, routeurs, démarrage)
    database.py      (moteur SQLite, session, livres de départ)
    models.py        (table Livre et catégories)
    schemas.py       (LivreCreate, LivreUpdate, LivreRead)
    routers/
      livres.py      (routes /livres)
  tests/
    test_livres.py   (11 tests pytest)
  frontend/          (catalogue du devoir 1, relié à l'API)
  captures/          (captures d'écran numérotées)
  requirements.txt
  README.md
```

## Installation

1. Ouvrir un terminal dans le dossier `devoir2`.
2. Créer l'environnement virtuel : `python -m venv .venv`
3. L'activer (Windows PowerShell) : `.venv\Scripts\Activate.ps1`
4. Installer les paquets : `pip install -r requirements.txt`

## Lancer l'API

```
uvicorn app.main:app --reload
```

L'API tourne sur http://127.0.0.1:8000 et la documentation Swagger est sur http://127.0.0.1:8000/docs. La base `bibliotheque.db` est créée au premier démarrage, avec 8 livres de départ.

## Lancer le frontend

Dans un deuxième terminal :

```
cd frontend
python -m http.server 5500 --bind 127.0.0.1
```

Puis ouvrir **http://127.0.0.1:5500** dans le navigateur. Il faut utiliser exactement cette adresse (et pas `localhost`), car c'est la seule origine autorisée par le CORS.

## Lancer les tests

```
pytest -v
```

Les 11 tests utilisent une base SQLite en mémoire, séparée de `bibliotheque.db`.

## Points d'accès

| Méthode | Adresse | Rôle | Codes |
|---|---|---|---|
| GET | /sante | Vérifier que l'API fonctionne | 200 |
| GET | /livres | Lister (filtres `q`, `categorie`, `disponible`, pagination `skip` et `limit`, 100 au maximum) | 200, 422 |
| GET | /livres/{id} | Lire un livre | 200, 404 |
| POST | /livres | Ajouter un livre (en-tête `Location`) | 201, 409, 422 |
| PUT | /livres/{id} | Remplacer un livre | 200, 404, 409, 422 |
| PATCH | /livres/{id} | Modifier une partie d'un livre | 200, 404, 409, 422 |
| DELETE | /livres/{id} | Supprimer un livre | 204, 404 |

Règles de validation : titre et auteur de 2 à 200 caractères, année entre 1450 et l'année en cours, catégorie parmi roman, science, histoire, informatique ou autre, ISBN de 10 ou 13 chiffres (facultatif et unique).

## Choix de conception

- **Un routeur** (`routers/livres.py`) regroupe toutes les routes des livres, branché dans `main.py`.
- **Des fonctions d'aide** (`trouver_livre`, `enregistrer`) évitent de répéter le code du 404 et du 409.
- **L'unicité de l'ISBN** est garantie par la base de données (`unique=True`, donc un index unique). Le code attrape l'erreur `IntegrityError` et la transforme en 409.
- **La session** est fournie par une dépendance (`Depends(get_session)`) et fermée automatiquement après chaque requête.
- **Les livres de départ** ne sont ajoutés que si la table est vide.
- **Le CORS** autorise uniquement l'origine du frontend (`http://127.0.0.1:5500`), sans astérisque.
- **Le frontend** affiche « Chargement des livres… » pendant l'attente et un message d'erreur si l'API est arrêtée.

## Réponses aux questions d'explication

### Rôle de FastAPI, d'Uvicorn et de Pydantic, et pourquoi séparer le modèle et les schémas

FastAPI est le framework : il permet de déclarer les routes (comme `/livres`) et génère automatiquement la documentation `/docs`. Uvicorn est le serveur : il écoute les requêtes HTTP du navigateur et les transmet à l'application FastAPI. Pydantic vérifie les données reçues et envoyées d'après les types et les règles déclarés (longueur du titre, année, ISBN) et produit les erreurs 422.
On sépare le modèle de base de données (`Livre`, qui décrit comment les livres sont rangés dans SQLite) des schémas d'échange (`LivreCreate`, `LivreUpdate`, `LivreRead`, qui décrivent ce que le client envoie et reçoit). Ainsi, le client ne peut pas fournir l'`id` (c'est la base qui le génère), `LivreUpdate` rend tous les champs facultatifs, et on peut changer la base sans changer ce que l'API montre.

### Format de l'erreur 422

Quand les données envoyées ne respectent pas les règles, FastAPI répond 422 avec un JSON qui contient une liste `detail`. Chaque erreur de la liste contient : `type` (le code de la règle violée, comme `string_too_short`), `loc` (l'endroit de l'erreur, par exemple `["body", "titre"]`), `msg` (le message lisible), `input` (la valeur reçue) et parfois `ctx` (des détails, comme `min_length`). Un livre avec plusieurs erreurs produit plusieurs éléments dans la liste. Les captures 02 et 03 montrent deux exemples : un titre trop court et une année dans le futur.

### Différence entre PUT et PATCH, et idempotence

PUT remplace le livre en entier : le client envoie tous les champs, et un champ facultatif absent (comme `isbn`) revient à sa valeur par défaut. PATCH modifie seulement les champs envoyés et laisse les autres intacts (j'utilise `exclude_unset=True`).
Une opération est idempotente si la répéter donne le même état final qu'une seule fois. PUT l'est : renvoyer le même corps donne toujours le même livre. DELETE l'est aussi : après le premier appel le livre n'existe plus, et les appels suivants (404) ne changent plus rien. POST ne l'est pas : chaque envoi crée un nouveau livre avec un nouvel `id` (seul l'ISBN unique empêche un doublon).

## Difficultés rencontrées

- **Activation de l'environnement virtuel** : Windows bloquait le script `Activate.ps1`. J'ai autorisé les scripts pour mon compte avec `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.
- **Fichier non enregistré** : uvicorn affichait « Attribute "app" not found » parce que `main.py` n'était pas enregistré (point blanc sur l'onglet). Je vérifie maintenant avant de lancer.
- **Route GET /livres disparue (erreur 405)** : en ajoutant la documentation des erreurs, j'ai remplacé par erreur le décorateur de la liste. Les tests l'ont détecté, et la page `/docs` ouverte depuis longtemps montrait encore l'ancienne version (rechargement avec Ctrl + F5).
- **CORS et `file:///`** : ouverte en double-cliquant sur `index.html`, la page n'a pas d'origine utilisable. J'ai servi le frontend avec `python -m http.server 5500`.
- **Commit oublié** : j'avais tapé `git commit` sans `git add .` avant, donc rien n'était enregistré.

## Dépôt Git

https://github.com/jemmalna26/log3550-devoir2

## Captures d'écran

1. Swagger (`/docs`) avec tous les points d'accès : `captures/01-swagger.png`
2. Erreur 422, titre trop court : `captures/02-erreur-422-titre.png`
3. Erreur 422, année dans le futur : `captures/03-erreur-422-annee.png`
4. Tests pytest au vert : `captures/04-pytest.png`
5. Catalogue alimenté par l'API : `captures/05-catalogue-api.png`
6. Requête POST dans l'onglet Réseau : `captures/06-onglet-reseau-post.png`

## Sources et outils utilisés

- **Éditeur et versionnement** : Visual Studio Code, Git, GitHub.
- **Navigateur** : Microsoft Edge (page Swagger `/docs` et outils de développement).
- **Bibliothèques** : FastAPI, Uvicorn, SQLModel, Pydantic, pytest, httpx.
- **Outil d'assistance (IA)** : j'ai utilisé Claude (Anthropic). Il m'a expliqué certaines notions et proposé des exemples de code que j'ai tapés, testés et corrigés en cas d'erreur. Je m'engage à pouvoir expliquer chaque partie du code.