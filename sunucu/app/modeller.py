"""ORM modelleri: her sınıf veritabanında bir tabloya karşılık gelir.

Tarihler ISO 8601 metni olarak saklanır; bu biçimde alfabetik sıra
zaman sırasıyla aynıdır, dolayısıyla sorguda < ve > ile karşılaştırılabilir.
"""

from sqlalchemy import ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.veritabani import Base


class Kullanici(Base):
    __tablename__ = "kullanicilar"

    id: Mapped[int] = mapped_column(primary_key=True)
    kullanici_adi: Mapped[str] = mapped_column(unique=True)
    sifre_ozeti: Mapped[str]
    rol: Mapped[str] = mapped_column(default="uye")  # uye / kutuphaneci


class Kitap(Base):
    """Katalogdaki eser. Raftaki fiziksel kopyalar Nusha tablosundadır."""

    __tablename__ = "kitaplar"

    id: Mapped[int] = mapped_column(primary_key=True)
    baslik: Mapped[str]
    yazar: Mapped[str]
    isbn: Mapped[str] = mapped_column(unique=True)
    yayin_yili: Mapped[int]
    kategori: Mapped[str]

    nushalar: Mapped[list["Nusha"]] = relationship(
        back_populates="kitap", cascade="all, delete-orphan"
    )
    rezervasyonlar: Mapped[list["Rezervasyon"]] = relationship(
        back_populates="kitap", cascade="all, delete-orphan"
    )

    @property
    def rafta_sayisi(self) -> int:
        return sum(n.durum == "rafta" for n in self.nushalar)

    @property
    def musait_sayisi(self) -> int:
        """Raftakilerden, sırası gelen üyelere ayrılanlar düşülünce kalan."""
        ayrilan = sum(r.durum == "hazir" for r in self.rezervasyonlar)
        return max(0, self.rafta_sayisi - ayrilan)


class Nusha(Base):
    """Bir kitabın barkodlu, tek bir fiziksel kopyası."""

    __tablename__ = "nushalar"

    id: Mapped[int] = mapped_column(primary_key=True)
    kitap_id: Mapped[int] = mapped_column(ForeignKey("kitaplar.id"))
    barkod: Mapped[str] = mapped_column(unique=True)
    durum: Mapped[str] = mapped_column(default="rafta")  # rafta / oduncte / kayip

    kitap: Mapped["Kitap"] = relationship(back_populates="nushalar")
    oduncler: Mapped[list["Odunc"]] = relationship(
        back_populates="nusha", cascade="all, delete-orphan"
    )

    @property
    def kitap_basligi(self) -> str:
        return self.kitap.baslik

    @property
    def aktif_odunc_id(self) -> int | None:
        return next((o.id for o in self.oduncler if o.durum == "aktif"), None)


class Odunc(Base):
    """Bir nüshanın bir üyeye verilmesi. İade edilince silinmez, durumu değişir."""

    __tablename__ = "oduncler"

    id: Mapped[int] = mapped_column(primary_key=True)
    nusha_id: Mapped[int] = mapped_column(ForeignKey("nushalar.id"))
    kullanici_id: Mapped[int] = mapped_column(ForeignKey("kullanicilar.id"))
    alis_tarihi: Mapped[str]
    son_iade_tarihi: Mapped[str]
    iade_tarihi: Mapped[str | None]
    durum: Mapped[str] = mapped_column(default="aktif")  # aktif / iade_edildi
    uzatildi: Mapped[bool] = mapped_column(default=False)  # süre bir kez uzatılabilir

    nusha: Mapped["Nusha"] = relationship(back_populates="oduncler")
    kullanici: Mapped["Kullanici"] = relationship()

    # API cevabında kimlik numaralarının yanında okunur bilgiler de dönsün diye.
    @property
    def kullanici_adi(self) -> str:
        return self.kullanici.kullanici_adi

    @property
    def barkod(self) -> str:
        return self.nusha.barkod

    @property
    def kitap_id(self) -> int:
        return self.nusha.kitap_id

    @property
    def kitap_basligi(self) -> str:
        return self.nusha.kitap.baslik


# Kısmi UNIQUE indeks: aynı nüsha için yalnız bir "aktif" kayıt olabilir.
# İade edilmiş eski kayıtlar koşulun dışında kaldığı için serbestçe birikir.
Index(
    "ux_oduncler_aktif_nusha",
    Odunc.nusha_id,
    unique=True,
    sqlite_where=(Odunc.durum == "aktif"),
)


class Rezervasyon(Base):
    """Rafta nüshası kalmamış bir kitap için üyenin sıraya girmesi."""

    __tablename__ = "rezervasyonlar"

    id: Mapped[int] = mapped_column(primary_key=True)
    kitap_id: Mapped[int] = mapped_column(ForeignKey("kitaplar.id"))
    kullanici_id: Mapped[int] = mapped_column(ForeignKey("kullanicilar.id"))
    olusturma_zamani: Mapped[str]
    # bekliyor / hazir / iptal / tamamlandi
    durum: Mapped[str] = mapped_column(default="bekliyor")

    kitap: Mapped["Kitap"] = relationship(back_populates="rezervasyonlar")
    kullanici: Mapped["Kullanici"] = relationship()

    @property
    def kitap_basligi(self) -> str:
        return self.kitap.baslik
