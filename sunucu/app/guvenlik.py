"""Şifre özetleme, JWT üretme/çözme ve yetki bağımlılıkları."""

from datetime import UTC, datetime, timedelta

import bcrypt
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.ayarlar import ayarlar
from app.modeller import Kullanici
from app.veritabani import get_db

ALGORITMA = "HS256"

# İstekteki "Authorization: Bearer <token>" başlığını okur; yoksa 401 döner.
oauth2_semasi = OAuth2PasswordBearer(tokenUrl="auth/token")


def sifre_ozetle(sifre: str) -> str:
    return bcrypt.hashpw(sifre.encode(), bcrypt.gensalt()).decode()


def sifre_dogru_mu(sifre: str, ozet: str) -> bool:
    if len(sifre.encode()) > 72:  # bcrypt sınırı; böyle bir şifre kaydedilemez
        return False
    return bcrypt.checkpw(sifre.encode(), ozet.encode())


def token_uret(kullanici_id: int) -> str:
    bitis = datetime.now(UTC) + timedelta(minutes=ayarlar.token_suresi_dakika)
    return jwt.encode(
        {"sub": str(kullanici_id), "exp": bitis},
        ayarlar.secret_key,
        algorithm=ALGORITMA,
    )


def token_sahibi(token: str, db: Session) -> Kullanici | None:
    """Token'ı doğrular ve sahibini getirir; geçersizse None döner."""
    try:
        icerik = jwt.decode(token, ayarlar.secret_key, algorithms=[ALGORITMA])
        kullanici_id = int(icerik["sub"])
    except (jwt.InvalidTokenError, KeyError, ValueError):
        return None
    return db.get(Kullanici, kullanici_id)


def mevcut_kullanici(
    token: str = Depends(oauth2_semasi), db: Session = Depends(get_db)
) -> Kullanici:
    kullanici = token_sahibi(token, db)
    if kullanici is None:
        raise HTTPException(
            status_code=401,
            detail="Oturum geçersiz ya da süresi dolmuş",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return kullanici


def kutuphaneci_gerekli(
    kullanici: Kullanici = Depends(mevcut_kullanici),
) -> Kullanici:
    if kullanici.rol != "kutuphaneci":
        raise HTTPException(status_code=403, detail="Bu işlem için yetkiniz yok")
    return kullanici


def uye_gerekli(kullanici: Kullanici = Depends(mevcut_kullanici)) -> Kullanici:
    if kullanici.rol != "uye":
        raise HTTPException(status_code=403, detail="Bu işlem yalnız üyeler içindir")
    return kullanici
