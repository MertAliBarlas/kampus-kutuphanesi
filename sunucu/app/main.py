"""Uygulamanın giriş noktası: uvicorn app.main:app --reload"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import modeller  # noqa: F401  (tabloların Base'e kaydolması için)
from app.rotalar import auth, kitaplar, oduncler, rezervasyonlar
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

app.include_router(auth.router)
app.include_router(kitaplar.router)
app.include_router(oduncler.router)
app.include_router(rezervasyonlar.router)
