import { useState, type SubmitEvent } from 'react';
import { Navigate } from 'react-router';
import { istekGonder } from '../api';
import { useOturum } from '../baglam/OturumContext';
import { Mesaj } from '../bilesenler/Mesaj';
import { useIslem } from '../kancalar/useIslem';

export function KayitSayfasi() {
  const { kullanici, girisYap } = useOturum();
  const [kullaniciAdi, setKullaniciAdi] = useState('');
  const [sifre, setSifre] = useState('');
  const [sifreTekrar, setSifreTekrar] = useState('');
  const { calisiyor, mesaj, calistir } = useIslem();

  if (kullanici) return <Navigate to="/" replace />;

  function gonder(olay: SubmitEvent<HTMLFormElement>) {
    olay.preventDefault();
    void calistir(async () => {
      if (sifre !== sifreTekrar) throw new Error('Şifreler birbirini tutmuyor.');
      await istekGonder('/auth/kayit', {
        metot: 'POST',
        govde: { kullaniciAdi, sifre },
      });
      await girisYap(kullaniciAdi, sifre);
    });
  }

  return (
    <section className="dar">
      <h1>Kayıt ol</h1>
      <form className="form" onSubmit={gonder}>
        <label>
          Kullanıcı adı (3–30 karakter; harf, rakam, alt çizgi)
          <input
            value={kullaniciAdi}
            onChange={(e) => setKullaniciAdi(e.target.value)}
            autoComplete="username"
            required
            minLength={3}
            maxLength={30}
          />
        </label>
        <label>
          Şifre (en az 8 karakter)
          <input
            type="password"
            value={sifre}
            onChange={(e) => setSifre(e.target.value)}
            autoComplete="new-password"
            required
            minLength={8}
          />
        </label>
        <label>
          Şifre (tekrar)
          <input
            type="password"
            value={sifreTekrar}
            onChange={(e) => setSifreTekrar(e.target.value)}
            autoComplete="new-password"
            required
          />
        </label>
        <button type="submit" disabled={calisiyor}>
          Kayıt ol
        </button>
        <Mesaj mesaj={mesaj} />
      </form>
    </section>
  );
}
