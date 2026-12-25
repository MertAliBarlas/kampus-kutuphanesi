"""Pydantic modelleri: API'ye giren ve API'den çıkan JSON'un biçimi."""

from typing import Literal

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


# --- Katalog ---


class KitapGirdi(TabanModel):
    baslik: str = Field(min_length=1, max_length=200)
    yazar: str = Field(min_length=1, max_length=200)
    isbn: str = Field(pattern=r"^([0-9]{10}|[0-9]{13})$")
    yayin_yili: int = Field(ge=1000, le=2100)
    kategori: str = Field(min_length=1, max_length=50)


class KitapCikti(KitapGirdi):
    id: int
    rafta_sayisi: int


class NushaGirdi(TabanModel):
    barkod: str = Field(min_length=1, max_length=30)


class NushaGuncelle(NushaGirdi):
    # "oduncte" elle verilemez; yalnız ödünç verme işlemi bu duruma geçirir.
    durum: Literal["rafta", "kayip"]


class NushaCikti(TabanModel):
    id: int
    kitap_id: int
    barkod: str
    durum: str


class NushaPanelCikti(NushaCikti):
    """Kütüphaneci barkodla aradığında dönen, iade için gereken bilgiler."""

    kitap_basligi: str
    aktif_odunc_id: int | None


class KitapDetayCikti(KitapCikti):
    musait_sayisi: int
    nushalar: list[NushaCikti]


# --- Ödünç ---


class OduncGirdi(TabanModel):
    nusha_id: int
    kullanici_id: int


class OduncCikti(TabanModel):
    id: int
    nusha_id: int
    kullanici_id: int
    kullanici_adi: str
    kitap_id: int
    kitap_basligi: str
    barkod: str
    alis_tarihi: str
    son_iade_tarihi: str
    iade_tarihi: str | None
    durum: str
    uzatildi: bool


# --- Rezervasyon ---


class RezervasyonGirdi(TabanModel):
    kitap_id: int


class BildirimCikti(TabanModel):
    """WebSocket üzerinden üyeye giden mesaj."""

    tur: Literal["rezervasyon_hazir"]
    kitap_id: int
    kitap_basligi: str


class RezervasyonCikti(TabanModel):
    id: int
    kitap_id: int
    kullanici_id: int
    kitap_basligi: str
    olusturma_zamani: str
    durum: str
