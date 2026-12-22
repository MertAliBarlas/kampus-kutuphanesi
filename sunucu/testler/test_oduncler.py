from datetime import datetime, timedelta

import pytest

from app.modeller import Odunc


@pytest.fixture
def odunc_ver(istemci, gorevli):
    def ver(nusha_id: int, kullanici_id: int):
        return istemci.post(
            "/oduncler",
            json={"nushaId": nusha_id, "kullaniciId": kullanici_id},
            headers=gorevli,
        )

    return ver


def test_odunc_14_gunluk_verilir(istemci, oturum, kitap_ekle, odunc_ver):
    uye_id, _ = oturum("ayse")
    kitap = kitap_ekle()
    cevap = odunc_ver(kitap.nushalar[0].id, uye_id)
    assert cevap.status_code == 201
    odunc = cevap.json()
    sure = datetime.fromisoformat(odunc["sonIadeTarihi"]) - datetime.fromisoformat(
        odunc["alisTarihi"]
    )
    assert sure == timedelta(days=14)
    assert istemci.get(f"/kitaplar/{kitap.id}").json()["raftaSayisi"] == 0


def test_ayni_nusha_iki_kez_409(oturum, kitap_ekle, odunc_ver):
    nusha_id = kitap_ekle().nushalar[0].id
    odunc_ver(nusha_id, oturum("ayse")[0])
    assert odunc_ver(nusha_id, oturum("mehmet")[0]).status_code == 409


def test_uygulama_denetimi_kacirsa_da_indeks_409_verir(
    db, oturum, kitap_ekle, odunc_ver
):
    """Eşzamanlı iki isteğin sonucunu taklit eder: aktif ödünç var, nüsha rafta."""
    uye_id, _ = oturum("ayse")
    nusha = kitap_ekle().nushalar[0]
    odunc_ver(nusha.id, uye_id)
    nusha.durum = "rafta"
    db.commit()
    cevap = odunc_ver(nusha.id, uye_id)
    assert (cevap.status_code, cevap.json()["detail"]) == (409, "Nüsha zaten ödünçte")


def test_dorduncu_odunc_409(oturum, kitap_ekle, odunc_ver):
    uye_id, _ = oturum("ayse")
    nushalar = kitap_ekle(nusha_sayisi=4).nushalar
    kodlar = [odunc_ver(n.id, uye_id).status_code for n in list(nushalar)]
    assert kodlar == [201, 201, 201, 409]


def test_uye_odunc_veremez_403(istemci, oturum, kitap_ekle):
    uye_id, uye = oturum("ayse")
    govde = {"nushaId": kitap_ekle().nushalar[0].id, "kullaniciId": uye_id}
    assert istemci.post("/oduncler", json=govde, headers=uye).status_code == 403


def test_olmayan_nusha_ve_uye_404(oturum, kitap_ekle, odunc_ver):
    uye_id, _ = oturum("ayse")
    assert odunc_ver(99, uye_id).status_code == 404
    assert odunc_ver(kitap_ekle().nushalar[0].id, 99).status_code == 404


def test_iade_kaydi_saklar_nushayi_rafa_dondurur(
    istemci, gorevli, oturum, kitap_ekle, odunc_ver
):
    kitap = kitap_ekle()
    odunc_id = odunc_ver(kitap.nushalar[0].id, oturum("ayse")[0]).json()["id"]
    yol = f"/oduncler/{odunc_id}/iade"
    iade = istemci.post(yol, headers=gorevli)
    assert iade.status_code == 200
    assert iade.json()["durum"] == "iade_edildi"
    assert iade.json()["iadeTarihi"] is not None
    assert istemci.get(f"/kitaplar/{kitap.id}").json()["raftaSayisi"] == 1
    assert istemci.post(yol, headers=gorevli).status_code == 409


