import type { Niveau } from './types';

export const NIVEAUX: Record<Niveau, { libelle: string; description: string }> = {
  alerte: { libelle: 'Alerte', description: 'Danger ou urgence' },
  attention: { libelle: 'Attention', description: 'Quelqu’un ou quelque chose vous sollicite' },
  information: { libelle: 'Information', description: 'Son d’ambiance' },
};

export function pourcentage(p: number): string {
  return `${Math.round(p * 100)} %`;
}

export function majuscule(texte: string): string {
  return texte.charAt(0).toUpperCase() + texte.slice(1);
}

export function chrono(secondes: number): string {
  const s = Math.floor(secondes);
  return `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`;
}
