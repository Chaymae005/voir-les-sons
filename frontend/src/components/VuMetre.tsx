/** Barres qui montrent le volume capté par le micro, en direct. */
export function VuMetre({ niveau }: { niveau: number }) {
  const barres = 24;
  const allumees = Math.round(niveau * barres);
  return (
    <div className="vumetre" role="meter" aria-label="Volume capté" aria-valuemin={0} aria-valuemax={100}
         aria-valuenow={Math.round(niveau * 100)}>
      {Array.from({ length: barres }, (_, i) => (
        <span key={i} className={i < allumees ? 'vumetre__barre vumetre__barre--on' : 'vumetre__barre'}
              style={{ height: `${30 + 70 * Math.sin((i / barres) * Math.PI)}%` }} />
      ))}
    </div>
  );
}
