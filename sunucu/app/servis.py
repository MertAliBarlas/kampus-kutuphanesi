"""İş kuralları: katalog, ödünç ve rezervasyon işlemleri.

Rotalar yalnız HTTP ile ilgilenir; kurallar ve veritabanı sorguları buradadır.
Her işlem tek commit ile biter: ya bütün değişiklikler yazılır ya hiçbiri.
"""

from datetime import datetime, timedelta

from fastapi import HTTPException
from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.modeller import Kitap, Kullanici, Nusha, Odunc, Rezervasyon
from app.semalar import KitapGirdi, NushaGirdi, NushaGuncelle, OduncGirdi

ODUNC_SURESI = timedelta(days=14)
UZATMA_SURESI = timedelta(days=7)
ODUNC_LIMITI = 3
ACIK_REZERVASYON = ("bekliyor", "hazir")


def simdi_metin() -> str:
    return datetime.now().isoformat(timespec="seconds")


class KutuphaneServisi:
    def __init__(self, db: Session) -> None:
        self.db = db
        # Bu işlemde sırası gelenler: (kullanici_id, kitap_id, kitap_basligi)
        self.hazir_olanlar: list[tuple[int, int, str]] = []

    def _kaydet(self, cakisma_mesaji: str) -> None:
        """Commit eder; veritabanı kısıtı çiğnenirse geri alıp 409 döner."""
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise HTTPException(status_code=409, detail=cakisma_mesaji) from None

    # --- Katalog ---

    def kitaplari_listele(
        self, kategori: str | None, q: str | None, sayfa: int, boyut: int
    ) -> list[Kitap]:
        # selectinload: nüshalar kitap başına ayrı sorgu yerine tek sorguda gelir.
        stmt = select(Kitap).options(selectinload(Kitap.nushalar))
        if kategori:
            stmt = stmt.where(Kitap.kategori == kategori)
        if q:
            # autoescape: aranan metindeki % ve _ joker sayılmaz.
            stmt = stmt.where(
                or_(
                    Kitap.baslik.contains(q, autoescape=True),
                    Kitap.yazar.contains(q, autoescape=True),
                )
            )
        stmt = stmt.order_by(Kitap.id).limit(boyut).offset((sayfa - 1) * boyut)
        return list(self.db.execute(stmt).scalars())

    def kategorileri_listele(self) -> list[str]:
        stmt = select(Kitap.kategori).distinct().order_by(Kitap.kategori)
        return list(self.db.execute(stmt).scalars())

    def kitap_getir(self, kitap_id: int) -> Kitap:
        kitap = self.db.get(Kitap, kitap_id)
        if kitap is None:
            raise HTTPException(status_code=404, detail="Kitap bulunamadı")
        return kitap

    def kitap_ekle(self, veri: KitapGirdi) -> Kitap:
        kitap = Kitap(**veri.model_dump())
        self.db.add(kitap)
        self._kaydet("Bu ISBN zaten kayıtlı")
        return kitap

    def kitap_guncelle(self, kitap_id: int, veri: KitapGirdi) -> Kitap:
        kitap = self.kitap_getir(kitap_id)
        for alan, deger in veri.model_dump().items():
            setattr(kitap, alan, deger)
        self._kaydet("Bu ISBN zaten kayıtlı")
        return kitap

    def kitap_sil(self, kitap_id: int) -> None:
        kitap = self.kitap_getir(kitap_id)
        if any(n.durum == "oduncte" for n in kitap.nushalar):
            raise HTTPException(status_code=409, detail="Kitabın aktif ödüncü var")
        self.db.delete(kitap)
        self.db.commit()

    # --- Nüshalar ---

    def _nusha_getir(self, nusha_id: int) -> Nusha:
        nusha = self.db.get(Nusha, nusha_id)
        if nusha is None:
            raise HTTPException(status_code=404, detail="Nüsha bulunamadı")
        return nusha

    def nusha_barkodla_bul(self, barkod: str) -> Nusha:
        stmt = select(Nusha).where(Nusha.barkod == barkod)
        nusha = self.db.execute(stmt).scalar_one_or_none()
        if nusha is None:
            raise HTTPException(status_code=404, detail="Bu barkodda nüsha yok")
        return nusha

    def nusha_ekle(self, kitap_id: int, veri: NushaGirdi) -> Nusha:
        kitap = self.kitap_getir(kitap_id)
        nusha = Nusha(barkod=veri.barkod, kitap_id=kitap.id)
        self.db.add(nusha)
        self._kaydet("Bu barkod zaten kayıtlı")
        self._siradakileri_hazirla(kitap.id)
        self.db.commit()
        return nusha

    def nusha_guncelle(self, nusha_id: int, veri: NushaGuncelle) -> Nusha:
        nusha = self._nusha_getir(nusha_id)
        if nusha.durum == "oduncte":
            raise HTTPException(status_code=409, detail="Önce nüshayı iade alın")
        nusha.barkod = veri.barkod
        nusha.durum = veri.durum
        self._kaydet("Bu barkod zaten kayıtlı")
        self._siradakileri_hazirla(nusha.kitap_id)
        self.db.commit()
        return nusha

    def nusha_sil(self, nusha_id: int) -> None:
        nusha = self._nusha_getir(nusha_id)
        if nusha.durum == "oduncte":
            raise HTTPException(status_code=409, detail="Nüsha ödünçte, silinemez")
        self.db.delete(nusha)
        self.db.commit()

    # --- Ödünç ---

    def _odunc_getir(self, odunc_id: int) -> Odunc:
        odunc = self.db.get(Odunc, odunc_id)
        if odunc is None:
            raise HTTPException(status_code=404, detail="Ödünç kaydı bulunamadı")
        return odunc

    def aktif_odunc_sayisi(self, kullanici_id: int) -> int:
        stmt = (
            select(func.count())
            .select_from(Odunc)
            .where(Odunc.kullanici_id == kullanici_id, Odunc.durum == "aktif")
        )
        return self.db.scalar(stmt) or 0

    def odunc_ver(self, veri: OduncGirdi) -> Odunc:
        nusha = self._nusha_getir(veri.nusha_id)
        uye = self.db.get(Kullanici, veri.kullanici_id)
        if uye is None:
            raise HTTPException(status_code=404, detail="Üye bulunamadı")
        if uye.rol != "uye":
            raise HTTPException(
                status_code=422, detail="Yalnız üyelere ödünç verilebilir"
            )
        if nusha.durum != "rafta":
            raise HTTPException(status_code=409, detail="Nüsha rafta değil")
        if self.aktif_odunc_sayisi(uye.id) >= ODUNC_LIMITI:
            raise HTTPException(status_code=409, detail="Ödünç limiti dolu")

        rezervasyon = self._acik_rezervasyon(nusha.kitap_id, uye.id)
        sirasi_geldi = rezervasyon is not None and rezervasyon.durum == "hazir"
        if not sirasi_geldi and self._musait_sayisi(nusha.kitap_id) <= 0:
            raise HTTPException(
                status_code=409, detail="Nüsha, rezervasyon sahibi için ayrıldı"
            )

        # Buradan commit'e kadar her şey tek transaction'dır.
        simdi = datetime.now()
        nusha.durum = "oduncte"
        if rezervasyon is not None:
            rezervasyon.durum = "tamamlandi"
        odunc = Odunc(
            nusha_id=nusha.id,
            kullanici_id=uye.id,
            alis_tarihi=simdi.isoformat(timespec="seconds"),
            son_iade_tarihi=(simdi + ODUNC_SURESI).isoformat(timespec="seconds"),
        )
        self.db.add(odunc)
        # Aynı anda gelen iki isteği denetim kaçırsa da kısmi indeks yakalar.
        self._kaydet("Nüsha zaten ödünçte")
        return odunc

    def iade_al(self, odunc_id: int) -> Odunc:
        odunc = self._odunc_getir(odunc_id)
        if odunc.durum != "aktif":
            raise HTTPException(status_code=409, detail="Bu ödünç zaten iade edilmiş")
        odunc.durum = "iade_edildi"
        odunc.iade_tarihi = simdi_metin()
        odunc.nusha.durum = "rafta"
        self._siradakileri_hazirla(odunc.nusha.kitap_id)
        self.db.commit()
        return odunc

    def odunc_uzat(self, odunc_id: int, kullanici_id: int) -> Odunc:
        odunc = self._odunc_getir(odunc_id)
        if odunc.kullanici_id != kullanici_id:
            raise HTTPException(status_code=403, detail="Bu ödünç size ait değil")
        if odunc.durum != "aktif":
            raise HTTPException(status_code=409, detail="Bu ödünç iade edilmiş")
        if odunc.uzatildi:
            raise HTTPException(status_code=409, detail="Süre bir kez uzatılabilir")
        if self._rezervasyon_sayisi(odunc.nusha.kitap_id, ACIK_REZERVASYON) > 0:
            raise HTTPException(
                status_code=409, detail="Kitabı bekleyen var, süre uzatılamaz"
            )
        yeni_tarih = datetime.fromisoformat(odunc.son_iade_tarihi) + UZATMA_SURESI
        odunc.son_iade_tarihi = yeni_tarih.isoformat(timespec="seconds")
        odunc.uzatildi = True
        self.db.commit()
        return odunc

    def oduncleri_listele(
        self, gecikmis: bool, sayfa: int, boyut: int
    ) -> list[Odunc]:
        stmt = select(Odunc)
        if gecikmis:
            stmt = stmt.where(
                Odunc.durum == "aktif", Odunc.son_iade_tarihi < simdi_metin()
            )
        stmt = (
            stmt.order_by(Odunc.son_iade_tarihi, Odunc.id)
            .limit(boyut)
            .offset((sayfa - 1) * boyut)
        )
        return list(self.db.execute(stmt).scalars())

    def uyenin_oduncleri(self, kullanici_id: int) -> list[Odunc]:
        stmt = (
            select(Odunc)
            .where(Odunc.kullanici_id == kullanici_id)
            .order_by(Odunc.id.desc())
        )
        return list(self.db.execute(stmt).scalars())

    # --- Rezervasyon ---

    def _rezervasyon_sayisi(self, kitap_id: int, durumlar: tuple[str, ...]) -> int:
        stmt = (
            select(func.count())
            .select_from(Rezervasyon)
            .where(Rezervasyon.kitap_id == kitap_id, Rezervasyon.durum.in_(durumlar))
        )
        return self.db.scalar(stmt) or 0

    def _musait_sayisi(self, kitap_id: int) -> int:
        """Raftaki nüshalardan, sırası gelen üyelere ayrılanlar düşülünce kalan."""
        stmt = (
            select(func.count())
            .select_from(Nusha)
            .where(Nusha.kitap_id == kitap_id, Nusha.durum == "rafta")
        )
        rafta = self.db.scalar(stmt) or 0
        return rafta - self._rezervasyon_sayisi(kitap_id, ("hazir",))

    def _siradakileri_hazirla(self, kitap_id: int) -> None:
        """Müsait nüsha oldukça en eski bekleyen rezervasyonu 'hazir' yapar."""
        stmt = (
            select(Rezervasyon)
            .where(Rezervasyon.kitap_id == kitap_id, Rezervasyon.durum == "bekliyor")
            .order_by(Rezervasyon.id)
            .limit(max(0, self._musait_sayisi(kitap_id)))
        )
        for rezervasyon in self.db.execute(stmt).scalars():
            rezervasyon.durum = "hazir"
            self.hazir_olanlar.append(
                (rezervasyon.kullanici_id, kitap_id, rezervasyon.kitap_basligi)
            )

    def _acik_rezervasyon(
        self, kitap_id: int, kullanici_id: int
    ) -> Rezervasyon | None:
        stmt = select(Rezervasyon).where(
            Rezervasyon.kitap_id == kitap_id,
            Rezervasyon.kullanici_id == kullanici_id,
            Rezervasyon.durum.in_(ACIK_REZERVASYON),
        )
        return self.db.execute(stmt).scalars().first()

    def rezervasyon_ekle(self, kitap_id: int, kullanici_id: int) -> Rezervasyon:
        self.kitap_getir(kitap_id)
        if self._acik_rezervasyon(kitap_id, kullanici_id) is not None:
            raise HTTPException(status_code=409, detail="Zaten sıradasınız")
        if self._musait_sayisi(kitap_id) > 0:
            raise HTTPException(
                status_code=409, detail="Rafta nüsha var, rezervasyon gerekmez"
            )
        rezervasyon = Rezervasyon(
            kitap_id=kitap_id,
            kullanici_id=kullanici_id,
            olusturma_zamani=simdi_metin(),
        )
        self.db.add(rezervasyon)
        self.db.commit()
        return rezervasyon

    def rezervasyon_iptal(self, rez_id: int, kullanici_id: int) -> None:
        rezervasyon = self.db.get(Rezervasyon, rez_id)
        if rezervasyon is None:
            raise HTTPException(status_code=404, detail="Rezervasyon bulunamadı")
        if rezervasyon.kullanici_id != kullanici_id:
            raise HTTPException(status_code=403, detail="Bu rezervasyon size ait değil")
        if rezervasyon.durum not in ACIK_REZERVASYON:
            raise HTTPException(status_code=409, detail="Rezervasyon zaten kapanmış")
        rezervasyon.durum = "iptal"
        self._siradakileri_hazirla(rezervasyon.kitap_id)
        self.db.commit()

    def uyenin_rezervasyonlari(self, kullanici_id: int) -> list[Rezervasyon]:
        stmt = (
            select(Rezervasyon)
            .where(Rezervasyon.kullanici_id == kullanici_id)
            .order_by(Rezervasyon.id.desc())
        )
        return list(self.db.execute(stmt).scalars())
