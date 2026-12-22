import { Route, Routes } from 'react-router';
import { KorunanSayfa } from './bilesenler/KorunanSayfa';
import { Yerlesim } from './bilesenler/Yerlesim';
import { BulunamadiSayfasi } from './sayfalar/BulunamadiSayfasi';
import { GirisSayfasi } from './sayfalar/GirisSayfasi';
import { HesabimSayfasi } from './sayfalar/HesabimSayfasi';
import { KatalogSayfasi } from './sayfalar/KatalogSayfasi';
import { KayitSayfasi } from './sayfalar/KayitSayfasi';
import { KitapDetaySayfasi } from './sayfalar/KitapDetaySayfasi';
import { KutuphaneciPaneli } from './sayfalar/KutuphaneciPaneli';

export function App() {
  return (
    <Routes>
      <Route element={<Yerlesim />}>
        <Route index element={<KatalogSayfasi />} />
        <Route path="kitaplar/:id" element={<KitapDetaySayfasi />} />
        <Route path="giris" element={<GirisSayfasi />} />
        <Route path="kayit" element={<KayitSayfasi />} />
        <Route
          path="hesabim"
          element={
            <KorunanSayfa rol="uye">
              <HesabimSayfasi />
            </KorunanSayfa>
          }
        />
        <Route
          path="kutuphaneci"
          element={
            <KorunanSayfa rol="kutuphaneci">
              <KutuphaneciPaneli />
            </KorunanSayfa>
          }
        />
        <Route path="*" element={<BulunamadiSayfasi />} />
      </Route>
    </Routes>
  );
}
