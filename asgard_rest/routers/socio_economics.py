from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from ..db import db_socio, find_student, log_audit, next_id

router = APIRouter(prefix="/api/v1/socio-economics", tags=["Socio-Economic"])


class SocioEconomicIn(BaseModel):
    student_id: int
    penghasilan_ortu: float
    jumlah_tanggungan: int
    kip: int
    jarak_rumah: float


@router.post("", status_code=status.HTTP_201_CREATED, summary="Tambah data sosial-ekonomi")
def create_socio_economic(body: SocioEconomicIn):
    find_student(body.student_id)
    sid = next_id(db_socio)
    db_socio[sid] = {"id": sid, **body.model_dump()}
    log_audit("admin", "CREATE_SOCIOECONOMIC", f"siswa {body.student_id}")
    return {"message": "Data sosial-ekonomi berhasil ditambahkan", "data": db_socio[sid]}


@router.get("/student/{student_id}", summary="Data sosial-ekonomi siswa")
def get_socio_economic_by_student(student_id: int):
    return {"data": [s for s in db_socio.values() if s["student_id"] == student_id]}


@router.put("/{socio_id}", summary="Update data sosial-ekonomi")
def update_socio_economic(socio_id: int, body: SocioEconomicIn):
    if socio_id not in db_socio:
        raise HTTPException(status_code=404, detail="Data sosial-ekonomi tidak ditemukan")
    db_socio[socio_id].update(body.model_dump())
    log_audit("admin", "UPDATE_SOCIOECONOMIC", f"sosial-ekonomi {socio_id}")
    return {"message": "Data sosial-ekonomi berhasil diupdate", "data": db_socio[socio_id]}


@router.delete("/{socio_id}", summary="Hapus data sosial-ekonomi")
def delete_socio_economic(socio_id: int):
    if socio_id not in db_socio:
        raise HTTPException(status_code=404, detail="Data sosial-ekonomi tidak ditemukan")
    del db_socio[socio_id]
    log_audit("admin", "DELETE_SOCIOECONOMIC", f"sosial-ekonomi {socio_id}")
    return {"message": "Data sosial-ekonomi berhasil dihapus"}