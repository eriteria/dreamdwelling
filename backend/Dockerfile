FROM python:3.12-slim-trixie

# GeoDjango needs the GDAL and GEOS libraries
RUN apt-get update \
    && apt-get install -y --no-install-recommends libgdal36 libgeos-c1t64 \
    && rm -rf /var/lib/apt/lists/*

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
RUN useradd --create-home app && mkdir -p media && chown app:app media
USER app

EXPOSE 8000
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
