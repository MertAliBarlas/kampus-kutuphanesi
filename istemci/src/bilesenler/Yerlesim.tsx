import { Link, NavLink, Outlet } from 'react-router';
import { useOturum } from '../baglam/OturumContext';

export function Yerlesim() {
  const { kullanici, cikisYap } = useOturum();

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
      <main>
        <Outlet />
      </main>
    </>
  );
}
