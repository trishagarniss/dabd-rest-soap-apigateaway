from spyne import Array, Service, rpc
from spyne.model.primitive import Integer, Unicode

from ..db import db_attendances, log_audit, next_id
from ..models import AttendanceModel

# 4 operasi — padanan /attendances
class AttendanceService(Service):
    @rpc(Integer, Integer, Integer, Integer, Integer, Integer, _returns=Unicode)
    def create_attendance(self, student_id, semester, hadir, sakit, izin, alpha):
        """POST /attendances"""
        aid = next_id(db_attendances)
        db_attendances[aid] = {"id": aid, "student_id": student_id, "semester": semester,
                               "hadir": hadir, "sakit": sakit, "izin": izin, "alpha": alpha}
        log_audit("admin", "CREATE_ATTENDANCE", f"siswa {student_id}")
        return f"Data kehadiran berhasil ditambahkan (id={aid})"

    @rpc(Integer, _returns=Array(AttendanceModel))
    def get_attendance_by_student(self, student_id):
        """GET /attendances/student/{id}"""
        return [AttendanceModel(**a) for a in db_attendances.values() if a["student_id"] == student_id]

    @rpc(Integer, Integer, Integer, Integer, Integer, Integer, Integer, _returns=Unicode)
    def update_attendance(self, attendance_id, student_id, semester, hadir, sakit, izin, alpha):
        """PUT /attendances/{id}"""
        if attendance_id not in db_attendances:
            return "Data kehadiran tidak ditemukan"
        db_attendances[attendance_id].update({"student_id": student_id, "semester": semester,
                                              "hadir": hadir, "sakit": sakit, "izin": izin, "alpha": alpha})
        log_audit("admin", "UPDATE_ATTENDANCE", f"kehadiran {attendance_id}")
        return f"Data kehadiran {attendance_id} berhasil diupdate"

    @rpc(Integer, _returns=Unicode)
    def delete_attendance(self, attendance_id):
        """DELETE /attendances/{id}"""
        if attendance_id not in db_attendances:
            return "Data kehadiran tidak ditemukan"
        del db_attendances[attendance_id]
        log_audit("admin", "DELETE_ATTENDANCE", f"kehadiran {attendance_id}")
        return f"Data kehadiran {attendance_id} berhasil dihapus"