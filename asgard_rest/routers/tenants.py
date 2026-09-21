from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from ..db import db_audits, db_tenants, log_audit, next_id

router = APIRouter(prefix="/api/v1/tenants", tags=["Tenants (SuperAdmin)"])


class TenantIn(BaseModel):
    nama: str
    alamat: str
    email: str


@router.post("", status_code=status.HTTP_201_CREATED, summary="Buat tenant baru")
def create_tenant(body: TenantIn):
    tid = next_id(db_tenants)
    db_tenants[tid] = {"id": tid, "nama": body.nama, "alamat": body.alamat, "email": body.email, "reg_code": f"RC{tid}"}
    log_audit("superadmin", "CREATE_TENANT", body.nama)
    return {"message": "Tenant berhasil dibuat", "data": db_tenants[tid]}


@router.get("", summary="List semua tenant")
def list_tenants():
    return {"data": list(db_tenants.values()), "total": len(db_tenants)}


@router.get("/{tenant_id}", summary="Detail tenant")
def get_tenant(tenant_id: int):
    t = db_tenants.get(tenant_id)
    if not t:
        raise HTTPException(status_code=404, detail="Tenant tidak ditemukan")
    return t


@router.put("/{tenant_id}", summary="Update tenant")
def update_tenant(tenant_id: int, body: TenantIn):
    if tenant_id not in db_tenants:
        raise HTTPException(status_code=404, detail="Tenant tidak ditemukan")
    db_tenants[tenant_id].update(body.model_dump())
    log_audit("superadmin", "UPDATE_TENANT", f"tenant {tenant_id}")
    return {"message": "Tenant berhasil diupdate", "data": db_tenants[tenant_id]}


@router.delete("/{tenant_id}", summary="Hapus tenant")
def delete_tenant(tenant_id: int):
    if tenant_id not in db_tenants:
        raise HTTPException(status_code=404, detail="Tenant tidak ditemukan")
    del db_tenants[tenant_id]
    log_audit("superadmin", "DELETE_TENANT", f"tenant {tenant_id}")
    return {"message": "Tenant berhasil dihapus"}


@router.post("/{tenant_id}/regenerate-code", summary="Generate ulang kode registrasi")
def regenerate_code(tenant_id: int):
    if tenant_id not in db_tenants:
        raise HTTPException(status_code=404, detail="Tenant tidak ditemukan")
    db_tenants[tenant_id]["reg_code"] = f"RC{tenant_id}-{len(db_audits) + 1}"
    log_audit("superadmin", "REGENERATE_CODE", f"tenant {tenant_id}")
    return {"message": "Kode registrasi digenerate", "reg_code": db_tenants[tenant_id]["reg_code"]}