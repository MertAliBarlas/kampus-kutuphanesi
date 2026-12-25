import pytest
from starlette.websockets import WebSocketDisconnect

from app.bildirimler import yonetici


def tokeni(baslik: dict[str, str]) -> str:
    return baslik["Authorization"].removeprefix("Bearer ")


def test_iadede_siradaki_uyeye_canli_bildirim_gider(
    istemci, gorevli, oturum, kitap_ekle
):
    alan_id, _ = oturum("odunc_alan")
    ayse_id, ayse = oturum("ayse")
    kitap = kitap_ekle(baslik="Sapiens")
    kitap_id = kitap.id
    odunc = istemci.post(
        "/oduncler",
        json={"nushaId": kitap.nushalar[0].id, "kullaniciId": alan_id},
        headers=gorevli,
    ).json()
    istemci.post("/rezervasyonlar", json={"kitapId": kitap_id}, headers=ayse)

    with istemci.websocket_connect("/ws/bildirimler") as ws:
        ws.send_text(tokeni(ayse))
        assert ws.receive_json() == {"tur": "baglandi"}
        istemci.post(f"/oduncler/{odunc['id']}/iade", headers=gorevli)
        assert ws.receive_json() == {
            "tur": "rezervasyon_hazir",
            "kitapId": kitap_id,
            "kitapBasligi": "Sapiens",
        }
    assert ayse_id not in yonetici.baglantilar


def test_gecersiz_token_baglantiyi_kapatir(istemci):
    with istemci.websocket_connect("/ws/bildirimler") as ws:
        ws.send_text("uydurma-token")
        with pytest.raises(WebSocketDisconnect) as hata:
            ws.receive_json()
    assert hata.value.code == 1008
