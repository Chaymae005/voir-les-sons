# ============================================================
# Analyse complète d'un son : prédiction + mesures du signal
# ============================================================
import os
import json
import numpy as np
import joblib
import librosa

import alertes
from config import N_FFT, HOP
from caracteristiques import spectrogramme_db, vecteur_mel, vecteur_mfcc, vecteur_lbp


def charger_modele(dossier_models):
    """Charge le modèle final et sa fiche descriptive (créés dans le notebook 03).

    Si le modèle existe au format natif de XGBoost (.ubj), on l'utilise : ce format
    se relit d'une version à l'autre et d'un système à l'autre, contrairement à pickle.
    Sinon (Random Forest), on charge le fichier .pkl.
    """
    with open(f'{dossier_models}/modele_final.json', encoding='utf-8') as f:
        fiche = json.load(f)

    chemin_natif = f'{dossier_models}/modele_final.ubj'
    if os.path.exists(chemin_natif):
        from xgboost import XGBClassifier
        modele = XGBClassifier()
        modele.load_model(chemin_natif)
    else:
        modele = joblib.load(f'{dossier_models}/modele_final.pkl')
    return modele, fiche


def vecteur_pour_modele(S_db, fiche):
    """Assemble les caractéristiques attendues par le modèle, dans le même ordre qu'à l'entraînement."""
    calculs = {'mel': vecteur_mel, 'mfcc': vecteur_mfcc, 'lbp': vecteur_lbp}
    return np.concatenate([calculs[b](S_db) for b in fiche['blocs']])


def mesurer_signal(y):
    """Mesures simples du signal, utilisées par la scène et le texte.

    - intensite (0 à 1) : volume moyen. -50 dB ou moins -> 0 ; -10 dB ou plus -> 1
    - regularite (0 à 1) : 1 = volume stable (pluie, moteur), 0 = volume par à-coups (aboiements)
    """
    rms = librosa.feature.rms(y=y, frame_length=N_FFT, hop_length=HOP)[0]   # volume à chaque instant
    niveau_db = 20 * np.log10(rms.mean() + 1e-10)                            # volume moyen en décibels
    intensite = float(np.clip((niveau_db + 50) / 40, 0, 1))
    variation = rms.std() / (rms.mean() + 1e-10)                             # coefficient de variation
    regularite = float(np.clip(1 - variation, 0, 1))
    return intensite, regularite


def analyser(y, modele, fiche):
    """Analyse un signal déjà chargé (charger_son) et renvoie un dictionnaire de résultats."""
    S_db = spectrogramme_db(y)
    x = vecteur_pour_modele(S_db, fiche)
    proba = modele.predict_proba(x[np.newaxis, :])[0]   # probabilité de chacune des 50 classes
    classes = fiche['classes']

    ordre = np.argsort(proba)[::-1]                     # du plus probable au moins probable
    top = [(classes[i], float(proba[i])) for i in ordre[:5]]

    # Décision : la classe la plus probable...
    classe, confiance = top[0]
    alerte_prioritaire = False

    # ... sauf si un son dangereux dépasse le seuil d'alerte (choisi dans le notebook 04)
    if alertes.niveau(classe) != alertes.ALERTE:
        rouges = [i for i, c in enumerate(classes) if alertes.niveau(c) == alertes.ALERTE]
        i_rouge = max(rouges, key=lambda i: proba[i])
        if proba[i_rouge] >= alertes.SEUIL_ALERTE:
            classe, confiance = classes[i_rouge], float(proba[i_rouge])
            alerte_prioritaire = True

    intensite, regularite = mesurer_signal(y)

    return {
        'classe': classe,
        'confiance': confiance,
        'niveau': alertes.niveau(classe),
        'alerte_prioritaire': alerte_prioritaire,
        'top': top,
        'intensite': intensite,
        'regularite': regularite,
        'spectrogramme': S_db,
    }
