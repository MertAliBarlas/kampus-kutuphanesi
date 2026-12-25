FROM python:3.12-slim

WORKDIR /uygulama
ENV PYTHONUNBUFFERED=1
# Sunucuya yalnız nginx ulaşabildiği için onun X-Forwarded-For başlığına güvenilir.
ENV FORWARDED_ALLOW_IPS=*

# Bağımlılıklar koddan önce kopyalanır: kod değişince yeniden kurulmazlar.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

# Uygulama root yerine yetkisiz bir kullanıcıyla çalışır; /veri kalıcı hacimdir.
RUN useradd --system uygulama && mkdir /veri && chown uygulama /veri
USER uygulama

EXPOSE 8000
# Tohum komutu dolu veritabanına dokunmaz. --root-path: nginx'teki /api öneki.
CMD ["sh", "-c", "python -m app.tohum && exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --root-path /api --proxy-headers"]
