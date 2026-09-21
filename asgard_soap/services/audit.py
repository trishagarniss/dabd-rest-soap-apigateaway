from spyne import Array, Service, rpc

from ..db import db_audits
from ..models import AuditModel

# 1 operasi — padanan /audit-logs
class AuditService(Service):
    @rpc(_returns=Array(AuditModel))
    def get_audit_logs(self):
        """GET /audit-logs"""
        return [AuditModel(**a) for a in db_audits]