# ============================================================
# Scène dessinée par le code (dessin procédural, sans IA générative)
# Tout est construit avec des formes simples : rectangles, cercles,
# ellipses, polygones, arcs et traits.
# ============================================================
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Ellipse, Polygon, Arc, FancyBboxPatch

import alertes

# Zone de dessin : 10 unités de large, 6 de haut
L, H = 10, 6

COULEURS_NIVEAU = {alertes.ALERTE: '#D62828', alertes.ATTENTION: '#F77F00', alertes.INFORMATION: '#5A9E3A'}
EPAISSEUR_NIVEAU = {alertes.ALERTE: 14, alertes.ATTENTION: 8, alertes.INFORMATION: 3}
TITRE_NIVEAU = {alertes.ALERTE: 'ALERTE', alertes.ATTENTION: 'ATTENTION', alertes.INFORMATION: 'INFORMATION'}


# ------------------------------------------------------------
# 1. Formes de base réutilisables
# ------------------------------------------------------------
def ondes(ax, x, y, n=3, couleur='black', taille=0.5, cote='droite'):
    """Arcs concentriques qui symbolisent un son qui se propage."""
    t1, t2 = (-40, 40) if cote == 'droite' else (140, 220)
    for i in range(1, n + 1):
        r = taille * i
        ax.add_patch(Arc((x, y), 2 * r, 2 * r, theta1=t1, theta2=t2, color=couleur, lw=2.5))


def nuage(ax, x, y, s=1.0, couleur='#B4B2A9'):
    for dx, dy, rx, ry in [(-0.6, 0, 0.7, 0.45), (0, 0.15, 0.8, 0.55), (0.65, 0, 0.65, 0.4)]:
        ax.add_patch(Ellipse((x + dx * s, y + dy * s), 2 * rx * s, 2 * ry * s, color=couleur))


def voiture(ax, x, y, s=1.0, couleur='#3A7CA5'):
    ax.add_patch(FancyBboxPatch((x - 1.2 * s, y), 2.4 * s, 0.6 * s, boxstyle='round,pad=0.05', color=couleur))
    ax.add_patch(Polygon([(x - 0.7 * s, y + 0.6 * s), (x - 0.4 * s, y + 1.0 * s),
                          (x + 0.5 * s, y + 1.0 * s), (x + 0.8 * s, y + 0.6 * s)], color=couleur))
    ax.add_patch(Polygon([(x - 0.5 * s, y + 0.65 * s), (x - 0.32 * s, y + 0.92 * s),
                          (x + 0.42 * s, y + 0.92 * s), (x + 0.62 * s, y + 0.65 * s)], color='#DDEEF7'))
    for dx in (-0.7, 0.7):
        ax.add_patch(Circle((x + dx * s, y), 0.28 * s, color='#2C2C2A'))


def personne(ax, x, y, s=1.0, couleur='#444441'):
    """Silhouette simple : tête, corps, bras, jambes."""
    ax.add_patch(Circle((x, y + 1.7 * s), 0.3 * s, color=couleur))
    ax.plot([x, x], [y + 0.7 * s, y + 1.4 * s], color=couleur, lw=5)
    ax.plot([x - 0.45 * s, x, x + 0.45 * s], [y + 0.9 * s, y + 1.25 * s, y + 0.9 * s], color=couleur, lw=4)
    ax.plot([x - 0.3 * s, x, x + 0.3 * s], [y, y + 0.7 * s, y], color=couleur, lw=4)


def porte(ax, x, y, s=1.0, ouverte=False):
    ax.add_patch(Rectangle((x, y), 1.2 * s, 2.4 * s, color='#5C3A1E'))   # encadrement
    if ouverte:
        ax.add_patch(Polygon([(x + 0.1 * s, y), (x + 0.75 * s, y + 0.25 * s),
                              (x + 0.75 * s, y + 2.15 * s), (x + 0.1 * s, y + 2.3 * s)], color='#BA7517'))
    else:
        ax.add_patch(Rectangle((x + 0.1 * s, y), 1.0 * s, 2.3 * s, color='#BA7517'))
        ax.add_patch(Circle((x + 0.9 * s, y + 1.15 * s), 0.07 * s, color='#FAC775'))


def arbre(ax, x, y, s=1.0):
    ax.add_patch(Rectangle((x - 0.12 * s, y), 0.24 * s, 0.8 * s, color='#7A5230'))
    ax.add_patch(Circle((x, y + 1.2 * s), 0.6 * s, color='#3B6D11'))


