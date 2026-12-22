import { useEffect, useState, type DependencyList } from 'react';
import { hataMetni } from '../api';

export type YuklemeDurumu<T> =
  | { tur: 'yukleniyor' }
  | { tur: 'hata'; mesaj: string }
  | { tur: 'basarili'; veri: T };

/**
 * Sayfa açılınca ve bağımlılıklar değişince veri çeker.
 * yenile(), eldeki veriyi ekrandan kaldırmadan arka planda yeniden çeker.
 */
export function useYukle<T>(
  getir: (signal: AbortSignal) => Promise<T>,
  bagimliliklar: DependencyList,
) {
  const [durum, setDurum] = useState<YuklemeDurumu<T>>({ tur: 'yukleniyor' });
  const [surum, setSurum] = useState(0);

  useEffect(() => {
    setDurum({ tur: 'yukleniyor' });
  }, bagimliliklar);

  useEffect(() => {
    const denetleyici = new AbortController();
    getir(denetleyici.signal)
      .then((veri) => {
        if (!denetleyici.signal.aborted) setDurum({ tur: 'basarili', veri });
      })
      .catch((hata: unknown) => {
        if (!denetleyici.signal.aborted) {
          setDurum({ tur: 'hata', mesaj: hataMetni(hata) });
        }
      });
    // Sayfadan çıkılırsa ya da bağımlılık değişirse eski istek iptal edilir.
    return () => denetleyici.abort();
  }, [...bagimliliklar, surum]);

  return { durum, yenile: () => setSurum((s) => s + 1) };
}
