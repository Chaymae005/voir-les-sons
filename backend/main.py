"""
API « Voir les sons »

Lancement (depuis backend/, environnement virtuel activé) :
    python -m uvicorn main:app --reload --port 8000

Documentation interactive : http://localhost:8000/docs
"""
import sys
import traceback
from pathlib import Path

import matplotlib
matplotlib.use('Agg')   # dessiner sans ouvrir de fenêtre (on est sur un serveur)

# Rendre les fichiers de src/ importables
RACINE = Path(__file__).resolve().parent
sys.path.insert(0, str(RACINE / 'src'))

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

import alertes
from analyse import charger_modele
from moteur import analyser_fichier

TAILLE_MAX = 25 * 1024 * 1024   # 25 Mo

# Le modèle est chargé UNE SEULE FOIS, au démarrage du serveur
modele, fiche = charger_modele(str(RACINE / 'models'))

app = FastAPI(
    title="Voir les sons — API",
    description="Reconnaissance de sons environnementaux (ESC-50) avec restitution visuelle et textuelle.",
    version="1.0.0",
)

# Autorise le frontend React en développement (serveur Vite, port 5173)
app.add_middleware(
    CORSMiddleware,
    allow_origins=['http://localhost:5173', 'http://127.0.0.1:5173'],
    allow_methods=['*'],
    allow_headers=['*'],
)


@app.get('/api/sante')
def sante():
    """Vérifie que l'API fonctionne et décrit le modèle chargé."""
    return {
        'statut': 'ok',
        'methode': fiche['méthode'],
        'modele': fiche['modèle'],
        'precision': fiche['précision_validation_croisée'],
        'nb_classes': len(fiche['classes']),
        'seuil_alerte': alertes.SEUIL_ALERTE,
    }


@app.get('/api/classes')
def classes():
    """Les 50 classes avec leur nom français, leur famille et leur niveau d'alerte."""
    return [
        {'classe': c, 'nom': alertes.nom_fr(c), 'famille': alertes.famille(c), 'niveau': alertes.niveau(c)}
        for c in fiche['classes']
    ]


@app.post('/api/analyser')
def analyser_son(fichier: UploadFile = File(...)):
    """Analyse un fichier audio (WAV conseillé) et renvoie le résultat complet."""
    contenu = fichier.file.read()

    if not contenu:
        raise HTTPException(status_code=400, detail="Le fichier est vide.")
    if len(contenu) > TAILLE_MAX:
        raise HTTPException(status_code=413, detail="Le fichier dépasse 25 Mo.")

    try:
        return analyser_fichier(contenu, modele, fiche)
    except ValueError as erreur:              # erreur prévue (son trop court…)
        raise HTTPException(status_code=422, detail=str(erreur))
    except Exception:                         # erreur imprévue : détail affiché dans le terminal
        traceback.print_exc()
        raise HTTPException(status_code=400, detail="Impossible de lire ce fichier audio.")


# Version finale : si le frontend a été compilé (npm run build dans frontend/),
# l'API sert aussi l'application sur http://localhost:8000 — une seule commande à lancer.
DIST = RACINE.parent / 'frontend' / 'dist'
if DIST.exists():
    app.mount('/', StaticFiles(directory=DIST, html=True), name='frontend')