def goutte(ax, x, y, s=1.0, couleur='#378ADD'):
    ax.add_patch(Polygon([(x, y + 0.25 * s), (x - 0.1 * s, y), (x + 0.1 * s, y)], color=couleur))
    ax.add_patch(Circle((x, y), 0.1 * s, color=couleur))


def flammes(ax, x, y, s=1.0, n=3):
    for i in range(n):
        dx = (i - (n - 1) / 2) * 0.45 * s
        h = (1.4 - 0.3 * abs(i - (n - 1) / 2)) * s
        ax.add_patch(Polygon([(dx + x - 0.3 * s, y), (dx + x, y + h), (dx + x + 0.3 * s, y)], color='#E85D24'))
        ax.add_patch(Polygon([(dx + x - 0.15 * s, y), (dx + x, y + 0.6 * h), (dx + x + 0.15 * s, y)], color='#FCDE5A'))


# ------------------------------------------------------------
# 2. Décors (un par famille de sons)
# ------------------------------------------------------------
def decor(ax, fam):
    if fam in ('nature', 'animaux'):          # extérieur naturel : ciel et herbe
        ax.add_patch(Rectangle((0, 0), L, H, color='#CFE8FA'))
        ax.add_patch(Rectangle((0, 0), L, 1.3, color='#9CCB6B'))
    elif fam == 'exterieur':                  # ville : ciel et route
        ax.add_patch(Rectangle((0, 0), L, H, color='#DCE6EE'))
        ax.add_patch(Rectangle((0, 0), L, 1.3, color='#6B6B6B'))
        for x in np.arange(0.3, L, 1.4):
            ax.add_patch(Rectangle((x, 0.6), 0.7, 0.1, color='white'))
    else:                                     # maison et sons humains : une pièce
        ax.add_patch(Rectangle((0, 0), L, H, color='#F1E6D2'))
        ax.add_patch(Rectangle((0, 0), L, 1.3, color='#B08D62'))


# ------------------------------------------------------------
# 3. Éléments dessinés selon la classe reconnue
#    I = intensité du son (0 à 1), rng = générateur aléatoire
# ------------------------------------------------------------
def pluie(ax, I, rng, regularite):
    for x in (2.5, 5, 7.5):
        nuage(ax, x, 5.0, 1.1, '#8C8C88' if I > 0.6 else '#B4B2A9')
    n = int(25 + 120 * I)                        # plus le son est fort, plus il y a de gouttes
    xs, ys = rng.uniform(0.5, 9.5, n), rng.uniform(1.4, 4.3, n)
    for x, y in zip(xs, ys):
        ax.plot([x, x - 0.08], [y, y - 0.3], color='#378ADD', lw=1.8)


def orage(ax, I, rng, regularite):
    for x in (2.5, 5, 7.5):
        nuage(ax, x, 5.0, 1.2, '#5F5E5A')
    ax.add_patch(Polygon([(5.2, 4.4), (4.4, 2.8), (5.0, 2.8), (4.5, 1.4), (5.8, 3.2), (5.1, 3.2), (5.7, 4.4)],
                         color='#FAC775'))
    pluie_legere = rng.uniform(0.5, 9.5, int(20 + 40 * I))
    for x in pluie_legere:
        y = rng.uniform(1.5, 4.2)
        ax.plot([x, x - 0.08], [y, y - 0.3], color='#378ADD', lw=1.5)


def vagues(ax, I, rng, regularite):
    ax.add_patch(Rectangle((0, 0), L, 2.6, color='#4A90C2'))
    x = np.linspace(0, L, 300)
    for k, base in enumerate([2.6, 1.9, 1.2]):
        amp = 0.15 + 0.35 * I
        ax.plot(x, base + amp * np.sin(2 * np.pi * x / 2.2 + k), color='white', lw=3)


def vent(ax, I, rng, regularite):
    arbre(ax, 2, 1.3, 1.3)
    for i in range(int(3 + 4 * I)):
        y = 2.0 + 0.55 * i
        x = np.linspace(4, 9, 100)
        ax.plot(x, y + 0.15 * np.sin(x * 2 + i), color='#7F9BB0', lw=2.5)


def oiseaux(ax, I, rng, regularite):
    arbre(ax, 2, 1.3, 1.5)
    for _ in range(int(3 + 6 * I)):
        x, y, s = rng.uniform(4, 9.3), rng.uniform(2.8, 5.3), rng.uniform(0.25, 0.4)
        ax.plot([x - s, x, x + s], [y + 0.25 * s, y, y + 0.25 * s], color='#2C2C2A', lw=2)


