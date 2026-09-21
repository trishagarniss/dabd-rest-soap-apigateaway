from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from ..db import db_students, find_student, log_audit, next_id

router = APIRouter(prefix="/api/v1/students", tags=["Students"])


class StudentIn(BaseModel):
    nis: str
    nama: str
    kelas: str
    jenis_kelamin: str = "L"
    alamat: str
    is_active: bool = True


@router.post("", status_code=status.HTTP_201_CREATED, summary="Tambah siswa")
def create_student(body: StudentIn):
    if any(s["nis"] == body.nis for s in db_students.values()):
        raise HTTPException(status_code=409, detail="NIS sudah terdaftar")
    sid = next_id(db_students)
    db_students[sid] = {"id": sid, **body.model_dump()}
    log_audit("admin", "CREATE_STUDENT", body.nis)
    return {"message": "Siswa berhasil ditambahkan", "data": db_students[sid]}


@router.get("", summary="List siswa")
def list_students():
    return {"data": list(db_students.values()), "total": len(db_students)}


@router.get("/{student_id}", summary="Detail siswa")
def get_student(student_id: int):
    return find_student(student_id)


@router.put("/{student_id}", summary="Update siswa")
def update_student(student_id: int, body: StudentIn):
    find_student(student_id)
    db_students[student_id].update(body.model_dump())
    log_audit("admin", "UPDATE_STUDENT", f"siswa {student_id}")
    return {"message": "Siswa berhasil diupdate", "data": db_students[student_id]}


@router.delete("/{student_id}", summary="Hapus siswa")
def delete_student(student_id: int):
    find_student(student_id)
    del db_students[student_id]
    log_audit("admin", "DELETE_STUDENT", f"siswa {student_id}")
    return {"message": "Siswa berhasil dihapus"}