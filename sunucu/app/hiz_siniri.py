"""Giriş denemelerini sınırlayarak şifre tahminini yavaşlatır."""

import time
from threading import Lock

from fastapi import HTTPException, Request


class HizSiniri:
    """Son `pencere` saniyede anahtar başına en çok `limit` denemeye izin verir."""

    def __init__(self, limit: int, pencere: int) -> None:
        self.limit = limit
        self.pencere = pencere
        self.denemeler: dict[str, list[float]] = {}
        # Rotalar farklı iş parçacıklarında çalışır; sözlüğü aynı anda biri değiştirir.
        self.kilit = Lock()

    def dene(self, anahtar: str) -> float:
        """Denemeyi kaydeder; sınır dolduysa 429 döner."""
        simdi = time.monotonic()
        with self.kilit:
            # Süresi geçen denemeler atılır; sözlük böylece sınırsız büyümez.
            self.denemeler = {
                k: gecerli
                for k, anlar in self.denemeler.items()
                if (gecerli := [an for an in anlar if simdi - an < self.pencere])
            }
            anlar = self.denemeler.setdefault(anahtar, [])
            if len(anlar) >= self.limit:
                bekleme = int(self.pencere - (simdi - anlar[0])) + 1
                raise HTTPException(
                    status_code=429,
                    detail=f"Çok fazla hatalı deneme. {bekleme} saniye bekleyin.",
                    headers={"Retry-After": str(bekleme)},
                )
            anlar.append(simdi)
        return simdi

    def geri_al(self, anahtar: str, an: float) -> None:
        """Başarılı giriş sayılmaz; yalnız hatalı denemeler birikir."""
        with self.kilit:
            anlar = self.denemeler.get(anahtar, [])
            if an in anlar:
                anlar.remove(an)


giris_siniri = HizSiniri(limit=5, pencere=60)


def istemci_adresi(istek: Request) -> str:
    return istek.client.host if istek.client else "bilinmiyor"
