import { useState } from 'react';
import { hataMetni } from '../api';

export interface IslemMesaji {
  tur: 'basari' | 'hata';
  metin: string;
}

/** Form ve düğme işlemlerinin ortak durumu: sürüyor mu, sonucu ne oldu? */
export function useIslem() {
  const [calisiyor, setCalisiyor] = useState(false);
  const [mesaj, setMesaj] = useState<IslemMesaji | null>(null);

  /** İşlemi yürütür; dönen metni başarı mesajı olarak gösterir. */
  async function calistir(islem: () => Promise<string | void>): Promise<void> {
    setCalisiyor(true);
    setMesaj(null);
    try {
      const metin = await islem();
      if (metin) setMesaj({ tur: 'basari', metin });
    } catch (hata) {
      setMesaj({ tur: 'hata', metin: hataMetni(hata) });
    } finally {
      setCalisiyor(false);
    }
  }

  return { calisiyor, mesaj, calistir };
}
