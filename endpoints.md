# API Endpoints - rsi-project (ASGARD)

Base URL: `/api/v1`
Swagger (langsung ke REST): `http://localhost:8002/docs`
Swagger (via Gateway): `http://localhost:8000/docs`

Total: **47 endpoint**

> Semua endpoint dipanggil lewat **API Gateway** `http://localhost:8000/api/v1/...`.
> Endpoint selain `/auth` wajib header `Authorization: Bearer <token>` (hasil login).
> `/tenants` & `/models` hanya untuk role **SUPERADMIN**.

## Authentication

| Method | Endpoint | Deskripsi |
|--------|----------|-----------|
| POST | `/auth/login` | Login pengguna |
| POST | `/auth/register/{reg_code}` | Registrasi admin baru |

## Tenants (SuperAdmin only)

| Method | Endpoint | Deskripsi |
|--------|----------|-----------|
| POST | `/tenants` | Buat tenant baru |
| GET | `/tenants` | List semua tenant |
| GET | `/tenants/{id}` | Detail tenant |
| PUT | `/tenants/{id}` | Update tenant |
| DELETE | `/tenants/{id}` | Hapus tenant |
| POST | `/tenants/{id}/regenerate-code` | Generate ulang kode registrasi |

## Users

| Method | Endpoint | Deskripsi |
|--------|----------|-----------|
| POST | `/users/staff` | Tambah staff (admin/counselor) |
| GET | `/users` | List users |
| GET | `/users/{id}` | Detail user |
| PUT | `/users/{id}` | Update user |
| DELETE | `/users/{id}` | Hapus user |
| POST | `/users/change_password` | Ganti password |
| POST | `/users/forgot_password` | Lupa password (kirim token) |
| POST | `/users/get_token` | Validasi token reset |
| POST | `/users/check_token` | Cek token reset |

## Students

| Method | Endpoint | Deskripsi |
|--------|----------|-----------|
| POST | `/students` | Tambah siswa |
| GET | `/students` | List siswa |
| GET | `/students/{id}` | Detail siswa |
| PUT | `/students/{id}` | Update siswa |
| DELETE | `/students/{id}` | Hapus siswa |

## Academic

| Method | Endpoint | Deskripsi |
|--------|----------|-----------|
| POST | `/academics` | Tambah data akademik |
| GET | `/academics/student/{id}` | Data akademik siswa |
| PUT | `/academics/{id}` | Update data akademik |
| DELETE | `/academics/{id}` | Hapus data akademik |

## Attendance

| Method | Endpoint | Deskripsi |
|--------|----------|-----------|
| POST | `/attendances` | Tambah data kehadiran |
| GET | `/attendances/student/{id}` | Data kehadiran siswa |
| PUT | `/attendances/{id}` | Update data kehadiran |
| DELETE | `/attendances/{id}` | Hapus data kehadiran |

## Socio-Economic

| Method | Endpoint | Deskripsi |
|--------|----------|-----------|
| POST | `/socio-economics` | Tambah data sosial-ekonomi |
| GET | `/socio-economics/student/{id}` | Data sosial-ekonomi siswa |
| PUT | `/socio-economics/{id}` | Update data sosial-ekonomi |
| DELETE | `/socio-economics/{id}` | Hapus data sosial-ekonomi |

## ML Models (SuperAdmin only)

| Method | Endpoint | Deskripsi |
|--------|----------|-----------|
| POST | `/models` | Upload model ML |
| GET | `/models` | List model |
| PUT | `/models/{id}` | Update model |
| DELETE | `/models/{id}` | Hapus model |

## Risk Prediction

| Method | Endpoint | Deskripsi |
|--------|----------|-----------|
| POST | `/predictions/student/{id}` | Prediksi risiko siswa |
| POST | `/predictions/bulk` | Prediksi massal via CSV (body JSON) |
| POST | `/predictions/all` | Prediksi semua siswa yang belum pernah diprediksi |
| GET | `/predictions/student/all` | Riwayat prediksi seluruh siswa |
| GET | `/predictions/student/{id}` | Riwayat prediksi siswa |
| GET | `/predictions/count` | Jumlah siswa unik yang sudah diprediksi |
| GET | `/predictions` | Daftar prediksi terbaru per siswa (opsional `?risk_status=`) |
| POST | `/predictions/upload-csv` | Upload file CSV untuk prediksi massal |

## Audit Logs (Admin only)

| Method | Endpoint | Deskripsi |
|--------|----------|-----------|
| GET | `/audit-logs` | Lihat log aktivitas |