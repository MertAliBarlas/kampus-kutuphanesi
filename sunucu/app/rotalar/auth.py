"""Kayıt, giriş ve oturum sahibini öğrenme uç noktaları."""

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.guvenlik import mevcut_kullanici, sifre_dogru_mu, sifre_ozetle, token_uret
from app.hiz_siniri import giris_siniri, istemci_adresi
from app.modeller import Kullanici
from app.semalar import KullaniciCikti, KullaniciGirdi, TokenCikti
from app.veritabani import get_db

router = APIRouter(prefix="/auth", tags=["Kimlik doğrulama"])


@router.post("/kayit", status_code=201, response_model=KullaniciCikti)
def kayit(veri: KullaniciGirdi, db: Session = Depends(get_db)):
    kullanici = Kullanici(
        kullanici_adi=veri.kullanici_adi, sifre_ozeti=sifre_ozetle(veri.sifre)
    )
    db.add(kullanici)
    try:
        db.commit()
    except IntegrityError:  # kullanici_adi sütunundaki UNIQUE kısıtı
        db.rollback()
        raise HTTPException(
            status_code=409, detail="Bu kullanıcı adı alınmış"
        ) from None
    return kullanici


@router.post("/token", response_model=TokenCikti)
def giris(
    istek: Request,
    form: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    adres = istemci_adresi(istek)
    deneme = giris_siniri.dene(adres)  # sınır dolduysa şifreye bakılmadan 429
    stmt = select(Kullanici).where(Kullanici.kullanici_adi == form.username)
    kullanici = db.execute(stmt).scalar_one_or_none()
    # Hangisinin yanlış olduğu söylenmez; yoksa kayıtlı adlar tahmin edilebilir.
    if kullanici is None or not sifre_dogru_mu(form.password, kullanici.sifre_ozeti):
        raise HTTPException(
            status_code=401,
            detail="Kullanıcı adı ya da şifre hatalı",
            headers={"WWW-Authenticate": "Bearer"},
        )
    giris_siniri.geri_al(adres, deneme)
    return TokenCikti(access_token=token_uret(kullanici.id))


@router.get("/ben", response_model=KullaniciCikti)
def ben(kullanici: Kullanici = Depends(mevcut_kullanici)):
    return kullanici