def eau(ax, I, rng, regularite):
    for _ in range(int(6 + 14 * I)):
        goutte(ax, rng.uniform(1, 9), rng.uniform(1.6, 5), rng.uniform(0.8, 1.4))


def feu(ax, I, rng, regularite):
    for dx in (-0.6, 0.6):   # bûches
        ax.add_patch(Polygon([(5 - 1.0 + dx, 1.3), (5 + 1.0 + dx, 1.7), (5 + 1.0 + dx, 1.95), (5 - 1.0 + dx, 1.55)],
                             color='#7A5230'))
    flammes(ax, 5, 1.7, 1.2 + 1.2 * I, n=3)
    for _ in range(int(5 + 10 * I)):   # étincelles
        ax.add_patch(Circle((rng.uniform(3.5, 6.5), rng.uniform(3.5, 5.3)), 0.06, color='#EF9F27'))


def sirene(ax, I, rng, regularite):
    voiture(ax, 5, 1.6, 1.4, '#F4F4F4')
    ax.add_patch(Rectangle((4.65, 3.0), 0.7, 0.35, color='#E24B4A'))   # gyrophare
    ondes(ax, 5.0, 3.2, n=3, couleur='#E24B4A', taille=0.6, cote='droite')
    ondes(ax, 5.0, 3.2, n=3, couleur='#E24B4A', taille=0.6, cote='gauche')


def klaxon(ax, I, rng, regularite):
    voiture(ax, 4.2, 1.6, 1.4, '#3A7CA5')
    ondes(ax, 6.0, 2.3, n=3, couleur='#D62828', taille=0.55)
    ax.text(8.3, 3.6, '!', fontsize=60, fontweight='bold', color='#D62828', ha='center', va='center')


def verre_brise(ax, I, rng, regularite):
    ax.add_patch(Rectangle((3, 1.8), 4, 3.4, color='#5C3A1E'))          # cadre de fenêtre
    ax.add_patch(Rectangle((3.2, 2.0), 3.6, 3.0, color='#CFE8FA'))      # vitre
    cx, cy = 5.2, 3.6
    for a in np.linspace(0, 2 * np.pi, 9)[:-1] + 0.3:                   # fissures en étoile
        ax.plot([cx, cx + 1.6 * np.cos(a)], [cy, cy + 1.3 * np.sin(a)], color='#2C2C2A', lw=2)
    for _ in range(int(4 + 8 * I)):                                     # éclats
        x, y = rng.uniform(2.5, 7.5), rng.uniform(1.35, 1.7)
        ax.add_patch(Polygon([(x, y), (x + 0.2, y + 0.12), (x + 0.1, y - 0.05)], color='#85B7EB'))


def bebe(ax, I, rng, regularite):
    ax.add_patch(Circle((5, 3.2), 1.1, color='#F5C9A8'))                 # tête
    ax.plot([4.45, 4.75], [3.55, 3.45], color='#2C2C2A', lw=3)           # yeux fermés
    ax.plot([5.25, 5.55], [3.45, 3.55], color='#2C2C2A', lw=3)
    ax.add_patch(Ellipse((5, 2.65), 0.55, 0.45, color='#993C1D'))        # bouche ouverte
    for x in (4.5, 5.5):                                                 # larmes
        goutte(ax, x, 2.75, 0.9, '#378ADD')
    ondes(ax, 6.3, 3.2, n=3, couleur='#D62828', taille=0.45)
    ondes(ax, 3.7, 3.2, n=3, couleur='#D62828', taille=0.45, cote='gauche')


def reveil(ax, I, rng, regularite):
    ax.add_patch(Circle((5, 3.1), 1.3, color='#D62828'))
    ax.add_patch(Circle((5, 3.1), 1.05, color='white'))
    for dx in (-0.9, 0.9):                                               # cloches
        ax.add_patch(Circle((5 + dx, 4.35), 0.35, color='#D62828'))
    ax.plot([5, 5], [3.1, 3.85], color='#2C2C2A', lw=3)                  # aiguilles
    ax.plot([5, 5.55], [3.1, 3.1], color='#2C2C2A', lw=3)
    ondes(ax, 6.5, 3.1, n=3, couleur='#2C2C2A', taille=0.4)
    ondes(ax, 3.5, 3.1, n=3, couleur='#2C2C2A', taille=0.4, cote='gauche')


def frappe_porte(ax, I, rng, regularite):
    porte(ax, 4, 1.3, 1.3)
    ondes(ax, 6.0, 2.8, n=int(2 + 2 * I), couleur='#854F0B', taille=0.45)


