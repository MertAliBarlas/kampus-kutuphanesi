import { useEffect } from 'react';
import { Link, useOutletContext } from 'react-router';
import { istekGonder } from '../api';
import { useOturum } from '../baglam/OturumContext';
import { gecikmisMi, REZERVASYON_ETIKETLERI, tarihBicimle } from '../bicim';
import { Mesaj } from '../bilesenler/Mesaj';
import { Yuklenen } from '../bilesenler/Yuklenen';
import { useIslem } from '../kancalar/useIslem';
import { useYukle } from '../kancalar/useYukle';
import type { Odunc, Rezervasyon } from '../tipler';

export function HesabimSayfasi() {
  const { kullanici, token } = useOturum();
  const oduncler = useYukle<Odunc[]>(
    (signal) => istekGonder('/oduncler/benim', { token, signal }),
    [token],
  );
  const rezervasyonlar = useYukle<Rezervasyon[]>(
    (signal) => istekGonder('/rezervasyonlar/benim', { token, signal }),
    [token],
  );
  const uzatma = useIslem();
  const iptal = useIslem();

  // Canlı bildirim gelince rezervasyon listesi sayfa yenilenmeden güncellenir.
  const bildirimSayisi = useOutletContext<number>();
  useEffect(() => {
    if (bildirimSayisi > 0) rezervasyonlar.yenile();
  }, [bildirimSayisi]);

  function uzat(odunc: Odunc) {
    void uzatma.calistir(async () => {
      const yeni = await istekGonder<Odunc>(`/oduncler/${odunc.id}/uzat`, {
        metot: 'POST',
        token,
      });
      oduncler.yenile();
      return `Yeni son iade tarihi: ${tarihBicimle(yeni.sonIadeTarihi)}`;
    });
  }

  function iptalEt(rezervasyon: Rezervasyon) {
    void iptal.calistir(async () => {
      await istekGonder(`/rezervasyonlar/${rezervasyon.id}`, {
        metot: 'DELETE',
        token,
      });
      rezervasyonlar.yenile();
      return 'Rezervasyon iptal edildi.';
    });
  }

  return (
    <>
      <h1>Hesabım</h1>
      <p>
        Üye numaranız: <strong>{kullanici?.id}</strong> (ödünç alırken kütüphaneciye
        söyleyin)
      </p>

      <h2>Ödünçlerim</h2>
      <Mesaj mesaj={uzatma.mesaj} />
      <Yuklenen durum={oduncler.durum}>
        {(liste) =>
          liste.length === 0 ? (
            <p className="bos">Henüz ödünç almadınız.</p>
          ) : (
            <div className="tablo-kutusu">
              <table>
                <thead>
                  <tr>
                    <th scope="col">Kitap</th>
                    <th scope="col">Alış</th>
                    <th scope="col">Son iade</th>
                    <th scope="col">Durum</th>
                    <th scope="col">İşlem</th>
                  </tr>
                </thead>
                <tbody>
                  {liste.map((odunc) => (
                    <tr key={odunc.id} className={gecikmisMi(odunc) ? 'gecikmis' : ''}>
                      <td>
                        <Link to={`/kitaplar/${odunc.kitapId}`}>{odunc.kitapBasligi}</Link>
                      </td>
                      <td>{tarihBicimle(odunc.alisTarihi)}</td>
                      <td>{tarihBicimle(odunc.sonIadeTarihi)}</td>
                      <td>
                        <OduncDurumu odunc={odunc} />
                      </td>
                      <td>
                        {odunc.durum === 'aktif' && !odunc.uzatildi && (
                          <button
                            type="button"
                            className="ikincil"
                            disabled={uzatma.calisiyor}
                            onClick={() => uzat(odunc)}
                          >
                            7 gün uzat
                          </button>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )
        }
      </Yuklenen>

      <h2>Rezervasyonlarım</h2>
      <Mesaj mesaj={iptal.mesaj} />
      <Yuklenen durum={rezervasyonlar.durum}>
        {(liste) =>
          liste.length === 0 ? (
            <p className="bos">Rezervasyonunuz yok.</p>
          ) : (
            <div className="tablo-kutusu">
              <table>
                <thead>
                  <tr>
                    <th scope="col">Kitap</th>
                    <th scope="col">Tarih</th>
                    <th scope="col">Durum</th>
                    <th scope="col">İşlem</th>
                  </tr>
                </thead>
                <tbody>
                  {liste.map((rezervasyon) => (
                    <tr key={rezervasyon.id}>
                      <td>
                        <Link to={`/kitaplar/${rezervasyon.kitapId}`}>
                          {rezervasyon.kitapBasligi}
                        </Link>
                      </td>
                      <td>{tarihBicimle(rezervasyon.olusturmaZamani)}</td>
                      <td>
                        <span
                          className={`rozet ${rezervasyon.durum === 'hazir' ? 'olumlu' : 'notr'}`}
                        >
                          {REZERVASYON_ETIKETLERI[rezervasyon.durum]}
                        </span>
                      </td>
                      <td>
                        {(rezervasyon.durum === 'bekliyor' ||
                          rezervasyon.durum === 'hazir') && (
                          <button
                            type="button"
                            className="tehlikeli"
                            disabled={iptal.calisiyor}
                            onClick={() => iptalEt(rezervasyon)}
                          >
                            İptal et
                          </button>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )
        }
      </Yuklenen>
    </>
  );
}

function OduncDurumu({ odunc }: { odunc: Odunc }) {
  if (odunc.iadeTarihi) {
    return <span className="rozet notr">İade edildi: {tarihBicimle(odunc.iadeTarihi)}</span>;
  }
  if (gecikmisMi(odunc)) return <span className="rozet olumsuz">Gecikmiş</span>;
  return <span className="rozet olumlu">Sizde</span>;
}
