from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from ..db import db_academics, find_student, log_audit, next_id

router = APIRouter(prefix="/api/v1/academics", tags=["Academic"])


class AcademicIn(BaseModel):
    student_id: int
    semester: int
    rata_rata: float
    jumlah_mapel_tidak_tuntas: int


@router.post("", status_code=status.HTTP_201_CREATED, summary="Tambah data akademik")
def create_academic(body: AcademicIn):
    find_student(body.student_id)
    aid = next_id(db_academics)
    db_academics[aid] = {"id": aid, **body.model_dump()}
    log_audit("admin", "CREATE_ACADEMIC", f"siswa {body.student_id}")
    return {"message": "Data akademik berhasil ditambahkan", "data": db_academics[aid]}


@router.get("/student/{student_id}", summary="Data akademik siswa")
def get_academic_by_student(student_id: int):
    return {"data": [a for a in db_academics.values() if a["student_id"] == student_id]}


@router.put("/{academic_id}", summary="Update data akademik")
def update_academic(academic_id: int, body: AcademicIn):
    if academic_id not in db_academics:
        raise HTTPException(status_code=404, detail="Data akademik tidak ditemukan")
    db_academics[academic_id].update(body.model_dump())
    log_audit("admin", "UPDATE_ACADEMIC", f"akademik {academic_id}")
    return {"message": "Data akademik berhasil diupdate", "data": db_academics[academic_id]}


@router.delete("/{academic_id}", summary="Hapus data akademik")
def delete_academic(academic_id: int):
    if academic_id not in db_academics:
        raise HTTPException(status_code=404, detail="Data akademik tidak ditemukan")
    del db_academics[academic_id]
    log_audit("admin", "DELETE_ACADEMIC", f"akademik {academic_id}")
    return {"message": "Data akademik berhasil dihapus"}