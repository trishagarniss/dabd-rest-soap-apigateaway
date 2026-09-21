# ASGARD — REST vs SOAP + API Gateway

Sistem prediksi dropout siswa (multi-tenant) yang diimplementasikan **tiga lapis**:
REST API (FastAPI), SOAP Service (Spyne), dan **API Gateway** sebagai single entry point.

---

## Arsitektur

```
Client ──► API Gateway :8000 ──┬──► REST :8002  (/api/v1/*)
                               └──► SOAP :8001  (/soap  +  /soap?wsdl)
```

| Layer    | Teknologi | Port  | Docs                              | Akses            |
|----------|-----------|-------|-----------------------------------|------------------|
| Gateway  | FastAPI   | 8000  | `/docs`                           | single entry pt  |
| REST     | FastAPI   | 8002  | `/docs` (Swagger UI)              | `/api/v1/*`      |
| SOAP     | Spyne     | 8001  | `/?wsdl`                          | `/soap`          |

---

## Cara Menjalankan

**Sekali perintah, semua server nyala** (gateway 8000 + REST 8002 + SOAP 8001):

```bash
python gateway_server.py
```

Manual / terpisah:

```bash
# Terminal 1 — REST
uvicorn asgard_rest:app --reload --port 8002

# Terminal 2 — SOAP
python -m asgard_soap

# Terminal 3 — Gateway
uvicorn gateway:app --port 8000
```

Instal dependency: `pip install -r requirements.txt`

---

## Endpoint (42 operasi, padanan 1:1 REST ⟷ SOAP)

| Domain           | Jml | REST                            | SOAP (lewat gateway `/soap`) |
|------------------|-----|---------------------------------|------------------------------|
| Auth             | 2   | `/api/v1/auth/*`                | `AuthService`                |
| Tenants          | 6   | `/api/v1/tenants`               | `TenantService`              |
| Users            | 9   | `/api/v1/users`                 | `UserService`                |
| Students         | 5   | `/api/v1/students`              | `StudentService`             |
| Academics        | 4   | `/api/v1/academics`             | `AcademicService`            |
| Attendances      | 4   | `/api/v1/attendances`           | `AttendanceService`          |
| Socio-Economics  | 4   | `/api/v1/socio-economics`       | `SocioEconomicService`       |
| ML Models        | 4   | `/api/v1/models`                | `ModelService`               |
| Predictions      | 3   | `/api/v1/predictions`           | `PredictionService`          |
| Audit Logs       | 1   | `/api/v1/audit-logs`            | `AuditService`               |

Contoh call via gateway:

```
REST:  GET  http://localhost:8000/api/v1/students          (header: Authorization: Bearer <token>)
SOAP:  POST http://localhost:8000/soap                      (XML SOAP envelope, namespace asgard.soap)
WSDL:  GET  http://localhost:8000/soap?wsdl
```

---

## Fitur API Gateway

| Fitur           | Keterangan                                                          |
|-----------------|---------------------------------------------------------------------|
| Centralized auth| `/api/v1` selain `/auth` wajib token `Bearer fake-jwt.{id}.{role}`  |
| RBAC            | `/tenants` & `/models` hanya **SUPERADMIN** (selain itu 403)        |
| Rate limiting   | 60 req/menit/IP umum; 20 req/menit/IP untuk `/auth` → 429           |
| CORS            | allow all origin                                                    |
| Logging         | Setiap request dicatat (ip, method, path, status, durasi)           |
| Health check    | `GET /health` — status gateway + REST + SOAP                        |
| Reverse proxy   | `httpx` forward request ke backend (hop-by-hop header dibuang)      |

Fitur inspeksi gateway: `GET /gateway/logs` dan `GET /gateway/stats`.

Login contoh: `trisha@asgard.com` / `password123` (SUPERADMIN), lintas role: `budi@sman1.id` / `password123` (ADMIN).

---

## Struktur

```
asgard_rest/            REST API (FastAPI), 10 router
asgard_soap/            SOAP Service (Spyne), 10 service + models
gateway/                API Gateway (app, auth, rate_limiter, proxy)
rest_server.py          Demo CRUD sederhana (port 8000, mandiri)
soap_server.py          Demo CRUD sederhana (port 8001, mandiri)
gateway_server.py       Launcher semua server
endpoints.md            Detail daftar endpoint
```

---

## Catatan

- Data **in-memory** (reset saat server restart), REST & SOAP punya copy sendiri.
- SOAP adalah satuan single-endpoint — routing operasi lewat nama fungsi di body XML.
- Demo sederhana (`rest_server.py`, `soap_server.py`) bisa dijalankan terpisah dari ASGARD.