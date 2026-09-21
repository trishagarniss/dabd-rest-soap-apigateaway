from spyne import Array, Service, rpc
from spyne.model.primitive import Integer, Unicode

from ..db import db_audits, db_tenants, log_audit, next_id
from ..models import TenantModel

# 6 operasi — padanan /tenants
class TenantService(Service):
    @rpc(Unicode, Unicode, Unicode, _returns=Unicode)
    def create_tenant(self, nama, alamat, email):
        """POST /tenants"""
        tid = next_id(db_tenants)
        db_tenants[tid] = {"id": tid, "nama": nama, "alamat": alamat, "email": email, "reg_code": f"RC{tid}"}
        log_audit("superadmin", "CREATE_TENANT", nama)
        return f"Tenant berhasil dibuat (id={tid})"

    @rpc(_returns=Array(TenantModel))
    def get_all_tenants(self):
        """GET /tenants"""
        return [TenantModel(**t) for t in db_tenants.values()]

    @rpc(Integer, _returns=TenantModel)
    def get_tenant(self, tenant_id):
        """GET /tenants/{id}"""
        t = db_tenants.get(tenant_id)
        return TenantModel(**t) if t else TenantModel()

    @rpc(Integer, Unicode, Unicode, Unicode, _returns=Unicode)
    def update_tenant(self, tenant_id, nama, alamat, email):
        """PUT /tenants/{id}"""
        if tenant_id not in db_tenants:
            return "Tenant tidak ditemukan"
        db_tenants[tenant_id].update({"nama": nama, "alamat": alamat, "email": email})
        log_audit("superadmin", "UPDATE_TENANT", f"tenant {tenant_id}")
        return f"Tenant {tenant_id} berhasil diupdate"

    @rpc(Integer, _returns=Unicode)
    def delete_tenant(self, tenant_id):
        """DELETE /tenants/{id}"""
        if tenant_id not in db_tenants:
            return "Tenant tidak ditemukan"
        del db_tenants[tenant_id]
        log_audit("superadmin", "DELETE_TENANT", f"tenant {tenant_id}")
        return f"Tenant {tenant_id} berhasil dihapus"

    @rpc(Integer, _returns=Unicode)
    def regenerate_code(self, tenant_id):
        """POST /tenants/{id}/regenerate-code"""
        if tenant_id not in db_tenants:
            return "Tenant tidak ditemukan"
        code = f"RC{tenant_id}-{len(db_audits) + 1}"
        db_tenants[tenant_id]["reg_code"] = code
        log_audit("superadmin", "REGENERATE_CODE", f"tenant {tenant_id}")
        return f"Kode registrasi baru: {code}"