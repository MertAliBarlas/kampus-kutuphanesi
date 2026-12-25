from app import hiz_siniri
from testler.conftest import SIFRE


def giris(istemci, sifre: str) -> int:
    cevap = istemci.post("/auth/token", data={"username": "ayse", "password": sifre})
    return cevap.status_code


def test_bes_hatali_giristen_sonra_429(istemci, kullanici_ekle):
    kullanici_ekle("ayse")
    assert [giris(istemci, "yanlis1234") for _ in range(5)] == [401] * 5
    cevap = istemci.post("/auth/token", data={"username": "ayse", "password": SIFRE})
    assert cevap.status_code == 429
    assert 1 <= int(cevap.headers["Retry-After"]) <= 61


def test_basarili_girisler_sinira_sayilmaz(istemci, kullanici_ekle):
    kullanici_ekle("ayse")
    assert [giris(istemci, SIFRE) for _ in range(6)] == [200] * 6


def test_sure_dolunca_yeniden_denenebilir(istemci, kullanici_ekle, monkeypatch):
    kullanici_ekle("ayse")
    for _ in range(5):
        giris(istemci, "yanlis1234")
    gercek = hiz_siniri.time.monotonic
    monkeypatch.setattr(hiz_siniri.time, "monotonic", lambda: gercek() + 61)
    assert giris(istemci, SIFRE) == 200


def test_guvenlik_basliklari(istemci):
    basliklar = istemci.get("/kitaplar").headers
    assert basliklar["X-Content-Type-Options"] == "nosniff"
    assert basliklar["X-Frame-Options"] == "DENY"
    assert basliklar["Referrer-Policy"] == "no-referrer"
    assert "default-src 'none'" in basliklar["Content-Security-Policy"]
    # Swagger arayüzü dış betik yükler; CSP orada uygulanırsa sayfa açılmaz.
    assert "Content-Security-Policy" not in istemci.get("/docs").headers
