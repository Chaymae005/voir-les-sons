# ============================================================
# Carte de résultat : tout ce que voit l'utilisateur, sur une seule figure
# ============================================================
import textwrap
import matplotlib.pyplot as plt
import librosa.display

import alertes
from config import SR, HOP
from scene import dessiner_scene, COULEURS_NIVEAU
from texte import generer_texte, nom


def carte_resultat(r, titre=None):
    """Figure : scène dessinée (gauche), spectrogramme et probabilités (droite), phrase (bas)."""
    fig = plt.figure(figsize=(14, 7.2))
    grille = fig.add_gridspec(3, 2, width_ratios=[1.35, 1], height_ratios=[1, 1, 0.38],
                              hspace=0.45, wspace=0.15)

    # 1. La scène (pour l'utilisateur)
    ax_scene = fig.add_subplot(grille[0:2, 0])
    dessiner_scene(r, ax_scene)

    # 2. Le spectrogramme (ce que la machine a analysé)
    ax_spec = fig.add_subplot(grille[0, 1])
    librosa.display.specshow(r['spectrogramme'], sr=SR, hop_length=HOP, x_axis='time', y_axis='mel', ax=ax_spec)
    ax_spec.set_title("Ce que la machine a analysé : le spectrogramme", fontsize=10)

    # 3. Les 5 classes les plus probables
    ax_proba = fig.add_subplot(grille[1, 1])
    noms = [nom(c) for c, _ in r['top']][::-1]
    valeurs = [p for _, p in r['top']][::-1]
    couleurs = [COULEURS_NIVEAU[alertes.niveau(c)] for c, _ in r['top']][::-1]
    ax_proba.barh(noms, valeurs, color=couleurs)
    ax_proba.set_xlim(0, 1)
    ax_proba.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f'{v:.0%}'))
    ax_proba.set_title("Les 5 sons les plus probables", fontsize=10)
    ax_proba.tick_params(axis='y', labelsize=9)

    # 4. La phrase descriptive
    ax_texte = fig.add_subplot(grille[2, :])
    ax_texte.axis('off')
    ax_texte.text(0.5, 0.5, textwrap.fill(generer_texte(r), 120), ha='center', va='center', fontsize=12,
                  bbox=dict(boxstyle='round,pad=0.6', facecolor='#F7F7F5',
                            edgecolor=COULEURS_NIVEAU[r['niveau']], lw=2))

    if titre:
        fig.suptitle(titre, fontsize=13)
    return fig
