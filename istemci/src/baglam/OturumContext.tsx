import {
  createContext,
  useContext,
  useEffect,
  useState,
  type ReactNode,
} from 'react';
import { ApiHatasi, istekGonder, OTURUM_BITTI } from '../api';
import type { Kullanici } from '../tipler';

const TOKEN_ANAHTARI = 'kutuphane-token';

interface OturumDegeri {
  kullanici: Kullanici | null;
  token: string | null;
  /** Sayfa yenilendiğinde kayıtlı token doğrulanana kadar true. */
  yukleniyor: boolean;
  girisYap: (kullaniciAdi: string, sifre: string) => Promise<void>;
  cikisYap: () => void;
}

const OturumContext = createContext<OturumDegeri | null>(null);

function kullaniciyiGetir(token: string): Promise<Kullanici> {
  return istekGonder<Kullanici>('/auth/ben', { token });
}

export function OturumProvider({ children }: { children: ReactNode }) {
  const [token, setToken] = useState(() => localStorage.getItem(TOKEN_ANAHTARI));
  const [kullanici, setKullanici] = useState<Kullanici | null>(null);
  const [yukleniyor, setYukleniyor] = useState(token !== null);

  function cikisYap() {
    localStorage.removeItem(TOKEN_ANAHTARI);
    setToken(null);
    setKullanici(null);
  }

  // Sayfa ilk açıldığında kayıtlı token varsa sahibini sunucudan öğren.
  useEffect(() => {
    if (token === null) return;
    kullaniciyiGetir(token)
      .then(setKullanici)
      .catch((hata: unknown) => {
        // Sunucu kapalıysa token silinmez; yalnız geçersizse çıkış yapılır.
        if (hata instanceof ApiHatasi && hata.durum === 401) cikisYap();
      })
      .finally(() => setYukleniyor(false));
  }, []);

  useEffect(() => {
    window.addEventListener(OTURUM_BITTI, cikisYap);
    return () => window.removeEventListener(OTURUM_BITTI, cikisYap);
  }, []);

  async function girisYap(kullaniciAdi: string, sifre: string) {
    // OAuth2 password akışı JSON değil, form verisi bekler.
    const { access_token } = await istekGonder<{ access_token: string }>(
      '/auth/token',
      {
        metot: 'POST',
        govde: new URLSearchParams({ username: kullaniciAdi, password: sifre }),
      },
    );
    const sahibi = await kullaniciyiGetir(access_token);
    localStorage.setItem(TOKEN_ANAHTARI, access_token);
    setToken(access_token);
    setKullanici(sahibi);
  }

  return (
    <OturumContext value={{ kullanici, token, yukleniyor, girisYap, cikisYap }}>
      {children}
    </OturumContext>
  );
}

export function useOturum(): OturumDegeri {
  const deger = useContext(OturumContext);
  if (deger === null) {
    throw new Error('useOturum yalnız OturumProvider içinde kullanılabilir');
  }
  return deger;
}
