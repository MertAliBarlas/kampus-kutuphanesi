import { useState, type SubmitEvent } from 'react';
import { Link, Navigate, useLocation } from 'react-router';
import { useOturum } from '../baglam/OturumContext';
import { Mesaj } from '../bilesenler/Mesaj';
import { useIslem } from '../kancalar/useIslem';

export function GirisSayfasi() {
  const { kullanici, girisYap } = useOturum();
  const [kullaniciAdi, setKullaniciAdi] = useState('');
  const [sifre, setSifre] = useState('');
  const { calisiyor, mesaj, calistir } = useIslem();
  // KorunanSayfa buraya yönlendirdiyse girişten sonra o sayfaya dönülür.
  const konum = useLocation() as { state: { geri?: string } | null };

  if (kullanici) return <Navigate to={konum.state?.geri ?? '/'} replace />;

  function gonder(olay: SubmitEvent<HTMLFormElement>) {
    olay.preventDefault();
    void calistir(() => girisYap(kullaniciAdi, sifre));
  }

  return (
    <section className="dar">
      <h1>Giriş</h1>
      <form className="form" onSubmit={gonder}>
        <label>
          Kullanıcı adı
          <input
            value={kullaniciAdi}
            onChange={(e) => setKullaniciAdi(e.target.value)}
            autoComplete="username"
            required
          />
        </label>
        <label>
          Şifre
          <input
            type="password"
            value={sifre}
            onChange={(e) => setSifre(e.target.value)}
            autoComplete="current-password"
            required
          />
        </label>
        <button type="submit" disabled={calisiyor}>
          Giriş yap
        </button>
        <Mesaj mesaj={mesaj} />
      </form>
      <p>
        Hesabınız yok mu? <Link to="/kayit">Kayıt olun</Link>
      </p>
    </section>
  );
}
