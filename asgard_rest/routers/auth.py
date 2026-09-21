from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from ..db import db_users, db_tenants, find_user, log_audit, next_id

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])


class LoginIn(BaseModel):
    email: str
    password: str


class RegisterIn(BaseModel):
    nama: str
    email: str
    password: str
    role: str = "ADMIN"


@router.post("/login", summary="Login pengguna")
def login(body: LoginIn):
    user = find_user(body.email)
    if not user or user["password"] != body.password:
        raise HTTPException(status_code=401, detail="Email atau password salah")
    log_audit(user["email"], "LOGIN", "login berhasil")
    return {"token": f"fake-jwt.{user['id']}.{user['role']}", "role": user["role"], "email": user["email"]}


@router.post("/register/{reg_code}", status_code=status.HTTP_201_CREATED, summary="Registrasi admin baru")
def register(reg_code: str, body: RegisterIn):
    tenant = next((t for t in db_tenants.values() if t["reg_code"] == reg_code), None)
    if not tenant:
        raise HTTPException(status_code=404, detail="Kode registrasi tidak valid")
    if find_user(body.email):
        raise HTTPException(status_code=409, detail="Email sudah terdaftar")
    uid = next_id(db_users)
    db_users[uid] = {"id": uid, "nama": body.nama, "email": body.email, "password": body.password, "role": body.role}
    log_audit(body.email, "REGISTER", f"terdaftar di tenant {tenant['nama']}")
    return {"message": "Registrasi berhasil", "user_id": uid, "tenant": tenant["nama"]}