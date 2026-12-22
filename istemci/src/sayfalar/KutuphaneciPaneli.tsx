import { useState, type SubmitEvent } from 'react';
import { useNavigate } from 'react-router';
import { istekGonder } from '../api';
import { useOturum } from '../baglam/OturumContext';
import { tarihBicimle } from '../bicim';
import { KitapFormu } from '../bilesenler/KitapFormu';
import { Mesaj } from '../bilesenler/Mesaj';
import { Yuklenen } from '../bilesenler/Yuklenen';
import { useIslem } from '../kancalar/useIslem';
import { useYukle } from '../kancalar/useYukle';
import type { Kitap, KitapGirdi, NushaPanel, Odunc } from '../tipler';

export function KutuphaneciPaneli() {
  const { token } = useOturum();
  const yonlendir = useNavigate();
  const gecikmisler = useYukle<Odunc[]>(
    (signal) =>
      istekGonder('/oduncler?gecikmis=true&boyut=100', { token, signal }),
    [token],
  );

  async function kitapEkle(veri: KitapGirdi) {
    const kitap = await istekGonder<Kitap>('/kitaplar', {
      metot: 'POST',
      govde: veri,
      token,
    });
    await yonlendir(`/kitaplar/${kitap.id}`); // nüshalar kitabın sayfasında eklenir
  }

  return (
    <>
      <h1>Kütüphaneci paneli</h1>
      <div className="iki-sutun">
        <OduncVerFormu />
        <IadeFormu onIade={gecikmisler.yenile} />
      </div>

      <h2>Gecikmiş ödünçler</h2>
      <Yuklenen durum={gecikmisler.durum}>
        {(liste) =>
          liste.length === 0 ? (
            <p className="bos">Gecikmiş ödünç yok.</p>
          ) : (
            <div className="tablo-kutusu">
              <table>
                <thead>
                  <tr>
                    <th scope="col">Kitap</th>
                    <th scope="col">Barkod</th>
                    <th scope="col">Üye</th>
                    <th scope="col">Son iade</th>
                  </tr>
                </thead>
                <tbody>
                  {liste.map((odunc) => (
                    <tr key={odunc.id} className="gecikmis">
                      <td>{odunc.kitapBasligi}</td>
                      <td>{odunc.barkod}</td>
                      <td>
                        {odunc.kullaniciAdi} (no {odunc.kullaniciId})
                      </td>
                      <td>{tarihBicimle(odunc.sonIadeTarihi)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )
        }
      </Yuklenen>

      <details>
        <summary>Yeni kitap ekle</summary>
        <KitapFormu onKaydet={kitapEkle} />
      </details>
    </>
  );
}

/** Kütüphaneci barkodu okutur; API ise nüshanın numarasını bekler. */
function nushayiBul(barkod: string, token: string | null): Promise<NushaPanel> {
  return istekGonder(`/nushalar/barkod/${encodeURIComponent(barkod.trim())}`, {
    token,
  });
}

function OduncVerFormu() {
  const { token } = useOturum();
  const [barkod, setBarkod] = useState('');
  const [uyeNo, setUyeNo] = useState('');
  const { calisiyor, mesaj, calistir } = useIslem();

  function gonder(olay: SubmitEvent<HTMLFormElement>) {
    olay.preventDefault();
    void calistir(async () => {
      const nusha = await nushayiBul(barkod, token);
      const odunc = await istekGonder<Odunc>('/oduncler', {
        metot: 'POST',
        govde: { nushaId: nusha.id, kullaniciId: Number(uyeNo) },
        token,
      });
      setBarkod('');
      return `"${odunc.kitapBasligi}" ${odunc.kullaniciAdi} adlı üyeye verildi. Son iade: ${tarihBicimle(odunc.sonIadeTarihi)}`;
    });
  }

  return (
    <section className="kart">
      <h2>Ödünç ver</h2>
      <form className="form" onSubmit={gonder}>
        <label>
          Barkod
          <input value={barkod} onChange={(e) => setBarkod(e.target.value)} required />
        </label>
        <label>
          Üye numarası
          <input
            type="number"
            min={1}
            value={uyeNo}
            onChange={(e) => setUyeNo(e.target.value)}
            required
          />
        </label>
        <button type="submit" disabled={calisiyor}>
          Ödünç ver
        </button>
        <Mesaj mesaj={mesaj} />
      </form>
    </section>
  );
}

function IadeFormu({ onIade }: { onIade: () => void }) {
  const { token } = useOturum();
  const [barkod, setBarkod] = useState('');
  const { calisiyor, mesaj, calistir } = useIslem();

  function gonder(olay: SubmitEvent<HTMLFormElement>) {
    olay.preventDefault();
    void calistir(async () => {
      const nusha = await nushayiBul(barkod, token);
      if (nusha.aktifOduncId === null) throw new Error('Bu nüsha ödünçte değil.');
      await istekGonder(`/oduncler/${nusha.aktifOduncId}/iade`, {
        metot: 'POST',
        token,
      });
      setBarkod('');
      onIade();
      return `"${nusha.kitapBasligi}" iade alındı.`;
    });
  }

  return (
    <section className="kart">
      <h2>İade al</h2>
      <form className="form" onSubmit={gonder}>
        <label>
          Barkod
          <input value={barkod} onChange={(e) => setBarkod(e.target.value)} required />
        </label>
        <button type="submit" disabled={calisiyor}>
          İade al
        </button>
        <Mesaj mesaj={mesaj} />
      </form>
    </section>
  );
}
