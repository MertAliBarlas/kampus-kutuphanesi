"""Örnek veri yükler: python -m app.tohum

Dolu bir veritabanına dokunmaz; baştan başlamak için kutuphane.db silinir.
"""

from datetime import datetime, timedelta

from sqlalchemy import select

from app.guvenlik import sifre_ozetle
from app.modeller import Kitap, Kullanici, Nusha, Odunc, Rezervasyon
from app.veritabani import Base, OturumFabrikasi, engine

DENEME_SIFRESI = "kutuphane123"

# başlık, yazar, ISBN, yayın yılı, kategori, nüsha sayısı
KITAPLAR = [
    ("Tutunamayanlar", "Oğuz Atay", "9780000000001", 1972, "Roman", 2),
    ("Kürk Mantolu Madonna", "Sabahattin Ali", "9780000000002", 1943, "Roman", 1),
    ("İnce Memed", "Yaşar Kemal", "9780000000003", 1955, "Roman", 2),
    ("Saatleri Ayarlama Enstitüsü", "Ahmet Hamdi Tanpınar", "9780000000004", 1961, "Roman", 1),
    ("Temiz Kod", "Robert C. Martin", "9780000000005", 2008, "Bilgisayar & Yazılım", 2),
    ("Algoritmalara Giriş", "Thomas H. Cormen", "9780000000006", 1990, "Bilgisayar & Yazılım", 1),
    ("Tasarım Desenleri", "Erich Gamma", "9780000000007", 1994, "Bilgisayar & Yazılım", 1),
    ("Yapay Zekâ: Modern Bir Yaklaşım", "Stuart Russell", "9780000000008", 1995, "Bilgisayar & Yazılım", 1),
    ("Nutuk", "Mustafa Kemal Atatürk", "9780000000009", 1927, "Tarih", 3),
    ("Sapiens", "Yuval Noah Harari", "9780000000010", 2011, "Tarih", 1),
    ("Kozmos", "Carl Sagan", "9780000000011", 1980, "Bilim", 1),
    ("Zamanın Kısa Tarihi", "Stephen Hawking", "9780000000012", 1988, "Bilim", 2),
    ("Türlerin Kökeni", "Charles Darwin", "9780000000013", 1859, "Bilim", 1),
    ("Devlet", "Platon", "9780000000014", 1888, "Felsefe", 1),
]


def yukle() -> None:
    Base.metadata.create_all(engine)
    with OturumFabrikasi() as db:
        if db.execute(select(Kullanici)).scalars().first() is not None:
            print("Veritabanı boş değil, hiçbir şey değiştirilmedi.")
            print("Baştan başlamak için sunucuyu durdurup kutuphane.db'yi silin.")
            return

        ozet = sifre_ozetle(DENEME_SIFRESI)
        gorevli = Kullanici(
            kullanici_adi="kutuphaneci", sifre_ozeti=ozet, rol="kutuphaneci"
        )
        ayse = Kullanici(kullanici_adi="ayse", sifre_ozeti=ozet)
        mehmet = Kullanici(kullanici_adi="mehmet", sifre_ozeti=ozet)
        db.add_all([gorevli, ayse, mehmet])

        kitaplar = []
        barkod_no = 1
        for baslik, yazar, isbn, yil, kategori, adet in KITAPLAR:
            kitap = Kitap(
                baslik=baslik, yazar=yazar, isbn=isbn, yayin_yili=yil, kategori=kategori
            )
            for _ in range(adet):
                kitap.nushalar.append(Nusha(barkod=f"B{barkod_no:03d}"))
                barkod_no += 1
            kitaplar.append(kitap)
        db.add_all(kitaplar)
        db.flush()  # commit etmeden kimlik numaralarını üretir

        simdi = datetime.now()

        def tarih(gun: int) -> str:
            return (simdi + timedelta(days=gun)).isoformat(timespec="seconds")

        def odunc(kitap: Kitap, uye: Kullanici, gun_once: int) -> None:
            nusha = kitap.nushalar[0]
            nusha.durum = "oduncte"
            db.add(
                Odunc(
                    nusha_id=nusha.id,
                    kullanici_id=uye.id,
                    alis_tarihi=tarih(-gun_once),
                    son_iade_tarihi=tarih(14 - gun_once),
                )
            )

        odunc(kitaplar[1], ayse, gun_once=20)  # 6 gün gecikmiş
        odunc(kitaplar[4], ayse, gun_once=3)
        odunc(kitaplar[9], mehmet, gun_once=5)
        db.add(
            Odunc(  # iade edilmiş eski bir kayıt
                nusha_id=kitaplar[10].nushalar[0].id,
                kullanici_id=ayse.id,
                alis_tarihi=tarih(-40),
                son_iade_tarihi=tarih(-26),
                iade_tarihi=tarih(-30),
                durum="iade_edildi",
            )
        )
        db.add(
            Rezervasyon(  # Mehmet, Ayşe'deki kitabı bekliyor
                kitap_id=kitaplar[1].id,
                kullanici_id=mehmet.id,
                olusturma_zamani=tarih(-2),
            )
        )
        db.commit()

    print("Örnek veri yüklendi. Hesaplar: kutuphaneci, ayse, mehmet")
    print(f"Hepsinin şifresi: {DENEME_SIFRESI}")


if __name__ == "__main__":
    yukle()
