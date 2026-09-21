from .academics import AcademicService
from .attendances import AttendanceService
from .audit import AuditService
from .auth import AuthService
from .models import ModelService
from .predictions import PredictionService
from .socio_economics import SocioEconomicService
from .students import StudentService
from .tenants import TenantService
from .users import UserService

__all__ = [
    "AuthService",
    "TenantService",
    "UserService",
    "StudentService",
    "AcademicService",
    "AttendanceService",
    "SocioEconomicService",
    "ModelService",
    "PredictionService",
    "AuditService",
]