import pytest

KITAP = {
    "baslik": "Nutuk",
    "yazar": "Mustafa Kemal Atatürk",
    "isbn": "9789750000001",
    "yayinYili": 1927,
    "kategori": "Tarih",
}


def test_ziyaretci_katalogu_ve_detayi_gorur(istemci, kitap_ekle):
    kitap = kitap_ekle(nusha_sayisi=2)
    assert istemci.get("/kitaplar").status_code == 200
    detay = istemci.get(f"/kitaplar/{kitap.id}").json()
    assert detay["raftaSayisi"] == 2
    assert [n["durum"] for n in detay["nushalar"]] == ["rafta", "rafta"]


def test_olmayan_kitap_404(istemci):
    assert istemci.get("/kitaplar/99").status_code == 404


def test_kategori_filtresi(istemci, kitap_ekle):
    kitap_ekle(kategori="Roman")
    kitap_ekle(kategori="Bilgisayar & Yazılım")
    cevap = istemci.get("/kitaplar", params={"kategori": "Bilgisayar & Yazılım"})
    assert [k["kategori"] for k in cevap.json()] == ["Bilgisayar & Yazılım"]
    assert istemci.get("/kategoriler").json() == ["Bilgisayar & Yazılım", "Roman"]


def test_sayfalama(istemci, kitap_ekle):
    for _ in range(5):
        kitap_ekle()
    sayfalar = [
        [k["id"] for k in istemci.get(f"/kitaplar?boyut=2&sayfa={s}").json()]
        for s in (1, 2, 3)
    ]
    assert sayfalar == [[1, 2], [3, 4], [5]]


def test_arama_baslik_ve_yazarda_calisir(istemci, kitap_ekle):
    kitap_ekle(baslik="Temiz Kod", yazar="Martin")
    kitap_ekle(baslik="Martin Eden", yazar="London")
    kitap_ekle(baslik="Nutuk", yazar="Atatürk")
    cevap = istemci.get("/kitaplar", params={"q": "martin", "boyut": 1, "sayfa": 2})
    assert [k["baslik"] for k in cevap.json()] == ["Martin Eden"]
    assert istemci.get("/kitaplar", params={"q": "%"}).json() == []


@pytest.mark.parametrize("sorgu", ["sayfa=0", "boyut=51", "q=" + "a" * 101])
def test_gecersiz_sorgu_422(istemci, sorgu):
    assert istemci.get(f"/kitaplar?{sorgu}").status_code == 422


def test_kitap_ekle_duzenle_sil(istemci, gorevli):
    cevap = istemci.post("/kitaplar", json=KITAP, headers=gorevli)
    assert cevap.status_code == 201
    yol = f"/kitaplar/{cevap.json()['id']}"
    cevap = istemci.put(yol, json={**KITAP, "baslik": "Söylev"}, headers=gorevli)
    assert cevap.json()["baslik"] == "Söylev"
    assert istemci.delete(yol, headers=gorevli).status_code == 204
    assert istemci.get(yol).status_code == 404


def test_uye_kitap_ekleyemez_403(istemci, oturum):
    _, uye = oturum("ayse")
    assert istemci.post("/kitaplar", json=KITAP, headers=uye).status_code == 403


def test_tokensiz_kitap_ekleme_401(istemci):
    assert istemci.post("/kitaplar", json=KITAP).status_code == 401


def test_ayni_isbn_409(istemci, gorevli):
    istemci.post("/kitaplar", json=KITAP, headers=gorevli)
    cevap = istemci.post("/kitaplar", json=KITAP, headers=gorevli)
    assert cevap.status_code == 409


def test_gecersiz_isbn_422(istemci, gorevli):
    cevap = istemci.post("/kitaplar", json={**KITAP, "isbn": "12"}, headers=gorevli)
    assert cevap.status_code == 422


def test_nusha_ekle_ve_ayni_barkod_409(istemci, gorevli, kitap_ekle):
    yol = f"/kitaplar/{kitap_ekle(0).id}/nushalar"
    ilk = istemci.post(yol, json={"barkod": "X1"}, headers=gorevli)
    assert (ilk.status_code, ilk.json()["durum"]) == (201, "rafta")
    ikinci = istemci.post(yol, json={"barkod": "X1"}, headers=gorevli)
    assert ikinci.status_code == 409


def test_nusha_kayip_isaretlenir_ve_silinir(istemci, gorevli, kitap_ekle):
    nusha = kitap_ekle().nushalar[0]
    yol = f"/nushalar/{nusha.id}"
    cevap = istemci.put(
        yol, json={"barkod": nusha.barkod, "durum": "kayip"}, headers=gorevli
    )
    assert cevap.json()["durum"] == "kayip"
    assert istemci.delete(yol, headers=gorevli).status_code == 204
