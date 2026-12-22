# Kampüs Kütüphanesi Ödünç ve Rezervasyon Sistemi

KTÜ Bilgisayar Bilimleri, Web Programlama (IST4017) dönem projesi, 2026–2027 Güz.
Hazırlayan: Mert Ali Barlas (439253)

Üyelerin katalogda arama yapıp nüsha durumlarını görebildiği ve ödünçteki kitapları
rezerve edebildiği; kütüphanecinin ödünç verme, iade alma ve gecikme takibini
yaptığı bir web uygulaması.

## Teknolojiler

- **Ön yüz (`istemci/`):** React 19, TypeScript, Vite, react-router, düz CSS
- **Arka uç (`sunucu/`):** Python 3.12, FastAPI, Pydantic 2, SQLAlchemy 2, SQLite
- **Kimlik doğrulama:** OAuth2 password akışı, JWT (PyJWT), bcrypt
- **Test:** pytest, FastAPI TestClient

## Kurulum

Gerekenler: Python 3.12, Node.js 24 (en az 22) ve npm.

### 1. Sunucu

Windows (PowerShell):

```powershell
cd sunucu
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

macOS / Linux: `python3.12 -m venv .venv`, sonra aşağıdaki komutlarda
`.venv\Scripts\python.exe` yerine `.venv/bin/python`, `Copy-Item` yerine `cp` kullanın.

`.env` içindeki `SECRET_KEY` değerini değiştirin. En az 32 karakter olmalıdır; örnek
değer bilerek kısadır, değiştirilmezse sunucu açılmaz. Anahtar üretmek için:

```powershell
.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"
```

### 2. İstemci

```powershell
cd istemci
npm install
```

## Çalıştırma

Örnek veriyi yükleyin (`sunucu` klasöründe, bir kez):

```powershell
.venv\Scripts\python.exe -m app.tohum
```

Sunucuyu başlatın (`sunucu` klasöründe):

```powershell
.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

İkinci bir terminalde ön yüzü başlatın (`istemci` klasöründe):

```powershell
npm run dev
```

- Uygulama: <http://localhost:5173>
- API belgeleri: <http://localhost:8000/docs>

Örnek veriye baştan dönmek için sunucuyu durdurun, `sunucu/kutuphane.db` dosyasını
silin ve tohum komutunu yeniden çalıştırın.

## Deneme hesapları

| Kullanıcı adı | Şifre | Rol | Üye no |
|---|---|---|---|
| `kutuphaneci` | `kutuphane123` | Kütüphaneci | – |
| `ayse` | `kutuphane123` | Üye (gecikmiş bir ödüncü var) | 2 |
| `mehmet` | `kutuphane123` | Üye (bekleyen bir rezervasyonu var) | 3 |

Bu hesaplar yalnız yerel deneme içindir. Örnek kitapların ISBN'leri uydurmadır.

## Testler ve denetimler

`sunucu` klasöründe:

```powershell
.venv\Scripts\python.exe -m pytest
```

`istemci` klasöründe:

```powershell
npx tsc --noEmit
npm run build
```

## Uç noktalar

| Metot | Yol | Erişim | Açıklama |
|---|---|---|---|
| POST | `/auth/kayit` | Herkes | Üye kaydı |
| POST | `/auth/token` | Herkes | Giriş, JWT döner |
| GET | `/auth/ben` | Giriş yapmış | Oturum sahibi |
| GET | `/kitaplar` | Herkes | Sorgu: `kategori`, `q`, `sayfa`, `boyut` |
| GET | `/kitaplar/{kitap_id}` | Herkes | Kitap, nüshaları, rafta ve müsait sayısı |
| GET | `/kategoriler` | Herkes | Kategori adları |
| POST | `/kitaplar` | Kütüphaneci | Kitap ekle |
| PUT, DELETE | `/kitaplar/{kitap_id}` | Kütüphaneci | Düzenle, sil |
| POST | `/kitaplar/{kitap_id}/nushalar` | Kütüphaneci | Nüsha ekle |
| GET | `/nushalar/barkod/{barkod}` | Kütüphaneci | Barkodla nüsha bul |
| PUT, DELETE | `/nushalar/{nusha_id}` | Kütüphaneci | Barkod/durum değiştir, sil |
| GET | `/oduncler` | Kütüphaneci | Sorgu: `gecikmis`, `sayfa`, `boyut` |
| POST | `/oduncler` | Kütüphaneci | Ödünç ver |
| POST | `/oduncler/{odunc_id}/iade` | Kütüphaneci | İade al |
| GET | `/oduncler/benim` | Üye | Kendi ödünçleri |
| POST | `/oduncler/{odunc_id}/uzat` | Üye (sahibi) | 7 gün uzat |
| POST | `/rezervasyonlar` | Üye | Sıraya gir |
| GET | `/rezervasyonlar/benim` | Üye | Kendi rezervasyonları |
| DELETE | `/rezervasyonlar/{rez_id}` | Üye (sahibi) | İptal et |

## Ek puan maddeleri ve nasıl denenecekleri

- **E4, metin araması:** Katalogda arama kutusuna `sabahattin` yazın ya da
  <http://localhost:8000/kitaplar?q=kod&sayfa=1&boyut=5> adresini açın. Arama başlık ve
  yazarda yapılır, sayfalama ve kategoriyle birlikte çalışır.
- **E5, süre uzatma:** `ayse` ile girip Hesabım sayfasında *Temiz Kod* için "7 gün uzat"a
  basın; tarih ilerler ve düğme kaybolur (ikinci kez uzatılamaz). *Kürk Mantolu Madonna*
  için basınca Mehmet sırada beklediğinden 409 döner. Testler:
  `testler/test_oduncler.py` içindeki üç `uzat` testi.

## Bilinen eksikler

- Sırası gelen üyeye ayrılan nüshanın süresi dolmaz; üye almaya gelmezse rezervasyonu
  kendisi iptal etmelidir.
- Rezervasyonun hazır olduğu canlı bildirilmez, Hesabım sayfasında görülür.
- SQLite'ın `LIKE` araması büyük/küçük harf farkını yalnız İngilizce harflerde yok sayar;
  `ş/Ş`, `i/İ` gibi harflerde aynen yazmak gerekir.
- Token 60 dakika geçerlidir ve yenilenmez; süre dolunca yeniden giriş yapılır.
- "En çok 3 aktif ödünç" ve "kitap başına tek açık rezervasyon" kuralları yalnız uygulama
  kodunda denetlenir; tam eşzamanlı isteklere karşı veritabanı kısıtı yoktur.
