"""Ödünç uç noktaları: verme, iade, süre uzatma ve listeler."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.guvenlik import kutuphaneci_gerekli, uye_gerekli
from app.modeller import Kullanici
from app.semalar import OduncCikti, OduncGirdi
from app.servis import KutuphaneServisi
from app.veritabani import get_db

router = APIRouter(prefix="/oduncler", tags=["Ödünç"])
yonetim = [Depends(kutuphaneci_gerekli)]


# Sabit yollu rota, ileride eklenebilecek /oduncler/{odunc_id}'den önce durmalı.
@router.get("/benim", response_model=list[OduncCikti])
def odunclerim(
    uye: Kullanici = Depends(uye_gerekli), db: Session = Depends(get_db)
):
    return KutuphaneServisi(db).uyenin_oduncleri(uye.id)


@router.get("", response_model=list[OduncCikti], dependencies=yonetim)
def oduncleri_listele(
    gecikmis: bool = False,
    sayfa: int = Query(1, ge=1),
    boyut: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return KutuphaneServisi(db).oduncleri_listele(gecikmis, sayfa, boyut)


@router.post("", status_code=201, response_model=OduncCikti, dependencies=yonetim)
def odunc_ver(veri: OduncGirdi, db: Session = Depends(get_db)):
    return KutuphaneServisi(db).odunc_ver(veri)


@router.post("/{odunc_id}/iade", response_model=OduncCikti, dependencies=yonetim)
def iade_al(odunc_id: int, db: Session = Depends(get_db)):
    return KutuphaneServisi(db).iade_al(odunc_id)


@router.post("/{odunc_id}/uzat", response_model=OduncCikti)
def odunc_uzat(
    odunc_id: int,
    uye: Kullanici = Depends(uye_gerekli),
    db: Session = Depends(get_db),
):
    return KutuphaneServisi(db).odunc_uzat(odunc_id, uye.id)
