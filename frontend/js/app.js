// Adresse de l'API (backend FastAPI du devoir 2)
const API_URL = "http://127.0.0.1:8000";

// Éléments de la page utilisés par le script
const champRecherche = document.getElementById("recherche");
const compteur = document.getElementById("compteur");
const filtreCategorie = document.getElementById("filtre-categorie");
const filtreDispo = document.getElementById("filtre-dispo");
const choixTri = document.getElementById("tri");
const formulaire = document.getElementById("formulaire-ajout");
const boutonReinitialiser = document.getElementById("btn-reinitialiser");
const etatApi = document.getElementById("etat-api");
const erreurFormulaire = document.getElementById("erreur-formulaire");
const listeLivres = document.getElementById("liste-livres");

// Liste des livres reçus de l'API (vide au départ)
let livres = [];

// Affiche un message d'état au-dessus du catalogue (en rouge si c'est une erreur).
function afficherEtat(message, estErreur) {
  etatApi.textContent = message;
  etatApi.className = estErreur ? "erreur" : "";
}

// Transforme la réponse d'erreur de l'API en message lisible.
async function messageErreurApi(reponse) {
  const donnees = await reponse.json();
  if (typeof donnees.detail === "string") {
    return donnees.detail; // erreurs 404 et 409 : un simple texte
  }
  const messages = donnees.detail.map(function (erreur) {
    return erreur.msg;
  });
  return "Données refusées par l'API : " + messages.join(" ; "); // erreur 422 : une liste
}

// Demande la liste des livres à l'API (GET /livres), puis l'affiche.
async function chargerLivres() {
  afficherEtat("Chargement des livres…", false);
  try {
    const reponse = await fetch(API_URL + "/livres?limit=100");
    if (!reponse.ok) {
      throw new Error("Code " + reponse.status);
    }
    livres = await reponse.json();
    afficherEtat("", false);
    mettreAJourAffichage();
  } catch (erreur) {
    livres = [];
    listeLivres.innerHTML = "";
    compteur.textContent = "";
    afficherEtat("Impossible de charger les livres : l'API ne répond pas. Vérifiez que le serveur est démarré.", true);
  }
}

// Crée la carte d'un livre : titre, auteur, étiquette d'état et bouton Supprimer.
function creerCarte(livre) {
  const carte = document.createElement("article");
  carte.className = "carte";

  const titre = document.createElement("h3");
  titre.textContent = livre.titre;

  const auteur = document.createElement("p");
  auteur.textContent = livre.auteur + " (" + livre.annee + ")";

  const etiquette = document.createElement("span");
  etiquette.className = livre.disponible ? "etiquette etiquette-dispo" : "etiquette etiquette-emprunte";
  etiquette.textContent = livre.disponible ? "Disponible" : "Emprunté";

  const boutonSupprimer = document.createElement("button");
  boutonSupprimer.type = "button";
  boutonSupprimer.className = "bouton-supprimer";
  boutonSupprimer.textContent = "Supprimer";
  boutonSupprimer.setAttribute("aria-label", "Supprimer le livre " + livre.titre);
  boutonSupprimer.addEventListener("click", function () {
    supprimerLivre(livre);
  });

  carte.append(titre, auteur, etiquette, boutonSupprimer);
  return carte;
}

// Vide la liste affichée, puis ajoute une carte par livre.
function afficherLivres(livres) {
  listeLivres.innerHTML = "";
  livres.forEach(function (livre) {
    listeLivres.appendChild(creerCarte(livre));
  });
}

// Met un texte en minuscules et retire les accents, pour comparer sans tenir compte de la casse ni des accents.
function normaliser(texte) {
  return texte.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
}

// Vrai si le texte cherché se trouve dans le titre ou dans l'auteur.
function livreCorrespond(livre, recherche) {
  const texte = normaliser(livre.titre + " " + livre.auteur);
  return texte.includes(normaliser(recherche));
}

// Vrai si le livre respecte les trois critères à la fois : recherche, catégorie et disponibilité.
function livrePasseLesFiltres(livre) {
  const categorieOk = filtreCategorie.value === "" || livre.categorie === filtreCategorie.value;
  const dispoOk = !filtreDispo.checked || livre.disponible;
  return categorieOk && dispoOk && livreCorrespond(livre, champRecherche.value);
}

// Trie les livres selon le choix de l'utilisateur : titre ou année, croissant ou décroissant.
function trierLivres(livres) {
  const morceaux = choixTri.value.split("-");
  const champ = morceaux[0];
  const sens = morceaux[1] === "asc" ? 1 : -1;

  return livres.sort(function (a, b) {
    if (champ === "titre") {
      return a.titre.localeCompare(b.titre, "fr") * sens;
    }
    return (a.annee - b.annee) * sens;
  });
}

