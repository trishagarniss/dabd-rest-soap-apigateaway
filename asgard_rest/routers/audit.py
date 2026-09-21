from fastapi import APIRouter

from ..db import db_audits

router = APIRouter(prefix="/api/v1/audit-logs", tags=["Audit Logs (Admin)"])


@router.get("", summary="Lihat log aktivitas")
def list_audit_logs():
    return {"data": db_audits, "total": len(db_audits)}