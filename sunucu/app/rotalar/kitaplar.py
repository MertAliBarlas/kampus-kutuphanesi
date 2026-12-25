"""Katalog uç noktaları: okuma herkese, yönetim kütüphaneciye açıktır."""

from fastapi import APIRouter, BackgroundTasks, Depends, Query
from sqlalchemy.orm import Session

from app.bildirimler import siradakilere_bildir
from app.guvenlik import kutuphaneci_gerekli
from app.semalar import (
    KitapCikti,
    KitapDetayCikti,
    KitapGirdi,
    NushaCikti,
    NushaGirdi,
    NushaGuncelle,
    NushaPanelCikti,
)
from app.servis import KutuphaneServisi
from app.veritabani import get_db

router = APIRouter(tags=["Katalog"])
yonetim = [Depends(kutuphaneci_gerekli)]


@router.get("/kitaplar", response_model=list[KitapCikti])
def kitaplari_listele(
    kategori: str | None = Query(None, max_length=50),
    q: str | None = Query(None, max_length=100),
    sayfa: int = Query(1, ge=1),
    boyut: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db),
):
    return KutuphaneServisi(db).kitaplari_listele(kategori, q, sayfa, boyut)


@router.get("/kategoriler", response_model=list[str])
def kategorileri_listele(db: Session = Depends(get_db)):
    return KutuphaneServisi(db).kategorileri_listele()


@router.get("/kitaplar/{kitap_id}", response_model=KitapDetayCikti)
def kitap_getir(kitap_id: int, db: Session = Depends(get_db)):
    return KutuphaneServisi(db).kitap_getir(kitap_id)


@router.post(
    "/kitaplar", status_code=201, response_model=KitapCikti, dependencies=yonetim
)
def kitap_ekle(veri: KitapGirdi, db: Session = Depends(get_db)):
    return KutuphaneServisi(db).kitap_ekle(veri)


@router.put(
    "/kitaplar/{kitap_id}", response_model=KitapCikti, dependencies=yonetim
)
def kitap_guncelle(kitap_id: int, veri: KitapGirdi, db: Session = Depends(get_db)):
    return KutuphaneServisi(db).kitap_guncelle(kitap_id, veri)


@router.delete("/kitaplar/{kitap_id}", status_code=204, dependencies=yonetim)
def kitap_sil(kitap_id: int, db: Session = Depends(get_db)) -> None:
    KutuphaneServisi(db).kitap_sil(kitap_id)


@router.post(
    "/kitaplar/{kitap_id}/nushalar",
    status_code=201,
    response_model=NushaCikti,
    dependencies=yonetim,
)
def nusha_ekle(
    kitap_id: int,
    veri: NushaGirdi,
    arka_plan: BackgroundTasks,
    db: Session = Depends(get_db),
):
    servis = KutuphaneServisi(db)
    nusha = servis.nusha_ekle(kitap_id, veri)
    siradakilere_bildir(servis, arka_plan)
    return nusha


@router.get(
    "/nushalar/barkod/{barkod}",
    response_model=NushaPanelCikti,
    dependencies=yonetim,
)
def nusha_barkodla_bul(barkod: str, db: Session = Depends(get_db)):
    return KutuphaneServisi(db).nusha_barkodla_bul(barkod)


@router.put(
    "/nushalar/{nusha_id}", response_model=NushaCikti, dependencies=yonetim
)
def nusha_guncelle(
    nusha_id: int,
    veri: NushaGuncelle,
    arka_plan: BackgroundTasks,
    db: Session = Depends(get_db),
):
    servis = KutuphaneServisi(db)
    nusha = servis.nusha_guncelle(nusha_id, veri)
    siradakilere_bildir(servis, arka_plan)
    return nusha


@router.delete("/nushalar/{nusha_id}", status_code=204, dependencies=yonetim)
def nusha_sil(nusha_id: int, db: Session = Depends(get_db)) -> None:
    KutuphaneServisi(db).nusha_sil(nusha_id)
