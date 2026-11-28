# Absensi CSI

Aplikasi absensi internal (pengganti clock in/out Talenta). Mobile Expo + FastAPI. Login Active Directory. Data di Postgres pusat. Tidak ada frontend web dan tidak ada Play Store.

## Layout

- `apps/api` — FastAPI
- `apps/mobile` — Expo (pegawai, atasan, IT/HR)

## API

```bash
cd apps/api
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # isi DATABASE_URL dan AD_*
alembic upgrade head
uvicorn app.main:app --host 0.0.0.0 --port 8090 --reload
```

Tidak membuat database baru. `DATABASE_URL` mengarah ke Postgres yang sudah ada. Tabel memakai prefix `absensi_`.

## Mobile

Node 22+ direkomendasikan untuk Expo SDK 58 / EAS. `EXPO_PUBLIC_API_URL` menimpa `extra.apiUrl`.

```bash
cd apps/mobile
npm install
npx expo start
```

Setelah `eas init` (isi `extra.eas.projectId`):

```bash
eas build --profile preview --platform android
eas update --branch production
```

Tidak ada profil Play Store. Build `preview` dan `production` keduanya `distribution: internal` + APK.
