import type { ReactNode } from 'react';
import { Navigate, useLocation } from 'react-router';
import { useOturum } from '../baglam/OturumContext';
import type { Rol } from '../tipler';

/** Giriş yapmayanı giriş sayfasına yollar, rolü uymayana uyarı gösterir. */
export function KorunanSayfa({ rol, children }: { rol: Rol; children: ReactNode }) {
  const { kullanici, yukleniyor } = useOturum();
  const konum = useLocation();

  if (yukleniyor) return <p role="status">Yükleniyor…</p>;
  if (kullanici === null) {
    return <Navigate to="/giris" replace state={{ geri: konum.pathname }} />;
  }
  if (kullanici.rol !== rol) {
    return (
      <p className="mesaj hata" role="alert">
        Bu sayfaya erişim yetkiniz yok.
      </p>
    );
  }
  return children;
}