def porte_grince(ax, I, rng, regularite):
    porte(ax, 4, 1.3, 1.3, ouverte=True)
    x = np.linspace(6, 8.5, 100)
    ax.plot(x, 3.2 + 0.2 * np.sin(x * 12), color='#854F0B', lw=2)


def pas(ax, I, rng, regularite):
    n = int(4 + 4 * I)
    for i in range(n):
        x = 1.2 + i * (7.5 / n)
        y = 0.65 + (0.25 if i % 2 else -0.15)
        ax.add_patch(Ellipse((x, y), 0.45, 0.25, color='#2C2C2A'))
    personne(ax, 8.6, 1.3, 1.3)


def chien(ax, I, rng, regularite):
    c = '#8B5A2B'
    ax.add_patch(Ellipse((4.5, 2.4), 2.6, 1.1, color=c))                     # corps
    for dx in (-0.9, -0.5, 0.5, 0.9):                                        # pattes
        ax.add_patch(Rectangle((4.5 + dx - 0.12, 1.3), 0.24, 0.8, color=c))
    ax.add_patch(Circle((6.0, 3.2), 0.6, color=c))                           # tête
    ax.add_patch(Ellipse((6.55, 3.0), 0.6, 0.35, color=c))                   # museau
    ax.add_patch(Ellipse((5.7, 3.55), 0.3, 0.7, angle=20, color='#5C3A1E'))  # oreille
    ax.add_patch(Circle((6.15, 3.4), 0.07, color='black'))                   # œil
    ax.plot([3.2, 2.7], [2.6, 3.2], color=c, lw=6)                           # queue
    ondes(ax, 7.0, 3.1, n=int(2 + 2 * I), couleur='#D62828' if I > 0.6 else '#2C2C2A', taille=0.4)


def toux(ax, I, rng, regularite):
    personne(ax, 4, 1.3, 1.5)
    for i, s in enumerate([0.25, 0.35, 0.45]):                               # nuages de toux
        nuage(ax, 5.1 + 0.9 * i, 3.9 + 0.1 * i, s, '#B4B2A9')


def eternuement(ax, I, rng, regularite):
    personne(ax, 4, 1.3, 1.5)
    for _ in range(int(8 + 10 * I)):
        ax.add_patch(Circle((rng.uniform(4.7, 7.5), rng.uniform(3.4, 4.4)), 0.05, color='#378ADD'))


def tronconneuse(ax, I, rng, regularite):
    ax.add_patch(Rectangle((2.8, 1.3), 1.0, 4.0, color='#7A5230'))           # tronc
    ax.add_patch(Rectangle((3.6, 2.6), 2.6, 0.35, color='#888780'))          # lame
    ax.add_patch(FancyBboxPatch((6.1, 2.35), 1.1, 0.85, boxstyle='round,pad=0.05', color='#F77F00'))  # moteur
    for _ in range(int(10 + 15 * I)):                                        # sciure
        ax.add_patch(Circle((rng.uniform(3.3, 4.6), rng.uniform(1.4, 2.5)), 0.05, color='#C9A26B'))


def moteur(ax, I, rng, regularite):
    voiture(ax, 4.5, 1.6, 1.4, '#5F5E5A')
    for i in range(int(2 + 3 * I)):                                          # lignes de vibration
        ax.plot([1.0, 2.2], [2.0 + 0.3 * i, 2.0 + 0.3 * i], color='#2C2C2A', lw=2)


def train(ax, I, rng, regularite):
    ax.plot([0, L], [1.35, 1.35], color='#444441', lw=4)                     # rail
    for i, x in enumerate([1.0, 3.6, 6.2]):
        ax.add_patch(Rectangle((x, 1.6), 2.4, 1.6, color='#185FA5' if i == 0 else '#378ADD'))
        for dx in (0.5, 1.9):
            ax.add_patch(Circle((x + dx, 1.6), 0.25, color='#2C2C2A'))
        for wx in (x + 0.3, x + 1.3):
            ax.add_patch(Rectangle((wx, 2.4), 0.7, 0.5, color='#DDEEF7'))
    for _ in range(int(3 + 4 * I)):                                          # fumée
        nuage(ax, 1.5 + rng.uniform(-0.5, 1.5), rng.uniform(3.8, 5.2), 0.35, '#D3D1C7')


# Pictogrammes génériques par famille (classes sans dessin dédié)
def picto_animal(ax, I, rng, regularite):
    ax.add_patch(Ellipse((5, 2.8), 1.6, 1.3, color='#5C3A1E'))
    for dx, dy in [(-0.9, 0.9), (-0.3, 1.35), (0.3, 1.35), (0.9, 0.9)]:
        ax.add_patch(Ellipse((5 + dx, 2.8 + dy), 0.5, 0.65, color='#5C3A1E'))


