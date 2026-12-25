"""Açık WebSocket bağlantılarını tutar ve üyelere canlı bildirim gönderir."""

from fastapi import BackgroundTasks, WebSocket, WebSocketDisconnect

from app.semalar import BildirimCikti
from app.servis import KutuphaneServisi


class BaglantiYoneticisi:
    def __init__(self) -> None:
        # Bir üyenin birden çok sekmesi açık olabilir.
        self.baglantilar: dict[int, set[WebSocket]] = {}

    def ekle(self, kullanici_id: int, ws: WebSocket) -> None:
        self.baglantilar.setdefault(kullanici_id, set()).add(ws)

    def cikar(self, kullanici_id: int, ws: WebSocket) -> None:
        acik = self.baglantilar.get(kullanici_id, set())
        acik.discard(ws)
        if not acik:
            self.baglantilar.pop(kullanici_id, None)

    async def gonder(self, kullanici_id: int, bildirim: BildirimCikti) -> None:
        # list(): gönderirken bağlantı kapanırsa küme değişebilir.
        for ws in list(self.baglantilar.get(kullanici_id, ())):
            try:
                await ws.send_json(bildirim.model_dump(by_alias=True))
            except (WebSocketDisconnect, RuntimeError):
                self.cikar(kullanici_id, ws)


yonetici = BaglantiYoneticisi()


def siradakilere_bildir(
    servis: KutuphaneServisi, arka_plan: BackgroundTasks
) -> None:
    """İşlem sırasında 'hazir' olan rezervasyonların sahiplerine haber verir.

    Gönderim, HTTP cevabı döndükten sonra arka planda yapılır.
    """
    for kullanici_id, kitap_id, kitap_basligi in servis.hazir_olanlar:
        bildirim = BildirimCikti(
            tur="rezervasyon_hazir", kitap_id=kitap_id, kitap_basligi=kitap_basligi
        )
        arka_plan.add_task(yonetici.gonder, kullanici_id, bildirim)
