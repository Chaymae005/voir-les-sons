import type { InfosClasse, InfosModele, ReponseAnalyse } from './types';

async function lireErreur(reponse: Response): Promise<string> {
  try {
    const corps = await reponse.json();
    if (typeof corps?.detail === 'string') return corps.detail;
  } catch {
    /* corps non JSON */
  }
  return `Le serveur a répondu avec l’erreur ${reponse.status}.`;
}

export async function lireSante(): Promise<InfosModele> {
  const reponse = await fetch('/api/sante');
  if (!reponse.ok) throw new Error(await lireErreur(reponse));
  return reponse.json();
}

export async function lireClasses(): Promise<InfosClasse[]> {
  const reponse = await fetch('/api/classes');
  if (!reponse.ok) throw new Error(await lireErreur(reponse));
  return reponse.json();
}

export async function analyserSon(wav: Blob): Promise<ReponseAnalyse> {
  const formulaire = new FormData();
  formulaire.append('fichier', wav, 'son.wav');
  let reponse: Response;
  try {
    reponse = await fetch('/api/analyser', { method: 'POST', body: formulaire });
  } catch {
    throw new Error('Le serveur d’analyse ne répond pas. Vérifiez que l’API Python est lancée.');
  }
  if (!reponse.ok) throw new Error(await lireErreur(reponse));
  return reponse.json();
}