def picto_nature(ax, I, rng, regularite):
    ax.add_patch(Circle((8.3, 4.8), 0.6, color='#EF9F27'))
    for x in (2.5, 4.5, 6.3):
        arbre(ax, x, 1.3, 1.4)


def picto_humain(ax, I, rng, regularite):
    personne(ax, 5, 1.3, 1.6)
    ondes(ax, 5.8, 4.0, n=2, couleur='#2C2C2A', taille=0.4)


def picto_maison(ax, I, rng, regularite):
    ax.add_patch(Rectangle((3.5, 1.3), 3, 2.3, color='#BA7517'))
    ax.add_patch(Polygon([(3.2, 3.6), (5, 5.2), (6.8, 3.6)], color='#993C1D'))
    ax.add_patch(Rectangle((4.6, 1.3), 0.8, 1.3, color='#5C3A1E'))


def picto_exterieur(ax, I, rng, regularite):
    for x, h in [(1.5, 3.2), (3.5, 4.2), (5.5, 2.8), (7.5, 3.8)]:
        ax.add_patch(Rectangle((x, 1.3), 1.6, h, color='#888780'))
        for wy in np.arange(1.7, 1.3 + h - 0.3, 0.7):
            ax.add_patch(Rectangle((x + 0.3, wy), 0.35, 0.35, color='#FAC775'))
            ax.add_patch(Rectangle((x + 0.95, wy), 0.35, 0.35, color='#FAC775'))


ELEMENTS = {
    # alertes rouges
    'siren': sirene, 'car_horn': klaxon, 'crackling_fire': feu,
    'glass_breaking': verre_brise, 'crying_baby': bebe, 'clock_alarm': reveil,
    # attention (orange)
    'door_wood_knock': frappe_porte, 'door_wood_creaks': porte_grince, 'footsteps': pas,
    'dog': chien, 'coughing': toux, 'sneezing': eternuement, 'thunderstorm': orage,
    'chainsaw': tronconneuse, 'engine': moteur, 'train': train,
    # quelques sons d'ambiance faciles à dessiner
    'rain': pluie, 'sea_waves': vagues, 'wind': vent, 'chirping_birds': oiseaux,
    'water_drops': eau, 'pouring_water': eau,
}

PICTOS_FAMILLE = {
    'animaux': picto_animal, 'nature': picto_nature, 'humains': picto_humain,
    'maison': picto_maison, 'exterieur': picto_exterieur,
}


# ------------------------------------------------------------
# 4. Fonction principale
# ------------------------------------------------------------
def dessiner_scene(resultat, ax=None):
    """Dessine la scène correspondant au résultat de l'analyse d'un son.

    resultat : dictionnaire produit par analyse.analyser()
      - 'classe' (nom ESC-50), 'confiance' (0 à 1),
      - 'intensite' (0 à 1), 'regularite' (0 à 1)
    """
    if ax is None:
        fig, ax = plt.subplots(figsize=(8, 4.8))

    classe = resultat['classe']
    fam, niv = alertes.famille(classe), alertes.niveau(classe)
    rng = np.random.default_rng(42)   # graine fixe : le même son donne toujours le même dessin

    decor(ax, fam)

    # Mémoriser ce qui existe déjà pour appliquer la transparence aux seuls éléments ajoutés
    avant = set(ax.patches) | set(ax.lines) | set(ax.texts)
    dessin = ELEMENTS.get(classe, PICTOS_FAMILLE[fam])
    dessin(ax, resultat['intensite'], rng, resultat['regularite'])

    # Modèle hésitant -> dessin plus transparent
    opacite = 0.35 + 0.65 * min(1.0, resultat['confiance'] / 0.6)
    for objet in (set(ax.patches) | set(ax.lines) | set(ax.texts)) - avant:
        objet.set_alpha(opacite)

    # Cadre et bandeau selon le niveau d'alerte
    couleur = COULEURS_NIVEAU[niv]
    ax.add_patch(Rectangle((0, 0), L, H, fill=False, edgecolor=couleur, lw=EPAISSEUR_NIVEAU[niv]))
    ax.text(0.25, H - 0.3, TITRE_NIVEAU[niv], fontsize=13, fontweight='bold', color='white', va='top',
            bbox=dict(boxstyle='round,pad=0.3', facecolor=couleur, edgecolor='none'))

    ax.set_xlim(0, L)
    ax.set_ylim(0, H)
    ax.set_aspect('equal')
    ax.axis('off')
    return ax
