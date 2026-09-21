from spyne import Application
from spyne.protocol.soap import Soap11
from spyne.server.wsgi import WsgiApplication

from .services import (
    AcademicService,
    AttendanceService,
    AuditService,
    AuthService,
    ModelService,
    PredictionService,
    SocioEconomicService,
    StudentService,
    TenantService,
    UserService,
)

SERVICES = [
    AuthService,
    TenantService,
    UserService,
    StudentService,
    AcademicService,
    AttendanceService,
    SocioEconomicService,
    ModelService,
    PredictionService,
    AuditService,
]

application = Application(
    SERVICES,
    tns="asgard.soap",
    in_protocol=Soap11(validator="lxml"),
    out_protocol=Soap11(),
)

wsgi_app = WsgiApplication(application)