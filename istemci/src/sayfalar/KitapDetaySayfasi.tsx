import { useState, type ReactNode, type SubmitEvent } from 'react';
import { Link, useNavigate, useParams } from 'react-router';
import { istekGonder } from '../api';
import { useOturum } from '../baglam/OturumContext';
import { NUSHA_ETIKETLERI } from '../bicim';
import { KitapFormu } from '../bilesenler/KitapFormu';
import { Mesaj } from '../bilesenler/Mesaj';
import { Yuklenen } from '../bilesenler/Yuklenen';
import { useIslem } from '../kancalar/useIslem';
import { useYukle } from '../kancalar/useYukle';
import type { KitapDetay, KitapGirdi, Nusha } from '../tipler';

export function KitapDetaySayfasi() {
  const { id } = useParams();
  const { kullanici } = useOturum();
  const { durum, yenile } = useYukle<KitapDetay>(
    (signal) => istekGonder(`/kitaplar/${id}`, { signal }),
    [id],
  );

  return (
    <Yuklenen durum={durum}>
      {(kitap) => (
        <>
          <p>
            <Link to="/">← Katalog</Link>
          </p>
          <h1>{kitap.baslik}</h1>
          <dl className="kunye">
            <dt>Yazar</dt>
            <dd>{kitap.yazar}</dd>
            <dt>Yayın yılı</dt>
            <dd>{kitap.yayinYili}</dd>
            <dt>Kategori</dt>
            <dd>{kitap.kategori}</dd>
            <dt>ISBN</dt>
            <dd>{kitap.isbn}</dd>
          </dl>
          {kullanici?.rol === 'kutuphaneci' ? (
            <KitapYonetimi kitap={kitap} yenile={yenile} />
          ) : (
            <>
              <NushaTablosu nushalar={kitap.nushalar} />
              <RezervasyonKutusu kitap={kitap} />
            </>
          )}
        </>
      )}
    </Yuklenen>
  );
}

interface NushaTablosuProps {
  nushalar: Nusha[];
  /** Kütüphaneciye her satırda gösterilecek düğmeler. */
  islemler?: (nusha: Nusha) => ReactNode;
}

