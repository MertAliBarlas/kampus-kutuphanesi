import pytest
from sqlalchemy.exc import IntegrityError

from app.modeller import Kitap, Nusha, Odunc


@pytest.fixture
def nusha(db):
    kitap = Kitap(
        baslik="Tutunamayanlar",
        yazar="Oğuz Atay",
        isbn="9789754700114",
        yayin_yili=1972,
        kategori="Roman",
        nushalar=[Nusha(barkod="B001")],
    )
    db.add(kitap)
    db.commit()
    return kitap.nushalar[0]


def odunc(nusha_id: int, kullanici_id: int, durum: str) -> Odunc:
    return Odunc(
        nusha_id=nusha_id,
        kullanici_id=kullanici_id,
        alis_tarihi="2026-12-01T10:00:00",
        son_iade_tarihi="2026-12-15T10:00:00",
        durum=durum,
    )


def test_ayni_nushaya_iki_aktif_odunc_eklenemez(db, nusha, kullanici_ekle):
    uye = kullanici_ekle("ayse")
    db.add(odunc(nusha.id, uye.id, "aktif"))
    db.commit()
    db.add(odunc(nusha.id, uye.id, "aktif"))
    with pytest.raises(IntegrityError, match="UNIQUE"):
        db.commit()


def test_iade_edilmis_kayitlar_birikebilir(db, nusha, kullanici_ekle):
    uye = kullanici_ekle("ayse")
    for durum in ["iade_edildi", "iade_edildi", "aktif"]:
        db.add(odunc(nusha.id, uye.id, durum))
    db.commit()
    assert len(nusha.oduncler) == 3


def test_olmayan_nushaya_odunc_eklenemez(db, kullanici_ekle):
    uye = kullanici_ekle("ayse")
    db.add(odunc(999, uye.id, "aktif"))
    with pytest.raises(IntegrityError, match="FOREIGN KEY"):
        db.commit()
