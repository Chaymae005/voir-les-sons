import type { Niveau } from '../types';

interface Props {
  taille?: number;
}

const base = (taille: number) => ({
  width: taille,
  height: taille,
  viewBox: '0 0 24 24',
  fill: 'none',
  stroke: 'currentColor',
  strokeWidth: 2,
  strokeLinecap: 'round' as const,
  strokeLinejoin: 'round' as const,
  'aria-hidden': true,
});

export function IconeMicro({ taille = 24 }: Props) {
  return (
    <svg {...base(taille)}>
      <rect x="9" y="3" width="6" height="11" rx="3" />
      <path d="M5 11a7 7 0 0 0 14 0M12 18v3" />
    </svg>
  );
}

export function IconeStop({ taille = 24 }: Props) {
  return (
    <svg {...base(taille)}>
      <rect x="6" y="6" width="12" height="12" rx="2" fill="currentColor" />
    </svg>
  );
}

export function IconeFichier({ taille = 24 }: Props) {
  return (
    <svg {...base(taille)}>
      <path d="M14 3H6a1 1 0 0 0-1 1v16a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V8z" />
      <path d="M14 3v5h5M9 16v-3M12 17v-5M15 16v-2" />
    </svg>
  );
}

export function IconeOndes({ taille = 24 }: Props) {
  return (
    <svg {...base(taille)}>
      <circle cx="8" cy="12" r="2.5" />
      <path d="M13 8a6 6 0 0 1 0 8M16.5 5a10.5 10.5 0 0 1 0 14" />
    </svg>
  );
}

export function IconeNiveau({ niveau, taille = 40 }: { niveau: Niveau; taille?: number }) {
  if (niveau === 'alerte') {
    return (
      <svg {...base(taille)} strokeWidth={2.2}>
        <path d="M12 3 2 20h20z" />
        <path d="M12 10v4M12 17h.01" />
      </svg>
    );
  }
  if (niveau === 'attention') {
    return (
      <svg {...base(taille)} strokeWidth={2.2}>
        <path d="M6 9a6 6 0 0 1 12 0c0 6 2.5 7.5 2.5 7.5h-17S6 15 6 9" />
        <path d="M10 20a2 2 0 0 0 4 0" />
      </svg>
    );
  }
  return (
    <svg {...base(taille)} strokeWidth={2.2}>
      <circle cx="12" cy="12" r="9" />
      <path d="M12 11v5M12 8h.01" />
    </svg>
  );
}
