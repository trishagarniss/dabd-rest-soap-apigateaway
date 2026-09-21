from spyne import Array, Service, rpc
from spyne.model.primitive import Decimal, Integer, Unicode

from ..db import db_academics, log_audit, next_id
from ..models import AcademicModel

# 4 operasi — padanan /academics
class AcademicService(Service):
    @rpc(Integer, Integer, Decimal, Integer, _returns=Unicode)
    def create_academic(self, student_id, semester, rata_rata, jumlah_mapel_tidak_tuntas):
        """POST /academics"""
        aid = next_id(db_academics)
        db_academics[aid] = {"id": aid, "student_id": student_id, "semester": semester,
                             "rata_rata": rata_rata, "jumlah_mapel_tidak_tuntas": jumlah_mapel_tidak_tuntas}
        log_audit("admin", "CREATE_ACADEMIC", f"siswa {student_id}")
        return f"Data akademik berhasil ditambahkan (id={aid})"

    @rpc(Integer, _returns=Array(AcademicModel))
    def get_academic_by_student(self, student_id):
        """GET /academics/student/{id}"""
        return [AcademicModel(**a) for a in db_academics.values() if a["student_id"] == student_id]

    @rpc(Integer, Integer, Integer, Decimal, Integer, _returns=Unicode)
    def update_academic(self, academic_id, student_id, semester, rata_rata, jumlah_mapel_tidak_tuntas):
        """PUT /academics/{id}"""
        if academic_id not in db_academics:
            return "Data akademik tidak ditemukan"
        db_academics[academic_id].update({"student_id": student_id, "semester": semester,
                                          "rata_rata": rata_rata, "jumlah_mapel_tidak_tuntas": jumlah_mapel_tidak_tuntas})
        log_audit("admin", "UPDATE_ACADEMIC", f"akademik {academic_id}")
        return f"Data akademik {academic_id} berhasil diupdate"

    @rpc(Integer, _returns=Unicode)
    def delete_academic(self, academic_id):
        """DELETE /academics/{id}"""
        if academic_id not in db_academics:
            return "Data akademik tidak ditemukan"
        del db_academics[academic_id]
        log_audit("admin", "DELETE_ACADEMIC", f"akademik {academic_id}")
        return f"Data akademik {academic_id} berhasil dihapus"