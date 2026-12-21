import { majuscule, pourcentage } from '../niveaux';
import type { Tranche } from '../types';

/** Frise des tranches de 5 secondes : un son reconnu par tranche, coloré selon son niveau. */
export function Chronologie({ tranches, duree, debutPrincipal }: { tranches: Tranche[]; duree: number; debutPrincipal: number | null }) {
  return (
    <div className="chrono">
      <div className="chrono__frise" aria-hidden="true">
        {tranches.map((t) => (
          <span key={t.debut}
                className={`chrono__segment chrono__segment--${t.silence ? 'silence' : t.niveau}${t.debut === debutPrincipal ? ' chrono__segment--principal' : ''}`}
                style={{ flexGrow: t.fin - t.debut }}
                title={`${t.debut.toFixed(0)} à ${t.fin.toFixed(0)} s : ${t.silence ? 'silence' : t.nom}`} />
        ))}
      </div>
      <div className="chrono__graduation" aria-hidden="true">
        <span>0 s</span>
        <span>{duree.toFixed(0)} s</span>
      </div>
      <ol className="chrono__liste">
        {tranches.map((t) => (
          <li key={t.debut} className={t.debut === debutPrincipal ? 'chrono__ligne chrono__ligne--principal' : 'chrono__ligne'}>
            <span className={`pastille pastille--${t.silence ? 'silence' : t.niveau}`} />
            <span className="chrono__temps">{t.debut.toFixed(0)}–{t.fin.toFixed(0)} s</span>
            <span className="chrono__nom">{t.silence ? 'Silence' : majuscule(t.nom ?? '')}</span>
            <span className="chrono__confiance">{t.confiance !== null ? pourcentage(t.confiance) : ''}</span>
          </li>
        ))}
      </ol>
    </div>
  );
}
