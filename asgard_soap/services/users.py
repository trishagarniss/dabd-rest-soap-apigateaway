from spyne import Array, Service, rpc
from spyne.model.primitive import Boolean, Integer, Unicode

from ..db import db_reset_tokens, db_users, find_user, log_audit, next_id
from ..models import UserModel

# 9 operasi — padanan /users
class UserService(Service):
    @rpc(Unicode, Unicode, Unicode, Unicode(default="COUNSELOR"), _returns=Unicode)
    def create_staff(self, nama, email, password, role="COUNSELOR"):
        """POST /users/staff"""
        if find_user(email):
            return "Email sudah terdaftar"
        uid = next_id(db_users)
        db_users[uid] = {"id": uid, "nama": nama, "email": email, "password": password, "role": role}
        log_audit("admin", "CREATE_STAFF", email)
        return f"Staff berhasil ditambahkan (id={uid})"

    @rpc(_returns=Array(UserModel))
    def get_all_users(self):
        """GET /users"""
        return [UserModel(**u) for u in db_users.values()]

    @rpc(Integer, _returns=UserModel)
    def get_user(self, user_id):
        """GET /users/{id}"""
        u = db_users.get(user_id)
        return UserModel(**u) if u else UserModel()

    @rpc(Integer, Unicode, Unicode, Unicode, Unicode, _returns=Unicode)
    def update_user(self, user_id, nama, email, password, role):
        """PUT /users/{id}"""
        if user_id not in db_users:
            return "User tidak ditemukan"
        db_users[user_id].update({"nama": nama, "email": email, "password": password, "role": role})
        log_audit(email, "UPDATE_USER", f"user {user_id}")
        return f"User {user_id} berhasil diupdate"

    @rpc(Integer, _returns=Unicode)
    def delete_user(self, user_id):
        """DELETE /users/{id}"""
        if user_id not in db_users:
            return "User tidak ditemukan"
        del db_users[user_id]
        log_audit("admin", "DELETE_USER", f"user {user_id}")
        return f"User {user_id} berhasil dihapus"

    @rpc(Unicode, Unicode, Unicode, _returns=Unicode)
    def change_password(self, email, old_password, new_password):
        """POST /users/change_password"""
        user = find_user(email)
        if not user or user["password"] != old_password:
            return "Password lama salah"
        user["password"] = new_password
        log_audit(email, "CHANGE_PASSWORD", "")
        return "Password berhasil diganti"

    @rpc(Unicode, _returns=Unicode)
    def forgot_password(self, email):
        """POST /users/forgot_password"""
        user = find_user(email)
        if not user:
            return "Email tidak terdaftar"
        token = f"{user['id']:06d}"
        db_reset_tokens[email] = token
        log_audit(email, "FORGOT_PASSWORD", f"token {token} (simulasi)")
        return f"Token reset telah dikirim: {token}"

    @rpc(Unicode, Unicode, _returns=Unicode)
    def get_token(self, email, token):
        """POST /users/get_token"""
        if db_reset_tokens.get(email) != token:
            return "Token tidak valid"
        return "Token valid, silakan reset password"

    @rpc(Unicode, Unicode, _returns=Boolean)
    def check_token(self, email, token):
        """POST /users/check_token"""
        return db_reset_tokens.get(email) == token