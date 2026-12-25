import { Link, NavLink, Outlet } from 'react-router';
import { useOturum } from '../baglam/OturumContext';
import { useRezervasyonBildirimi } from '../kancalar/useRezervasyonBildirimi';

export function Yerlesim() {
  const { kullanici, token, cikisYap } = useOturum();
  const { bildirimler, temizle } = useRezervasyonBildirimi(
    kullanici?.rol === 'uye' ? token : null,
  );

  return (
    <>
      <header className="ust-cubuk">
        <Link to="/" className="marka">
          Kampüs Kütüphanesi
        </Link>
        <nav aria-label="Ana menü">
          <NavLink to="/" end>
            Katalog
          </NavLink>
          {kullanici?.rol === 'uye' && <NavLink to="/hesabim">Hesabım</NavLink>}
          {kullanici?.rol === 'kutuphaneci' && (
            <NavLink to="/kutuphaneci">Kütüphaneci paneli</NavLink>
          )}
          {kullanici ? (
            <>
              <span className="kullanici-adi">{kullanici.kullaniciAdi}</span>
              <button type="button" className="ikincil" onClick={cikisYap}>
                Çıkış
              </button>
            </>
          ) : (
            <>
              <NavLink to="/giris">Giriş</NavLink>
              <NavLink to="/kayit">Kayıt ol</NavLink>
            </>
          )}
        </nav>
      </header>
      {/* role="status": ekran okuyucu yeni bildirimi kendiliğinden okur. */}
      <div role="status">
        {bildirimler.length > 0 && (
          <div className="bildirim">
            <span>
              Rezervasyonunuz hazır:{' '}
              {bildirimler.map((b) => b.kitapBasligi).join(', ')}
            </span>
            <Link to="/hesabim">Hesabıma git</Link>
            <button type="button" className="ikincil" onClick={temizle}>
              Kapat
            </button>
          </div>
        )}
      </div>
      <main>
        {/* Sayfalar, bildirim gelince listesini yenileyebilsin diye sayıyı alır. */}
        <Outlet context={bildirimler.length} />
      </main>
    </>
  );
}
