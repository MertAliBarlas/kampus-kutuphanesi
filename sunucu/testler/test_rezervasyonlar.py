import pytest


@pytest.fixture
def oduncteki_kitap(istemci, gorevli, oturum, kitap_ekle):
    """Tek nüshası bir üyede olan kitabın ve ödüncün kimliği."""
    uye_id, _ = oturum("odunc_alan")
    kitap = kitap_ekle()
    odunc = istemci.post(
        "/oduncler",
        json={"nushaId": kitap.nushalar[0].id, "kullaniciId": uye_id},
        headers=gorevli,
    ).json()
    return kitap.id, odunc


@pytest.fixture
def rezerve_et(istemci):
    def et(kitap_id: int, baslik: dict[str, str]):
        return istemci.post(
            "/rezervasyonlar", json={"kitapId": kitap_id}, headers=baslik
        )

    return et


def durumlar(istemci, baslik) -> list[str]:
    liste = istemci.get("/rezervasyonlar/benim", headers=baslik).json()
    return [r["durum"] for r in liste]


def test_tokensiz_rezervasyon_401(istemci):
    assert istemci.post("/rezervasyonlar", json={"kitapId": 1}).status_code == 401


def test_kutuphaneci_rezervasyon_yapamaz_403(rezerve_et, gorevli, kitap_ekle):
    assert rezerve_et(kitap_ekle().id, gorevli).status_code == 403


def test_rafta_nusha_varken_409(rezerve_et, oturum, kitap_ekle):
    assert rezerve_et(kitap_ekle().id, oturum("ayse")[1]).status_code == 409


def test_ayni_kitaba_ikinci_rezervasyon_409(rezerve_et, oturum, oduncteki_kitap):
    _, ayse = oturum("ayse")
    kitap_id, _ = oduncteki_kitap
    assert rezerve_et(kitap_id, ayse).status_code == 201
    assert rezerve_et(kitap_id, ayse).status_code == 409


def test_iptal_ve_yeniden_rezervasyon(istemci, rezerve_et, oturum, oduncteki_kitap):
    _, ayse = oturum("ayse")
    kitap_id, _ = oduncteki_kitap
    rez_id = rezerve_et(kitap_id, ayse).json()["id"]
    yol = f"/rezervasyonlar/{rez_id}"
    assert istemci.delete(yol, headers=ayse).status_code == 204
    assert istemci.delete(yol, headers=ayse).status_code == 409
    assert rezerve_et(kitap_id, ayse).status_code == 201


def test_baskasinin_rezervasyonunu_iptal_403(
    istemci, rezerve_et, oturum, oduncteki_kitap
):
    _, ayse = oturum("ayse")
    _, mehmet = oturum("mehmet")
    rez_id = rezerve_et(oduncteki_kitap[0], ayse).json()["id"]
    cevap = istemci.delete(f"/rezervasyonlar/{rez_id}", headers=mehmet)
    assert cevap.status_code == 403
    assert durumlar(istemci, ayse) == ["bekliyor"]


def test_iade_edilen_nusha_siradaki_uyeye_ayrilir(
    istemci, gorevli, rezerve_et, oturum, oduncteki_kitap
):
    ayse_id, ayse = oturum("ayse")
    mehmet_id, mehmet = oturum("mehmet")
    kitap_id, odunc = oduncteki_kitap
    rezerve_et(kitap_id, ayse)
    rezerve_et(kitap_id, mehmet)
    istemci.post(f"/oduncler/{odunc['id']}/iade", headers=gorevli)
    assert durumlar(istemci, ayse) == ["hazir"]
    assert durumlar(istemci, mehmet) == ["bekliyor"]
    detay = istemci.get(f"/kitaplar/{kitap_id}").json()
    assert (detay["raftaSayisi"], detay["musaitSayisi"]) == (1, 0)

    def ver(uye_id: int) -> int:
        govde = {"nushaId": odunc["nushaId"], "kullaniciId": uye_id}
        return istemci.post("/oduncler", json=govde, headers=gorevli).status_code

    assert ver(mehmet_id) == 409
    assert ver(ayse_id) == 201
    assert durumlar(istemci, ayse) == ["tamamlandi"]


def test_hazir_rezervasyon_iptal_edilince_sira_ilerler(
    istemci, gorevli, rezerve_et, oturum, oduncteki_kitap
):
    _, ayse = oturum("ayse")
    _, mehmet = oturum("mehmet")
    kitap_id, odunc = oduncteki_kitap
    rez_id = rezerve_et(kitap_id, ayse).json()["id"]
    rezerve_et(kitap_id, mehmet)
    istemci.post(f"/oduncler/{odunc['id']}/iade", headers=gorevli)
    istemci.delete(f"/rezervasyonlar/{rez_id}", headers=ayse)
    assert durumlar(istemci, mehmet) == ["hazir"]
