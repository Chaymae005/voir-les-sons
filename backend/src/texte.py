# ============================================================
# Phrase descriptive construite à partir de phrases modèles
# (aucune IA générative : chaque mot vient d'un calcul ou d'une règle)
# ============================================================
import alertes

# Formulations plus naturelles après « J'entends » pour quelques classes
FORMULATIONS = {
    'door_wood_knock': "quelqu'un qui frappe à la porte",
}

ENTETE = {
    alertes.ALERTE: "ALERTE !",
    alertes.ATTENTION: "Attention.",
    alertes.INFORMATION: "",
}


def nom(classe):
    return FORMULATIONS.get(classe, alertes.nom_fr(classe))


def pourcentage(p):
    """0.42 -> '42 %' (avec l'espace, comme en français)."""
    return f"{round(100 * p)} %"


def mot_intensite(intensite):
    if intensite < 0.33:
        return "faible"
    if intensite < 0.66:
        return "modéré"
    return "fort"


def mot_regularite(regularite):
    return "continu" if regularite >= 0.6 else "irrégulier, par à-coups"


def generer_texte(r):
    """Construit la description d'un résultat produit par analyse.analyser()."""
    phrases = []

    if ENTETE[r['niveau']]:
        phrases.append(ENTETE[r['niveau']])

    # 1. Ce qui est entendu, avec le niveau de confiance
    if r['confiance'] >= 0.30:
        phrases.append(f"J'entends {nom(r['classe'])} (confiance : {pourcentage(r['confiance'])}).")
    else:
        phrases.append(f"Je crois entendre {nom(r['classe'])}, mais je ne suis pas sûr "
                       f"(confiance : {pourcentage(r['confiance'])}).")

    # 2. Comment est le son (mesures du signal)
    phrases.append(f"Le son est {mot_intensite(r['intensite'])} et {mot_regularite(r['regularite'])}.")

    # 3. Pourquoi l'alerte a été déclenchée, si ce n'était pas le son le plus probable
    if r['alerte_prioritaire']:
        phrases.append("Par précaution, l'alerte est déclenchée même si ce n'est pas le son le plus probable.")

    # 4. Une autre possibilité, si elle est sérieuse (10 % ou plus)
    autres = [(c, p) for c, p in r['top'] if c != r['classe'] and p >= 0.10]
    if autres:
        c, p = autres[0]
        phrases.append(f"Je pourrais aussi confondre avec {nom(c)} ({pourcentage(p)}).")

    return " ".join(phrases)
