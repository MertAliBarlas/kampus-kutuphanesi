"""Testlerin ortak hazırlığı: her test boş, bellekte duran bir veritabanı alır."""

import os

# app içe aktarılmadan önce ayarlanmalı; testler gerçek .env'e ihtiyaç duymaz.
os.environ["SECRET_KEY"] = "yalniz-testlerde-kullanilan-anahtar-0123456789"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.guvenlik import sifre_ozetle, token_uret
from app.hiz_siniri import giris_siniri
from app.main import app
from app.modeller import Kitap, Kullanici, Nusha
from app.veritabani import Base, get_db

SIFRE = "deneme1234"
SIFRE_OZETI = sifre_ozetle(SIFRE)  # bcrypt bilerek yavaştır; bir kez hesaplanır


@pytest.fixture
def db():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,  # bellek içi veritabanı tek bağlantıda yaşar
    )
    Base.metadata.create_all(engine)
    with Session(engine) as oturum:
        yield oturum
    engine.dispose()


@pytest.fixture
def istemci(db):
    app.dependency_overrides[get_db] = lambda: db
    giris_siniri.denemeler.clear()  # sayaç testler arasında taşınmasın
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def kullanici_ekle(db):
    def ekle(ad: str, rol: str = "uye") -> Kullanici:
        kullanici = Kullanici(
            kullanici_adi=ad, sifre_ozeti=SIFRE_OZETI, rol=rol
        )
        db.add(kullanici)
        db.commit()
        return kullanici

    return ekle


@pytest.fixture
def giris_yap(istemci):
    """Giriş yapar, isteklere eklenecek Authorization başlığını döndürür."""

    def giris(ad: str) -> dict[str, str]:
        cevap = istemci.post(
            "/auth/token", data={"username": ad, "password": SIFRE}
        )
        assert cevap.status_code == 200
        return {"Authorization": f"Bearer {cevap.json()['access_token']}"}

    return giris


@pytest.fixture
def oturum(kullanici_ekle):
    """Kullanıcı ekler; kimliğini ve Authorization başlığını döndürür."""

    def ac(ad: str, rol: str = "uye") -> tuple[int, dict[str, str]]:
        kullanici = kullanici_ekle(ad, rol)
        return kullanici.id, {"Authorization": f"Bearer {token_uret(kullanici.id)}"}

    return ac


@pytest.fixture
def gorevli(oturum):
    return oturum("gorevli", "kutuphaneci")[1]


@pytest.fixture
def kitap_ekle(db):
    """Verilen sayıda nüshası olan bir kitap ekler."""
    sayac = 0

    def ekle(nusha_sayisi: int = 1, kategori: str = "Roman", **alanlar) -> Kitap:
        nonlocal sayac
        sayac += 1
        degerler = {"baslik": f"Kitap {sayac}", "yazar": "Yazar"} | alanlar
        kitap = Kitap(
            isbn=f"{sayac:013d}", yayin_yili=2000, kategori=kategori, **degerler
        )
        for i in range(nusha_sayisi):
            kitap.nushalar.append(Nusha(barkod=f"K{sayac}-{i}"))
        db.add(kitap)
        db.commit()
        return kitap

    return ekle
