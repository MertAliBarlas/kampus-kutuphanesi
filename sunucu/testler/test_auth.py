from datetime import UTC, datetime, timedelta

import jwt
import pytest
from fastapi import HTTPException

from app.ayarlar import ayarlar
from app.guvenlik import kutuphaneci_gerekli, uye_gerekli
from app.modeller import Kullanici

KAYIT = {"kullaniciAdi": "ayse", "sifre": "deneme1234"}


def test_kayit_201_ve_sifre_donmez(istemci):
    cevap = istemci.post("/auth/kayit", json=KAYIT)
    assert cevap.status_code == 201
    assert cevap.json() == {"id": 1, "kullaniciAdi": "ayse", "rol": "uye"}


def test_sifre_veritabaninda_ozet_olarak_durur(istemci, db):
    istemci.post("/auth/kayit", json=KAYIT)
    ozet = db.get(Kullanici, 1).sifre_ozeti
    assert ozet != KAYIT["sifre"]
    assert ozet.startswith("$2b$")


def test_kayitta_rol_secilemez(istemci):
    cevap = istemci.post("/auth/kayit", json={**KAYIT, "rol": "kutuphaneci"})
    assert cevap.json()["rol"] == "uye"


def test_ayni_kullanici_adi_409(istemci):
    istemci.post("/auth/kayit", json=KAYIT)
    assert istemci.post("/auth/kayit", json=KAYIT).status_code == 409


@pytest.mark.parametrize("sifre", ["kisa", "ş" * 37])
def test_gecersiz_sifre_422(istemci, sifre):
    cevap = istemci.post("/auth/kayit", json={**KAYIT, "sifre": sifre})
    assert cevap.status_code == 422


def test_giris_ve_ben(istemci, kullanici_ekle, giris_yap):
    kullanici_ekle("ayse")
    cevap = istemci.get("/auth/ben", headers=giris_yap("ayse"))
    assert cevap.status_code == 200
    assert cevap.json()["kullaniciAdi"] == "ayse"


@pytest.mark.parametrize(
    ("ad", "sifre"),
    [("ayse", "yanlis1234"), ("yok", "deneme1234"), ("ayse", "x" * 100)],
)
def test_hatali_giris_401(istemci, kullanici_ekle, ad, sifre):
    kullanici_ekle("ayse")
    cevap = istemci.post("/auth/token", data={"username": ad, "password": sifre})
    assert cevap.status_code == 401


def test_tokensiz_istek_401(istemci):
    assert istemci.get("/auth/ben").status_code == 401


@pytest.mark.parametrize(
    ("anahtar", "dakika"),
    [("baskasinin-uydurdugu-anahtar-0123456789", 5), (ayarlar.secret_key, -5)],
    ids=["sahte_imza", "suresi_dolmus"],
)
def test_gecersiz_token_401(istemci, kullanici_ekle, anahtar, dakika):
    kullanici = kullanici_ekle("ayse")
    bitis = datetime.now(UTC) + timedelta(minutes=dakika)
    token = jwt.encode(
        {"sub": str(kullanici.id), "exp": bitis}, anahtar, algorithm="HS256"
    )
    cevap = istemci.get("/auth/ben", headers={"Authorization": f"Bearer {token}"})
    assert cevap.status_code == 401


def test_rol_bagimliliklari_403():
    uye = Kullanici(kullanici_adi="u", rol="uye")
    gorevli = Kullanici(kullanici_adi="k", rol="kutuphaneci")
    assert kutuphaneci_gerekli(gorevli) is gorevli
    assert uye_gerekli(uye) is uye
    for denetim, yanlis_rol in [(kutuphaneci_gerekli, uye), (uye_gerekli, gorevli)]:
        with pytest.raises(HTTPException) as hata:
            denetim(yanlis_rol)
        assert hata.value.status_code == 403
