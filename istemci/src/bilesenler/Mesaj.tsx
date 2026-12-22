import type { IslemMesaji } from '../kancalar/useIslem';

export function Mesaj({ mesaj }: { mesaj: IslemMesaji | null }) {
  if (mesaj === null) return null;
  return (
    <p
      className={`mesaj ${mesaj.tur}`}
      role={mesaj.tur === 'hata' ? 'alert' : 'status'}
    >
      {mesaj.metin}
    </p>
  );
}
