// Formes des données renvoyées par l'API Python (backend/moteur.py)

export type Niveau = 'alerte' | 'attention' | 'information';

export interface Candidat {
  classe: string;
  nom: string;
  probabilite: number;
  niveau: Niveau;
}

export interface Tranche {
  debut: number;
  fin: number;
  silence: boolean;
  classe: string | null;
  nom: string | null;
  confiance: number | null;
  niveau: Niveau | null;
}

export interface Resultat {
  classe: string;
  nom: string;
  confiance: number;
  niveau: Niveau;
  alerte_prioritaire: boolean;
  intensite: number;
  regularite: number;
  debut: number;
  texte: string;
  top: Candidat[];
  scene: string; // image PNG (data URL)
  spectrogramme: { valeurs: number[][]; duree: number };
}

export interface ReponseAnalyse {
  duree: number;
  tranches: Tranche[];
  resultat: Resultat | null;
  resume: string;
  temps_ms: number;
}

export interface InfosModele {
  statut: 'ok';
  methode: string;
  modele: string;
  precision: number;
  nb_classes: number;
  seuil_alerte: number;
}

export interface InfosClasse {
  classe: string;
  nom: string;
  famille: string;
  niveau: Niveau;
}
