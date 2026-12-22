import { useState, type ChangeEvent, type SubmitEvent } from 'react';
import { useIslem } from '../kancalar/useIslem';
import type { KitapGirdi } from '../tipler';
import { Mesaj } from './Mesaj';

const BOS_KITAP = { baslik: '', yazar: '', isbn: '', yayinYili: '', kategori: '' };

interface KitapFormuProps {
  /** Verilirse form düzenleme için bu değerlerle açılır. */
  baslangic?: KitapGirdi;
  onKaydet: (veri: KitapGirdi) => Promise<string | void>;
}

/** Yeni kitap ekleme ve düzenlemede ortak kullanılan kontrollü form. */
export function KitapFormu({ baslangic, onKaydet }: KitapFormuProps) {
  const [alanlar, setAlanlar] = useState(
    baslangic
      ? {
          baslik: baslangic.baslik,
          yazar: baslangic.yazar,
          isbn: baslangic.isbn,
          yayinYili: String(baslangic.yayinYili),
          kategori: baslangic.kategori,
        }
      : BOS_KITAP,
  );
  const { calisiyor, mesaj, calistir } = useIslem();

  function degistir(olay: ChangeEvent<HTMLInputElement>) {
    const { name, value } = olay.target;
    setAlanlar((onceki) => ({ ...onceki, [name]: value }));
  }

  function gonder(olay: SubmitEvent<HTMLFormElement>) {
    olay.preventDefault();
    void calistir(() =>
      onKaydet({ ...alanlar, yayinYili: Number(alanlar.yayinYili) }),
    );
  }

  return (
    <form className="form" onSubmit={gonder}>
      <label>
        Başlık
        <input name="baslik" value={alanlar.baslik} onChange={degistir} required maxLength={200} />
      </label>
      <label>
        Yazar
        <input name="yazar" value={alanlar.yazar} onChange={degistir} required maxLength={200} />
      </label>
      <label>
        ISBN (10 ya da 13 rakam)
        <input
          name="isbn"
          value={alanlar.isbn}
          onChange={degistir}
          required
          inputMode="numeric"
          pattern="[0-9]{10}|[0-9]{13}"
          title="Tire kullanmadan 10 ya da 13 rakam"
        />
      </label>
      <label>
        Yayın yılı
        <input
          name="yayinYili"
          type="number"
          min={1000}
          max={2100}
          value={alanlar.yayinYili}
          onChange={degistir}
          required
        />
      </label>
      <label>
        Kategori
        <input name="kategori" value={alanlar.kategori} onChange={degistir} required maxLength={50} />
      </label>
      <button type="submit" disabled={calisiyor}>
        Kaydet
      </button>
      <Mesaj mesaj={mesaj} />
    </form>
  );
}
