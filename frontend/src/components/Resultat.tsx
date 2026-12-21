import { NIVEAUX, majuscule, pourcentage } from '../niveaux';
import type { ReponseAnalyse } from '../types';
import { Chronologie } from './Chronologie';
import { Signal, SignalSilence } from './Signal';
import { Spectrogramme } from './Spectrogramme';

function Jauge({ libelle, valeur, gauche, droite }: { libelle: string; valeur: number; gauche: string; droite: string }) {
  return (
    <div className="jauge">
      <p className="jauge__libelle">{libelle}</p>
      <div className="jauge__piste" role="meter" aria-label={libelle} aria-valuemin={0} aria-valuemax={100}
           aria-valuenow={Math.round(valeur * 100)}>
        <span className="jauge__curseur" style={{ left: `${valeur * 100}%` }} />
      </div>
      <p className="jauge__bornes"><span>{gauche}</span><span>{droite}</span></p>
    </div>
  );
}

/** Tout le résultat d'une analyse : signal, scène, description, probabilités, spectrogramme, chronologie. */
export function Resultat({ reponse }: { reponse: ReponseAnalyse }) {
  const r = reponse.resultat;
  if (!r) {
    return (
      <div className="resultat">
        <SignalSilence />
        {reponse.tranches.length > 1 && (
          <div className="feuille">
            <section className="zone">
              <h3 className="zone__titre">Chronologie</h3>
              <Chronologie tranches={reponse.tranches} duree={reponse.duree} debutPrincipal={null} />
            </section>
          </div>
        )}
      </div>
    );
  }

  return (
    <div className="resultat">
      <Signal niveau={r.niveau} nom={r.nom} confiance={r.confiance} precaution={r.alerte_prioritaire} />

      <div className="feuille">
        <div className="feuille__haut">
          <figure className="scene">
            <img src={r.scene} alt={`Scène dessinée : ${r.nom}`} className="scene__image" />
            <figcaption className="legende">Scène dessinée par le programme à partir du son reconnu, de son volume et de la confiance du modèle.</figcaption>
          </figure>

          <div className="description">
            {reponse.resume && <p className="description__resume">{reponse.resume}</p>}
            <p className="description__texte">{r.texte}</p>
            <Jauge libelle="Volume" valeur={r.intensite} gauche="Faible" droite="Fort" />
            <Jauge libelle="Régularité" valeur={r.regularite} gauche="Par à-coups" droite="Continu" />
          </div>
        </div>

        <section className="zone">
          <h3 className="zone__titre">Les cinq sons les plus probables</h3>
          <ol className="probas">
            {r.top.map((c) => (
              <li key={c.classe} className={c.classe === r.classe ? 'probas__ligne probas__ligne--retenu' : 'probas__ligne'}>
                <span className="probas__nom">
                  <span className={`pastille pastille--${c.niveau}`} title={NIVEAUX[c.niveau].libelle} />
                  {majuscule(c.nom)}
                </span>
                <span className="probas__piste">
                  <span className={`probas__barre probas__barre--${c.niveau}`} style={{ width: `${c.probabilite * 100}%` }} />
                </span>
                <span className="probas__valeur">{pourcentage(c.probabilite)}</span>
              </li>
            ))}
          </ol>
        </section>

        <div className="feuille__bas">
          <section className="zone">
            <h3 className="zone__titre">Spectrogramme{reponse.tranches.length > 1 ? ` de ${r.debut.toFixed(0)} à ${(r.debut + 5).toFixed(0)} s` : ''}</h3>
            <Spectrogramme valeurs={r.spectrogramme.valeurs} duree={r.spectrogramme.duree} />
          </section>
          <section className="zone">
            <h3 className="zone__titre">Chronologie</h3>
            <Chronologie tranches={reponse.tranches} duree={reponse.duree} debutPrincipal={r.debut} />
          </section>
        </div>

        <p className="pied">Analyse de {reponse.duree.toLocaleString('fr-FR', { maximumFractionDigits: 1 })} s de son en {reponse.temps_ms} ms.</p>
      </div>
    </div>
  );
}
