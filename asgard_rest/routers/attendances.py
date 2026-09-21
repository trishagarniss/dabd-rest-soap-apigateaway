from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from ..db import db_attendances, find_student, log_audit, next_id

router = APIRouter(prefix="/api/v1/attendances", tags=["Attendance"])


class AttendanceIn(BaseModel):
    student_id: int
    semester: int
    hadir: int
    sakit: int
    izin: int
    alpha: int


@router.post("", status_code=status.HTTP_201_CREATED, summary="Tambah data kehadiran")
def create_attendance(body: AttendanceIn):
    find_student(body.student_id)
    aid = next_id(db_attendances)
    db_attendances[aid] = {"id": aid, **body.model_dump()}
    log_audit("admin", "CREATE_ATTENDANCE", f"siswa {body.student_id}")
    return {"message": "Data kehadiran berhasil ditambahkan", "data": db_attendances[aid]}


@router.get("/student/{student_id}", summary="Data kehadiran siswa")
def get_attendance_by_student(student_id: int):
    return {"data": [a for a in db_attendances.values() if a["student_id"] == student_id]}


@router.put("/{attendance_id}", summary="Update data kehadiran")
def update_attendance(attendance_id: int, body: AttendanceIn):
    if attendance_id not in db_attendances:
        raise HTTPException(status_code=404, detail="Data kehadiran tidak ditemukan")
    db_attendances[attendance_id].update(body.model_dump())
    log_audit("admin", "UPDATE_ATTENDANCE", f"kehadiran {attendance_id}")
    return {"message": "Data kehadiran berhasil diupdate", "data": db_attendances[attendance_id]}


@router.delete("/{attendance_id}", summary="Hapus data kehadiran")
def delete_attendance(attendance_id: int):
    if attendance_id not in db_attendances:
        raise HTTPException(status_code=404, detail="Data kehadiran tidak ditemukan")
    del db_attendances[attendance_id]
    log_audit("admin", "DELETE_ATTENDANCE", f"kehadiran {attendance_id}")
    return {"message": "Data kehadiran berhasil dihapus"}