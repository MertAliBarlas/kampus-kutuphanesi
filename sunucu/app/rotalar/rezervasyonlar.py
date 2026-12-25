"""Rezervasyon uç noktaları. Kullanıcı gövdeden değil, token'dan belirlenir."""

from fastapi import APIRouter, BackgroundTasks, Depends
from sqlalchemy.orm import Session

from app.bildirimler import siradakilere_bildir
from app.guvenlik import uye_gerekli
from app.modeller import Kullanici
from app.semalar import RezervasyonCikti, RezervasyonGirdi
from app.servis import KutuphaneServisi
from app.veritabani import get_db

router = APIRouter(prefix="/rezervasyonlar", tags=["Rezervasyon"])


@router.get("/benim", response_model=list[RezervasyonCikti])
def rezervasyonlarim(
    uye: Kullanici = Depends(uye_gerekli), db: Session = Depends(get_db)
):
    return KutuphaneServisi(db).uyenin_rezervasyonlari(uye.id)


@router.post("", status_code=201, response_model=RezervasyonCikti)
def rezervasyon_ekle(
    veri: RezervasyonGirdi,
    uye: Kullanici = Depends(uye_gerekli),
    db: Session = Depends(get_db),
):
    return KutuphaneServisi(db).rezervasyon_ekle(veri.kitap_id, uye.id)


@router.delete("/{rez_id}", status_code=204)
def rezervasyon_iptal(
    rez_id: int,
    arka_plan: BackgroundTasks,
    uye: Kullanici = Depends(uye_gerekli),
    db: Session = Depends(get_db),
) -> None:
    servis = KutuphaneServisi(db)
    servis.rezervasyon_iptal(rez_id, uye.id)
    siradakilere_bildir(servis, arka_plan)
