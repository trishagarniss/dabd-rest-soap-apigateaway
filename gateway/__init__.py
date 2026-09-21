import time

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .auth import check_auth
from .proxy import REST_BACKEND, SOAP_BACKEND, soap_router, rest_router
from .rate_limiter import RateLimiter

AUTH_LIMIT = 20
GENERAL_LIMIT = 60
MAX_LOGS = 200

app = FastAPI(
    title="ASGARD API Gateway",
    description=(
        "Single entry point untuk backend ASGARD.\n\n"
        "Gateway  : http://localhost:8000\n"
        "-> REST  : http://localhost:8002/api/v1/\n"
        "-> SOAP  : http://localhost:8001 (WSDL via /soap?wsdl)\n\n"
        "Fitur: centralized auth, rate limiting, CORS, logging, health check."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(rest_router)
app.include_router(soap_router)

auth_limiter = RateLimiter(AUTH_LIMIT)
general_limiter = RateLimiter(GENERAL_LIMIT)
gateway_logs = []


@app.middleware("http")
async def gateway_middleware(request: Request, call_next):
    t0 = time.time()
    ip = request.client.host if request.client else "unknown"
    path = request.url.path
    limiter = auth_limiter if path.startswith("/api/v1/auth") else general_limiter

    if not limiter.allow(ip):
        return JSONResponse(
            status_code=429,
            content={"detail": f"Terlalu banyak request. Maks {limiter.limit}/menit."},
            headers={"Retry-After": str(int(limiter.window))},
        )

    try:
        check_auth(request)
    except HTTPException as exc:
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})

    response = await call_next(request)
    gateway_logs.append({
        "ts": time.strftime("%Y-%m-%d %H:%M:%S"),
        "ip": ip,
        "method": request.method,
        "path": path,
        "status": response.status_code,
        "dur_ms": round((time.time() - t0) * 1000, 1),
    })
    if len(gateway_logs) > MAX_LOGS:
        del gateway_logs[: len(gateway_logs) - MAX_LOGS]
    response.headers["X-Gateway"] = "asgard-gateway"
    return response


@app.get("/health", summary="Status kesehatan gateway + kedua backend")
async def health():
    hasil = {"status": "ok", "gateway": "up"}
    async with httpx.AsyncClient(timeout=5) as client:
        for nama, url in (("rest", REST_BACKEND), ("soap", SOAP_BACKEND)):
            try:
                r = await client.get(url)
                hasil[nama] = {"url": url, "status": "up" if r.status_code < 500 else "down", "code": r.status_code}
            except httpx.HTTPError:
                hasil[nama] = {"url": url, "status": "down", "code": None}
    hasil["status"] = "ok" if all(b.get("status") == "up" for b in hasil.values() if isinstance(b, dict)) else "degraded"
    return hasil


@app.get("/gateway/logs", summary="Log request terbaru")
def get_logs():
    return {"total": len(gateway_logs), "data": list(reversed(gateway_logs))}


@app.get("/gateway/stats", summary="Statistik rate limiter")
def get_stats():
    return {
        "auth_limiter": auth_limiter.stats(),
        "general_limiter": general_limiter.stats(),
        "logs_count": len(gateway_logs),
    }