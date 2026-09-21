from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from ..db import db_reset_tokens, db_users, find_user, log_audit, next_id

router = APIRouter(prefix="/api/v1/users", tags=["Users"])


class UserIn(BaseModel):
    nama: str
    email: str
    password: str
    role: str = "COUNSELOR"


class ChangePasswordIn(BaseModel):
    email: str
    old_password: str
    new_password: str


class ForgotPasswordIn(BaseModel):
    email: str


class ResetPasswordIn(BaseModel):
    email: str
    token: str


@router.post("/staff", status_code=status.HTTP_201_CREATED, summary="Tambah staff (admin/counselor)")
def create_staff(body: UserIn):
    if find_user(body.email):
        raise HTTPException(status_code=409, detail="Email sudah terdaftar")
    uid = next_id(db_users)
    db_users[uid] = {"id": uid, "nama": body.nama, "email": body.email, "password": body.password, "role": body.role}
    log_audit("admin", "CREATE_STAFF", body.email)
    return {"message": "Staff berhasil ditambahkan", "data": db_users[uid]}


@router.post("/change_password", summary="Ganti password")
def change_password(body: ChangePasswordIn):
    user = find_user(body.email)
    if not user or user["password"] != body.old_password:
        raise HTTPException(status_code=401, detail="Password lama salah")
    user["password"] = body.new_password
    log_audit(body.email, "CHANGE_PASSWORD", "")
    return {"message": "Password berhasil diganti"}


@router.post("/forgot_password", summary="Lupa password (kirim token)")
def forgot_password(body: ForgotPasswordIn):
    user = find_user(body.email)
    if not user:
        raise HTTPException(status_code=404, detail="Email tidak terdaftar")
    token = f"{user['id']:06d}"
    db_reset_tokens[body.email] = token
    log_audit(body.email, "FORGOT_PASSWORD", f"token {token} (simulasi, dikirim via email)")
    return {"message": "Token reset telah dikirim", "token": token}


@router.post("/get_token", summary="Validasi token reset")
def get_token(body: ResetPasswordIn):
    if db_reset_tokens.get(body.email) != body.token:
        raise HTTPException(status_code=400, detail="Token tidak valid")
    return {"message": "Token valid, silakan reset password"}


@router.post("/check_token", summary="Cek token reset")
def check_token(body: ResetPasswordIn):
    return {"valid": db_reset_tokens.get(body.email) == body.token}


@router.get("", summary="List users")
def list_users():
    return {"data": list(db_users.values()), "total": len(db_users)}


@router.get("/{user_id}", summary="Detail user")
def get_user(user_id: int):
    u = db_users.get(user_id)
    if not u:
        raise HTTPException(status_code=404, detail="User tidak ditemukan")
    return u


@router.put("/{user_id}", summary="Update user")
def update_user(user_id: int, body: UserIn):
    if user_id not in db_users:
        raise HTTPException(status_code=404, detail="User tidak ditemukan")
    db_users[user_id].update(body.model_dump())
    log_audit(body.email, "UPDATE_USER", f"user {user_id}")
    return {"message": "User berhasil diupdate", "data": db_users[user_id]}


@router.delete("/{user_id}", summary="Hapus user")
def delete_user(user_id: int):
    if user_id not in db_users:
        raise HTTPException(status_code=404, detail="User tidak ditemukan")
    del db_users[user_id]
    log_audit("admin", "DELETE_USER", f"user {user_id}")
    return {"message": "User berhasil dihapus"}