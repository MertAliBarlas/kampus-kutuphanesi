import { useEffect, useState } from 'react';
import { wsAdresi } from '../api';

export interface Bildirim {
  tur: 'baglandi' | 'rezervasyon_hazir';
  kitapId: number;
  kitapBasligi: string;
}

const YETKISIZ = 1008;
const YENIDEN_DENEME_MS = 3000;

/** Üye giriş yapmışken sunucuya bağlı kalır, gelen bildirimleri biriktirir. */
export function useRezervasyonBildirimi(token: string | null) {
  const [bildirimler, setBildirimler] = useState<Bildirim[]>([]);

  useEffect(() => {
    setBildirimler([]);
    if (token === null) return;

    let ws: WebSocket;
    let zamanlayici: number | undefined;
    let birakildi = false;

    function baglan(gecerliToken: string) {
      ws = new WebSocket(wsAdresi('/ws/bildirimler'));
      ws.onopen = () => ws.send(gecerliToken); // ilk mesaj kimliktir
      ws.onmessage = (olay: MessageEvent<string>) => {
        const bildirim = JSON.parse(olay.data) as Bildirim;
        if (bildirim.tur === 'rezervasyon_hazir') {
          setBildirimler((onceki) => [...onceki, bildirim]);
        }
      };
      ws.onclose = (olay) => {
        // Bağlantı koparsa yeniden denenir; token reddedildiyse denenmez.
        if (!birakildi && olay.code !== YETKISIZ) {
          zamanlayici = window.setTimeout(() => baglan(gecerliToken), YENIDEN_DENEME_MS);
        }
      };
    }

    baglan(token);
    return () => {
      birakildi = true;
      window.clearTimeout(zamanlayici);
      ws.close();
    };
  }, [token]);

  return { bildirimler, temizle: () => setBildirimler([]) };
}
