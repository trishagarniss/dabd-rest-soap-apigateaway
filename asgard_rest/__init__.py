from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routers import (
    academics,
    attendances,
    audit,
    auth,
    models,
    predictions,
    socio_economics,
    students,
    tenants,
    users,
)

app = FastAPI(
    title="ASGARD REST API (42 Endpoint)",
    description=(
        "Mirror in-memory dari backend ASGARD (FastAPI) untuk perbandingan REST vs SOAP.\n\n"
        "Base URL: /api/v1  |  Buka Swagger UI: http://localhost:8002/docs\n"
        "Tiap resource punya file router sendiri di asgard_rest/routers/.\n"
        "Semua data disimpan di memori (reset saat server restart)."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth)
app.include_router(tenants)
app.include_router(users)
app.include_router(students)
app.include_router(academics)
app.include_router(attendances)
app.include_router(socio_economics)
app.include_router(models)
app.include_router(predictions)
app.include_router(audit)