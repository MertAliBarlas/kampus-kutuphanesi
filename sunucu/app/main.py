"""Uygulamanın giriş noktası: uvicorn app.main:app --reload"""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app import modeller  # noqa: F401  (tabloların Base'e kaydolması için)
from app.rotalar import auth, bildirimler, kitaplar, oduncler, rezervasyonlar
from app.veritabani import Base, engine


@asynccontextmanager
async def yasam_dongusu(_app: FastAPI):
    Base.metadata.create_all(engine)  # eksik tabloları açılışta oluşturur
    yield


app = FastAPI(title="Kampüs Kütüphanesi", lifespan=yasam_dongusu)

# Tarayıcı, farklı porttaki ön yüzün (Vite) bu API'ye erişmesine
# ancak burada izin verilirse müsaade eder.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def guvenlik_basliklari(istek: Request, sonraki):
    cevap = await sonraki(istek)
    cevap.headers["X-Content-Type-Options"] = "nosniff"
    cevap.headers["X-Frame-Options"] = "DENY"
    cevap.headers["Referrer-Policy"] = "no-referrer"
    # API yalnız JSON döner, hiçbir kaynak yüklemesi gerekmez. Belge sayfası
    # (/docs) dış betik kullandığı için bu kuralın dışındadır.
    if not istek.url.path.endswith(("/docs", "/redoc")):
        cevap.headers["Content-Security-Policy"] = (
            "default-src 'none'; frame-ancestors 'none'"
        )
    return cevap


app.include_router(auth.router)
app.include_router(bildirimler.router)
app.include_router(kitaplar.router)
app.include_router(oduncler.router)
app.include_router(rezervasyonlar.router)
