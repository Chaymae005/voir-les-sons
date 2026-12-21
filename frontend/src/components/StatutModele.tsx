import { useEffect, useState } from 'react';
import { lireSante } from '../api';
import { pourcentage } from '../niveaux';
import type { InfosModele } from '../types';

/** Indique si l'API Python répond, et avec quel modèle. Réessaie toutes les 5 s tant qu'elle ne répond pas. */
export function StatutModele({ onInfos }: { onInfos: (infos: InfosModele | null) => void }) {
  const [infos, setInfos] = useState<InfosModele | null>(null);
  const [joignable, setJoignable] = useState<boolean | null>(null);

  useEffect(() => {
    let annule = false;
    let minuteur: number | undefined;
    const verifier = async () => {
      try {
        const reponse = await lireSante();
        if (annule) return;
        setInfos(reponse);
        setJoignable(true);
        onInfos(reponse);
      } catch {
        if (annule) return;
        setJoignable(false);
        onInfos(null);
        minuteur = window.setTimeout(verifier, 5000);
      }
    };
    void verifier();
    return () => {
      annule = true;
      window.clearTimeout(minuteur);
    };
  }, [onInfos]);

  if (joignable === null) return <p className="statut">Connexion au modèle…</p>;
  if (!joignable || !infos) {
    return (
      <p className="statut statut--hors-ligne" role="alert">
        <span className="statut__point" />
        Serveur d’analyse injoignable : lancez l’API Python
      </p>
    );
  }
  return (
    <p className="statut statut--pret" title={`Caractéristiques ${infos.methode}, classifieur ${infos.modele}`}>
      <span className="statut__point" />
      Modèle prêt, {pourcentage(infos.precision)} de précision sur {infos.nb_classes} sons
    </p>
  );
}
