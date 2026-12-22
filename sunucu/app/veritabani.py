"""Veritabanı bağlantısı ve her istek için açılan oturum."""

from collections.abc import Iterator

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.ayarlar import ayarlar


class Base(DeclarativeBase):
    """Bütün ORM modellerinin ortak atası."""


@event.listens_for(Engine, "connect")
def yabanci_anahtarlari_ac(baglanti, _kayit) -> None:
    # SQLite yabancı anahtarları varsayılan olarak denetlemez.
    baglanti.execute("PRAGMA foreign_keys=ON")


# FastAPI bir isteği farklı iş parçacıklarında yürütebilir; SQLite'ın
# "tek iş parçacığı" denetimi bu yüzden kapatılır. Her isteğin oturumu ayrıdır.
engine = create_engine(
    ayarlar.veritabani_url, connect_args={"check_same_thread": False}
)
OturumFabrikasi = sessionmaker(bind=engine)


def get_db() -> Iterator[Session]:
    """İstek başına bir oturum açar, istek bitince kapatır."""
    with OturumFabrikasi() as db:
        yield db
