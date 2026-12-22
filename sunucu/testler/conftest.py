"""Testlerin ortak hazırlığı: her test boş, bellekte duran bir veritabanı alır."""

import os

# app içe aktarılmadan önce ayarlanmalı; testler gerçek .env'e ihtiyaç duymaz.
os.environ["SECRET_KEY"] = "yalniz-testlerde-kullanilan-anahtar-0123456789"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.guvenlik import sifre_ozetle
from app.main import app
from app.modeller import Kullanici
from app.veritabani import Base, get_db

SIFRE = "deneme1234"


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
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def kullanici_ekle(db):
    def ekle(ad: str, rol: str = "uye") -> Kullanici:
        kullanici = Kullanici(
            kullanici_adi=ad, sifre_ozeti=sifre_ozetle(SIFRE), rol=rol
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