function NushaTablosu({ nushalar, islemler }: NushaTablosuProps) {
  if (nushalar.length === 0) {
    return <p className="bos">Bu kitabın kayıtlı nüshası yok.</p>;
  }
  return (
    <div className="tablo-kutusu">
      <table>
        <caption>Nüshalar</caption>
        <thead>
          <tr>
            <th scope="col">Barkod</th>
            <th scope="col">Durum</th>
            {islemler && <th scope="col">İşlem</th>}
          </tr>
        </thead>
        <tbody>
          {nushalar.map((nusha) => (
            <tr key={nusha.id}>
              <td>{nusha.barkod}</td>
              <td>
                <span className={`rozet ${nusha.durum === 'rafta' ? 'olumlu' : 'notr'}`}>
                  {NUSHA_ETIKETLERI[nusha.durum]}
                </span>
              </td>
              {islemler && <td>{islemler(nusha)}</td>}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function RezervasyonKutusu({ kitap }: { kitap: KitapDetay }) {
  const { kullanici, token } = useOturum();
  const { calisiyor, mesaj, calistir } = useIslem();

  if (kitap.musaitSayisi > 0) {
    return <p>Rafta nüsha var; kütüphaneden doğrudan ödünç alabilirsiniz.</p>;
  }
  if (kullanici === null) {
    return (
      <p>
        Şu an müsait nüsha yok. Rezerve etmek için <Link to="/giris">giriş yapın</Link>.
      </p>
    );
  }

  function rezerveEt() {
    void calistir(async () => {
      await istekGonder('/rezervasyonlar', {
        metot: 'POST',
        govde: { kitapId: kitap.id },
        token,
      });
      return 'Sıraya alındınız. Durumu Hesabım sayfasından izleyebilirsiniz.';
    });
  }

  return (
    <>
      <p>
        {kitap.raftaSayisi > 0
          ? 'Raftaki nüsha sıradaki üyeye ayrıldı.'
          : 'Rafta nüsha yok.'}{' '}
        Rezerve ederseniz sıraya girersiniz.
      </p>
      <button type="button" disabled={calisiyor} onClick={rezerveEt}>
        Rezerve et
      </button>
      <Mesaj mesaj={mesaj} />
    </>
  );
}

function KitapYonetimi({ kitap, yenile }: { kitap: KitapDetay; yenile: () => void }) {
  const { token } = useOturum();
  const yonlendir = useNavigate();
  const [barkod, setBarkod] = useState('');
  const { calisiyor, mesaj, calistir } = useIslem();

  function nushaEkle(olay: SubmitEvent<HTMLFormElement>) {
    olay.preventDefault();
    void calistir(async () => {
      await istekGonder(`/kitaplar/${kitap.id}/nushalar`, {
        metot: 'POST',
        govde: { barkod: barkod.trim() },
        token,
      });
      setBarkod('');
      yenile();
      return 'Nüsha eklendi.';
    });
  }

  function durumDegistir(nusha: Nusha) {
    void calistir(async () => {
      await istekGonder(`/nushalar/${nusha.id}`, {
        metot: 'PUT',
        govde: {
          barkod: nusha.barkod,
          durum: nusha.durum === 'kayip' ? 'rafta' : 'kayip',
        },
        token,
      });
      yenile();
    });
  }

  function nushaSil(nusha: Nusha) {
    if (!window.confirm(`${nusha.barkod} barkodlu nüsha silinsin mi?`)) return;
    void calistir(async () => {
      await istekGonder(`/nushalar/${nusha.id}`, { metot: 'DELETE', token });
      yenile();
      return 'Nüsha silindi.';
    });
  }

  function kitapSil() {
    if (!window.confirm(`"${kitap.baslik}" ve bütün nüshaları silinsin mi?`)) return;
    void calistir(async () => {
      await istekGonder(`/kitaplar/${kitap.id}`, { metot: 'DELETE', token });
      await yonlendir('/');
    });
  }

  async function kitapKaydet(veri: KitapGirdi) {
    await istekGonder(`/kitaplar/${kitap.id}`, { metot: 'PUT', govde: veri, token });
    yenile();
    return 'Kitap güncellendi.';
  }

  return (
    <>
      <NushaTablosu
        nushalar={kitap.nushalar}
        islemler={(nusha) => (
          <div className="dugmeler">
            <button
              type="button"
              className="ikincil"
              disabled={calisiyor || nusha.durum === 'oduncte'}
              onClick={() => durumDegistir(nusha)}
            >
              {nusha.durum === 'kayip' ? 'Rafa koy' : 'Kayıp işaretle'}
            </button>
            <button
              type="button"
              className="tehlikeli"
              disabled={calisiyor || nusha.durum === 'oduncte'}
              onClick={() => nushaSil(nusha)}
            >
              Sil
            </button>
          </div>
        )}
      />
      <form className="satir-form" onSubmit={nushaEkle}>
        <label>
          Yeni nüshanın barkodu
          <input
            value={barkod}
            onChange={(e) => setBarkod(e.target.value)}
            required
            maxLength={30}
          />
        </label>
        <button type="submit" disabled={calisiyor}>
          Nüsha ekle
        </button>
      </form>
      <Mesaj mesaj={mesaj} />

      <details>
        <summary>Kitap bilgilerini düzenle</summary>
        <KitapFormu key={kitap.id} baslangic={kitap} onKaydet={kitapKaydet} />
      </details>
      <button type="button" className="tehlikeli" disabled={calisiyor} onClick={kitapSil}>
        Kitabı sil
      </button>
    </>
  );
}
