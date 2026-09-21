from spyne import Service, rpc
from spyne.model.primitive import Unicode

from ..db import db_tenants, db_users, find_user, log_audit, next_id
from ..models import AuthModel

# 2 operasi — padanan POST /auth/*
class AuthService(Service):
    @rpc(Unicode, Unicode, _returns=AuthModel)
    def login(self, email, password):
        """POST /auth/login"""
        user = find_user(email)
        if not user or user["password"] != password:
            return AuthModel(token="", role="", email=email, message="Email atau password salah")
        log_audit(email, "LOGIN", "login berhasil")
        return AuthModel(token=f"fake-jwt.{user['id']}.{user['role']}",
                         role=user["role"], email=email, message="Login berhasil")

    @rpc(Unicode, Unicode, Unicode, Unicode, Unicode(default="ADMIN"), _returns=Unicode)
    def register(self, reg_code, nama, email, password, role="ADMIN"):
        """POST /auth/register/{reg_code}"""
        tenant = next((t for t in db_tenants.values() if t["reg_code"] == reg_code), None)
        if not tenant:
            return "Kode registrasi tidak valid"
        if find_user(email):
            return "Email sudah terdaftar"
        uid = next_id(db_users)
        db_users[uid] = {"id": uid, "nama": nama, "email": email, "password": password, "role": role}
        log_audit(email, "REGISTER", f"terdaftar di tenant {tenant['nama']}")
        return f"Registrasi berhasil (user_id={uid}, tenant={tenant['nama']})"