// Applique les filtres et le tri, puis réaffiche la liste et met à jour le compteur.
function mettreAJourAffichage() {
  const resultats = trierLivres(livres.filter(livrePasseLesFiltres));

  afficherLivres(resultats);

  if (resultats.length === 0) {
    compteur.textContent = "Aucun livre ne correspond à votre recherche.";
  } else {
    compteur.textContent = resultats.length + (resultats.length === 1 ? " livre trouvé" : " livres trouvés");
  }
}

function afficherErreur(idChamp, message) {
  document.getElementById("erreur-" + idChamp).textContent = message;
  document.getElementById(idChamp).setAttribute("aria-invalid", message === "" ? "false" : "true");
}

// Vérifie les champs, affiche les messages d'erreur et renvoie vrai si tout est valide.
function validerFormulaire() {
  const anneeCourante = new Date().getFullYear();
  const titre = document.getElementById("titre").value.trim();
  const auteur = document.getElementById("auteur").value.trim();
  const annee = Number(document.getElementById("annee").value);
  const categorie = document.getElementById("categorie").value;

  const erreurs = {
    titre: titre.length < 2 ? "Le titre est obligatoire (au moins 2 caractères)." : "",
    auteur: auteur.length < 2 ? "L'auteur est obligatoire (au moins 2 caractères)." : "",
    annee: annee < 1450 || annee > anneeCourante ? "L'année doit être comprise entre 1450 et " + anneeCourante + "." : "",
    categorie: categorie === "" ? "Veuillez choisir une catégorie." : ""
  };

  Object.keys(erreurs).forEach(function (champ) {
    afficherErreur(champ, erreurs[champ]);
  });

  return Object.values(erreurs).every(function (message) {
    return message === "";
  });
}

// Envoie le nouveau livre à l'API (POST /livres), puis l'ajoute à l'affichage.
async function ajouterLivre(evenement) {
  evenement.preventDefault();
  erreurFormulaire.textContent = "";
  if (!validerFormulaire()) {
    return;
  }

  // Pas d'id : c'est la base de données qui le génère.
  const nouveauLivre = {
    titre: document.getElementById("titre").value.trim(),
    auteur: document.getElementById("auteur").value.trim(),
    annee: Number(document.getElementById("annee").value),
    categorie: document.getElementById("categorie").value,
    disponible: document.getElementById("disponible").checked
  };

  try {
    const reponse = await fetch(API_URL + "/livres", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(nouveauLivre)
    });
    if (!reponse.ok) {
      erreurFormulaire.textContent = await messageErreurApi(reponse);
      return;
    }
    const livreCree = await reponse.json();
    livres.push(livreCree);
    formulaire.reset();
    mettreAJourAffichage();
  } catch (erreur) {
    erreurFormulaire.textContent = "Impossible d'ajouter le livre : l'API ne répond pas.";
  }
}

// Supprime un livre par l'API (DELETE /livres/{id}) après confirmation.
async function supprimerLivre(livre) {
  if (!confirm("Supprimer le livre « " + livre.titre + " » ?")) {
    return;
  }

  try {
    const reponse = await fetch(API_URL + "/livres/" + livre.id, { method: "DELETE" });
    if (reponse.status !== 204 && reponse.status !== 404) {
      afficherEtat(await messageErreurApi(reponse), true);
      return;
    }
    // 204 : supprimé ; 404 : il n'existait déjà plus. Dans les deux cas, on le retire de l'affichage.
    livres = livres.filter(function (autreLivre) {
      return autreLivre.id !== livre.id;
    });
    afficherEtat("", false);
    mettreAJourAffichage();
  } catch (erreur) {
    afficherEtat("Impossible de supprimer le livre : l'API ne répond pas.", true);
  }
}

// Vide la recherche et remet les filtres et le tri par défaut.
function reinitialiserFiltres() {
  champRecherche.value = "";
  filtreCategorie.value = "";
  filtreDispo.checked = false;
  choixTri.value = "titre-asc";
  mettreAJourAffichage();
}

// Chaque action de l'utilisateur met à jour l'affichage.
champRecherche.addEventListener("input", mettreAJourAffichage);
filtreCategorie.addEventListener("change", mettreAJourAffichage);
filtreDispo.addEventListener("change", mettreAJourAffichage);
choixTri.addEventListener("change", mettreAJourAffichage);
formulaire.addEventListener("submit", ajouterLivre);
boutonReinitialiser.addEventListener("click", reinitialiserFiltres);

// Au chargement de la page : on demande les livres à l'API.
chargerLivres();