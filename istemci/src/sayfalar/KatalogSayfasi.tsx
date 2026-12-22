import { useState, type SubmitEvent } from 'react';
import { useSearchParams } from 'react-router';
import { istekGonder } from '../api';
import { KitapKarti } from '../bilesenler/KitapKarti';
import { Yuklenen } from '../bilesenler/Yuklenen';
import { useYukle } from '../kancalar/useYukle';
import type { Kitap } from '../tipler';

const BOYUT = 6;

export function KatalogSayfasi() {
  // Süzgeçler URL'de durur: sayfa yenilense ya da bağlantı paylaşılsa korunur.
  const [parametreler, setParametreler] = useSearchParams();
  const kategori = parametreler.get('kategori') ?? '';
  const q = parametreler.get('q') ?? '';
  const sayfa = Math.max(1, Math.trunc(Number(parametreler.get('sayfa'))) || 1);

  const kategoriler = useYukle<string[]>(
    (signal) => istekGonder('/kategoriler', { signal }),
    [],
  );
  const kitaplar = useYukle<Kitap[]>(
    (signal) => {
      // URLSearchParams, "Bilgisayar & Yazılım" içindeki & işaretini kodlar.
      const sorgu = new URLSearchParams({
        sayfa: String(sayfa),
        boyut: String(BOYUT),
      });
      if (kategori) sorgu.set('kategori', kategori);
      if (q) sorgu.set('q', q);
      return istekGonder(`/kitaplar?${sorgu}`, { signal });
    },
    [kategori, q, sayfa],
  );

  function suz(yeni: { kategori?: string; q?: string; sayfa?: number }) {
    // Süzgeç değişince ilk sayfaya dönülür.
    const sonuc = { kategori, q, sayfa: 1, ...yeni };
    const url = new URLSearchParams();
    if (sonuc.kategori) url.set('kategori', sonuc.kategori);
    if (sonuc.q) url.set('q', sonuc.q);
    if (sonuc.sayfa > 1) url.set('sayfa', String(sonuc.sayfa));
    setParametreler(url);
  }

  return (
    <>
      <h1>Katalog</h1>
      <div className="suzgec">
        {/* key: URL'deki arama değişince kutu yeni değerle baştan kurulur. */}
        <AramaFormu key={q} baslangic={q} onAra={(metin) => suz({ q: metin })} />
        <label>
          Kategori
          <select value={kategori} onChange={(e) => suz({ kategori: e.target.value })}>
            <option value="">Tümü</option>
            {kategoriler.durum.tur === 'basarili' &&
              kategoriler.durum.veri.map((ad) => <option key={ad}>{ad}</option>)}
          </select>
        </label>
      </div>

      <Yuklenen durum={kitaplar.durum}>
        {(liste) => (
          <>
            {liste.length === 0 ? (
              <p className="bos">Kitap bulunamadı.</p>
            ) : (
              <ul className="kartlar">
                {liste.map((kitap) => (
                  <KitapKarti key={kitap.id} kitap={kitap} />
                ))}
              </ul>
            )}
            <nav className="sayfalama" aria-label="Sayfalar">
              <button
                type="button"
                className="ikincil"
                disabled={sayfa === 1}
                onClick={() => suz({ sayfa: sayfa - 1 })}
              >
                Önceki
              </button>
              <span>Sayfa {sayfa}</span>
              <button
                type="button"
                className="ikincil"
                disabled={liste.length < BOYUT}
                onClick={() => suz({ sayfa: sayfa + 1 })}
              >
                Sonraki
              </button>
            </nav>
          </>
        )}
      </Yuklenen>
    </>
  );
}

interface AramaFormuProps {
  baslangic: string;
  onAra: (metin: string) => void;
}

function AramaFormu({ baslangic, onAra }: AramaFormuProps) {
  const [metin, setMetin] = useState(baslangic);

  function gonder(olay: SubmitEvent<HTMLFormElement>) {
    olay.preventDefault();
    onAra(metin.trim());
  }

  return (
    <form role="search" className="satir-form" onSubmit={gonder}>
      <label>
        Başlık ya da yazar
        <input
          type="search"
          value={metin}
          maxLength={100}
          onChange={(e) => setMetin(e.target.value)}
        />
      </label>
      <button type="submit">Ara</button>
    </form>
  );
}
