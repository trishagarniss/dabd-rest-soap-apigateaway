import re

from fastapi import HTTPException, Request

PUBLIC_PREFIXES = ("/api/v1/auth",)
SUPERADMIN_PREFIXES = ("/api/v1/tenants", "/api/v1/models")

TOKEN_PATTERN = re.compile(r"^fake-jwt\.(\d+)\.([A-Z]+)$")


def parse_token(request: Request):
    """Ambil user_id & role dari header Authorization: Bearer fake-jwt.{id}.{role}"""
    auth = request.headers.get("authorization", "")
    if not auth.lower().startswith("bearer "):
        return None
    token = auth[7:].strip()
    m = TOKEN_PATTERN.match(token)
    return m.groups() if m else None


def check_auth(request: Request):
    """Centralized auth. Hanya dipaksa untuk /api/v1 selain /api/v1/auth.
    Publik: /api/v1/auth, /soap, /health, /docs, /gateway. SUPERADMIN saja: /tenants & /models."""
    path = request.url.path
    if not path.startswith("/api/v1") or any(path.startswith(p) for p in PUBLIC_PREFIXES):
        return None
    parts = parse_token(request)
    if parts is None:
        raise HTTPException(status_code=401, detail="Token tidak valid / belum login")
    user_id, role = parts
    if any(path.startswith(p) for p in SUPERADMIN_PREFIXES) and role != "SUPERADMIN":
        raise HTTPException(status_code=403, detail="Endpoint ini khusus SUPERADMIN")
    return {"user_id": int(user_id), "role": role}