"""Pydantic modelleri: API'ye giren ve API'den çıkan JSON'un biçimi."""

from pydantic import BaseModel, ConfigDict, Field, field_validator
from pydantic.alias_generators import to_camel


class TabanModel(BaseModel):
    """Python'da snake_case, JSON'da camelCase kullanılmasını sağlar."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


class KullaniciGirdi(TabanModel):
    # Rol alanı bilerek yok: kimse kendini kütüphaneci olarak kaydedemez.
    kullanici_adi: str = Field(min_length=3, max_length=30, pattern=r"^\w+$")
    sifre: str = Field(min_length=8)

    @field_validator("sifre")
    @classmethod
    def sifre_bcrypt_sinirina_uyar(cls, sifre: str) -> str:
        # bcrypt en çok 72 bayt işler; Türkçe harfler 2 bayt tutar.
        if len(sifre.encode()) > 72:
            raise ValueError("Şifre çok uzun")
        return sifre


class KullaniciCikti(TabanModel):
    # Şifre özeti bilerek yok: cevaplarda asla dönmez.
    id: int
    kullanici_adi: str
    rol: str


class TokenCikti(BaseModel):
    # OAuth2 standardı bu iki adı snake_case bekler, o yüzden TabanModel değil.
    access_token: str
    token_type: str = "bearer"