def test_barkodla_aktif_odunc_bulunur(
    istemci, gorevli, oturum, kitap_ekle, odunc_ver
):
    nusha = kitap_ekle().nushalar[0]
    yol = f"/nushalar/barkod/{nusha.barkod}"
    assert istemci.get(yol, headers=gorevli).json()["aktifOduncId"] is None
    odunc_id = odunc_ver(nusha.id, oturum("ayse")[0]).json()["id"]
    assert istemci.get(yol, headers=gorevli).json()["aktifOduncId"] == odunc_id


def test_aktif_oduncu_olan_kitap_silinemez_409(
    istemci, gorevli, oturum, kitap_ekle, odunc_ver
):
    kitap = kitap_ekle()
    odunc_ver(kitap.nushalar[0].id, oturum("ayse")[0])
    cevap = istemci.delete(f"/kitaplar/{kitap.id}", headers=gorevli)
    assert cevap.status_code == 409


def test_benim_yalniz_kendi_odunclerimi_getirir(
    istemci, oturum, kitap_ekle, odunc_ver
):
    ayse_id, ayse = oturum("ayse")
    nushalar = kitap_ekle(nusha_sayisi=2).nushalar
    ilk, ikinci = nushalar[0].id, nushalar[1].id
    odunc_ver(ilk, ayse_id)
    odunc_ver(ikinci, oturum("mehmet")[0])
    liste = istemci.get("/oduncler/benim", headers=ayse).json()
    assert [o["kullaniciAdi"] for o in liste] == ["ayse"]


def test_gecikmis_listesi(db, istemci, gorevli, oturum, kitap_ekle, odunc_ver):
    uye_id, uye = oturum("ayse")
    nushalar = kitap_ekle(nusha_sayisi=2).nushalar
    ilk, ikinci = nushalar[0].id, nushalar[1].id
    gecikmis_id = odunc_ver(ilk, uye_id).json()["id"]
    odunc_ver(ikinci, uye_id)
    db.get(Odunc, gecikmis_id).son_iade_tarihi = "2020-01-01T10:00:00"
    db.commit()
    liste = istemci.get("/oduncler?gecikmis=true", headers=gorevli).json()
    assert [o["id"] for o in liste] == [gecikmis_id]
    assert len(istemci.get("/oduncler", headers=gorevli).json()) == 2
    assert istemci.get("/oduncler", headers=uye).status_code == 403


def test_sure_bir_kez_7_gun_uzatilir(istemci, oturum, kitap_ekle, odunc_ver):
    uye_id, uye = oturum("ayse")
    odunc = odunc_ver(kitap_ekle().nushalar[0].id, uye_id).json()
    yol = f"/oduncler/{odunc['id']}/uzat"
    cevap = istemci.post(yol, headers=uye)
    assert cevap.status_code == 200
    fark = datetime.fromisoformat(
        cevap.json()["sonIadeTarihi"]
    ) - datetime.fromisoformat(odunc["sonIadeTarihi"])
    assert fark == timedelta(days=7)
    assert istemci.post(yol, headers=uye).status_code == 409


def test_bekleyeni_olan_odunc_uzatilamaz_409(
    istemci, oturum, kitap_ekle, odunc_ver
):
    ayse_id, ayse = oturum("ayse")
    _, mehmet = oturum("mehmet")
    kitap = kitap_ekle()
    odunc_id = odunc_ver(kitap.nushalar[0].id, ayse_id).json()["id"]
    istemci.post("/rezervasyonlar", json={"kitapId": kitap.id}, headers=mehmet)
    cevap = istemci.post(f"/oduncler/{odunc_id}/uzat", headers=ayse)
    assert cevap.status_code == 409


def test_baskasinin_oduncu_uzatilamaz_403(istemci, oturum, kitap_ekle, odunc_ver):
    _, mehmet = oturum("mehmet")
    odunc_id = odunc_ver(kitap_ekle().nushalar[0].id, oturum("ayse")[0]).json()["id"]
    cevap = istemci.post(f"/oduncler/{odunc_id}/uzat", headers=mehmet)
    assert cevap.status_code == 403
