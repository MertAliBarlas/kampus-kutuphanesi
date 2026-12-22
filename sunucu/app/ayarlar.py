"""Uygulama ayarları. Gizli değerler koda yazılmaz, .env dosyasından okunur."""

from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

SUNUCU_KLASORU = Path(__file__).resolve().parent.parent


class Ayarlar(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=SUNUCU_KLASORU / ".env", env_file_encoding="utf-8"
    )

    # Varsayılanı yok: .env eksikse uygulama açılışta hata verir.
    secret_key: str = Field(min_length=32)
    token_suresi_dakika: int = 60
    veritabani_url: str = f"sqlite:///{(SUNUCU_KLASORU / 'kutuphane.db').as_posix()}"


ayarlar = Ayarlar()
