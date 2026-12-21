"""Vérifie que le moteur (src/) et le modèle (models/) fonctionnent sur ce PC."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")          # dessiner sans ouvrir de fenêtre
import matplotlib.pyplot as plt
import numpy as np

# Dossier de ce fichier, puis ajout de src/ aux endroits où Python cherche les modules
RACINE = Path(__file__).resolve().parent
sys.path.insert(0, str(RACINE / "src"))

from config import SR, DUREE
from analyse import charger_modele, analyser
from texte import generer_texte
from scene import dessiner_scene

# 1. Charger le modèle et sa fiche
modele, fiche = charger_modele(str(RACINE / "models"))
print("Modèle   :", fiche["méthode"], "+", fiche["modèle"])
print(f"Précision: {fiche['précision_validation_croisée']:.1%} (validation croisée)")

# 2. Un son de test : 5 secondes de bruit aléatoire
rng = np.random.default_rng(0)
y = (0.1 * rng.standard_normal(int(SR * DUREE))).astype(np.float32)

# 3. Toute la chaîne : spectrogramme -> caractéristiques -> modèle -> texte
r = analyser(y, modele, fiche)
print("Prédiction :", r["classe"], f"({r['confiance']:.0%})")
print(generer_texte(r))

# 4. La scène dessinée, enregistrée dans un fichier image
fig, ax = plt.subplots(figsize=(8, 4.8))
dessiner_scene(r, ax)
fig.savefig(RACINE / "test_scene.png")
print("Scène enregistrée dans test_scene.png ✅")
