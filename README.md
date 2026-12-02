# Absensi CSI

Aplikasi absensi internal (pengganti clock in/out Talenta). Mobile Expo + FastAPI. Login Active Directory. Data di Postgres pusat. Tidak ada frontend web dan tidak ada Play Store.

## Layout

- `apps/api` — FastAPI
- `apps/mobile` — Expo (pegawai, atasan, IT/HR)

## API

```bash
# atau: bash scripts/start-api.sh
cd apps/api
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # isi DATABASE_URL dan AD_*
python -m app.ensure_db   # CREATE DATABASE absensi di cluster yang sudah ada, jika belum ada
alembic upgrade head
python -m app.stock_offices   # ambil nama warehouse dari DB stock_opname (GPS masih kosong)
python -m app.seed --csv offices.example.csv   # atau isi name,lat,lng sekaligus
uvicorn app.main:app --host 0.0.0.0 --port 8090 --reload
```

Tidak membuat instance Postgres baru. `DATABASE_URL` mengarah ke cluster pusat; jika nama database di URL belum ada, `python -m app.ensure_db` membuatnya. Tabel memakai prefix `absensi_`.

Di Debian/Ubuntu, nyalakan cluster (bukan `postgresql.service` yang `active (exited)`):

```bash
sudo systemctl start postgresql@14-main
pg_lsclusters   # 14 main harus online
```

HP di VPN: API lewat Caddy `http://192.168.169.12/absensi-api` (port 80), bukan `:8090`. Snippet: `apps/api/Caddyfile.snippet`.

## Mobile

Node 22+ direkomendasikan untuk Expo SDK 58 / EAS. `EXPO_PUBLIC_API_URL` menimpa `extra.apiUrl`.

```bash
cd apps/mobile
npm install
npx expo start
```

EAS project internal: `78dfe894-a574-4eff-9d77-38830e7e8fed` (bukan Play Store).

```bash
eas build --profile preview --platform android --non-interactive --no-wait
eas update --branch production --channel production
```

APK internal (bukan Play Store): https://expo.dev/artifacts/eas/Fp_7M4vWKKeFRow7AcxHwc29QhEhCKBGnGwBpvQ0hF0.apk
Build: https://expo.dev/accounts/mastermind144/projects/absensi-csi/builds/c8efb888-dd7f-4360-a233-aed3c684cf50

Tidak ada profil Play Store. Build `preview` dan `production` keduanya `distribution: internal` + APK.
