"""Canlı bildirim bağlantısı (WebSocket)."""

import asyncio

from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from fastapi.concurrency import run_in_threadpool
from sqlalchemy.orm import Session

from app.bildirimler import yonetici
from app.guvenlik import token_sahibi
from app.veritabani import get_db

router = APIRouter()

KIMLIK_SURESI = 10  # saniye
YETKISIZ = 1008  # WebSocket "policy violation" kapanış kodu


def _kimligi_bul(token: str, db: Session) -> int | None:
    kullanici = token_sahibi(token, db)
    kullanici_id = kullanici.id if kullanici else None
    db.rollback()  # açık kaldığı sürece veritabanı bağlantısını meşgul etmesin
    return kullanici_id


@router.websocket("/ws/bildirimler")
async def bildirimler(ws: WebSocket, db: Session = Depends(get_db)) -> None:
    await ws.accept()
    # Tarayıcı WebSocket'e Authorization başlığı ekleyemez. Token adrese yazılsa
    # sunucu günlüklerine düşerdi; bu yüzden ilk mesaj olarak alınır.
    try:
        async with asyncio.timeout(KIMLIK_SURESI):
            token = await ws.receive_text()
    except TimeoutError:
        await ws.close(YETKISIZ)
        return
    except WebSocketDisconnect:
        return

    kullanici_id = await run_in_threadpool(_kimligi_bul, token, db)
    if kullanici_id is None:
        await ws.close(YETKISIZ)
        return

    yonetici.ekle(kullanici_id, ws)
    try:
        await ws.send_json({"tur": "baglandi"})
        while True:  # istemciden mesaj beklenmez; kapanışı fark etmek için okunur
            await ws.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        yonetici.cikar(kullanici_id, ws)
