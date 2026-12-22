import type { ReactNode } from 'react';
import type { YuklemeDurumu } from '../kancalar/useYukle';

interface YuklenenProps<T> {
  durum: YuklemeDurumu<T>;
  children: (veri: T) => ReactNode;
}

/** Yükleniyor ve hata durumlarını gösterir; veri gelince içeriği çizer. */
export function Yuklenen<T>({ durum, children }: YuklenenProps<T>) {
  if (durum.tur === 'yukleniyor') return <p role="status">Yükleniyor…</p>;
  if (durum.tur === 'hata') {
    return (
      <p className="mesaj hata" role="alert">
        {durum.mesaj}
      </p>
    );
  }
  return children(durum.veri);
}
