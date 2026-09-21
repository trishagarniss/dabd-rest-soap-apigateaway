from spyne import Array, Service, rpc
from spyne.model.primitive import Boolean, Integer, Unicode

from ..db import db_students, log_audit, next_id
from ..models import StudentModel

# 5 operasi — padanan /students
class StudentService(Service):
    @rpc(Unicode, Unicode, Unicode, Unicode, Unicode, Boolean(default=True), _returns=Unicode)
    def create_student(self, nis, nama, kelas, jenis_kelamin, alamat, is_active=True):
        """POST /students"""
        if any(s["nis"] == nis for s in db_students.values()):
            return "NIS sudah terdaftar"
        sid = next_id(db_students)
        db_students[sid] = {"id": sid, "nis": nis, "nama": nama, "kelas": kelas,
                            "jenis_kelamin": jenis_kelamin, "alamat": alamat, "is_active": is_active}
        log_audit("admin", "CREATE_STUDENT", nis)
        return f"Siswa berhasil ditambahkan (id={sid})"

    @rpc(_returns=Array(StudentModel))
    def get_all_students(self):
        """GET /students"""
        return [StudentModel(**s) for s in db_students.values()]

    @rpc(Integer, _returns=StudentModel)
    def get_student(self, student_id):
        """GET /students/{id}"""
        s = db_students.get(student_id)
        return StudentModel(**s) if s else StudentModel()

    @rpc(Integer, Unicode, Unicode, Unicode, Unicode, Unicode, Boolean, _returns=Unicode)
    def update_student(self, student_id, nis, nama, kelas, jenis_kelamin, alamat, is_active):
        """PUT /students/{id}"""
        if student_id not in db_students:
            return "Siswa tidak ditemukan"
        db_students[student_id].update({"nis": nis, "nama": nama, "kelas": kelas,
                                        "jenis_kelamin": jenis_kelamin, "alamat": alamat, "is_active": is_active})
        log_audit("admin", "UPDATE_STUDENT", f"siswa {student_id}")
        return f"Siswa {student_id} berhasil diupdate"

    @rpc(Integer, _returns=Unicode)
    def delete_student(self, student_id):
        """DELETE /students/{id}"""
        if student_id not in db_students:
            return "Siswa tidak ditemukan"
        del db_students[student_id]
        log_audit("admin", "DELETE_STUDENT", f"siswa {student_id}")
        return f"Siswa {student_id} berhasil dihapus"