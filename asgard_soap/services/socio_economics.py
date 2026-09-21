from spyne import Array, Service, rpc
from spyne.model.primitive import Decimal, Integer, Unicode

from ..db import db_socio, log_audit, next_id
from ..models import SocioEconomicModel

# 4 operasi — padanan /socio-economics
class SocioEconomicService(Service):
    @rpc(Integer, Decimal, Integer, Integer, Decimal, _returns=Unicode)
    def create_socio_economic(self, student_id, penghasilan_ortu, jumlah_tanggungan, kip, jarak_rumah):
        """POST /socio-economics"""
        sid = next_id(db_socio)
        db_socio[sid] = {"id": sid, "student_id": student_id, "penghasilan_ortu": penghasilan_ortu,
                         "jumlah_tanggungan": jumlah_tanggungan, "kip": kip, "jarak_rumah": jarak_rumah}
        log_audit("admin", "CREATE_SOCIOECONOMIC", f"siswa {student_id}")
        return f"Data sosial-ekonomi berhasil ditambahkan (id={sid})"

    @rpc(Integer, _returns=Array(SocioEconomicModel))
    def get_socio_economic_by_student(self, student_id):
        """GET /socio-economics/student/{id}"""
        return [SocioEconomicModel(**s) for s in db_socio.values() if s["student_id"] == student_id]

    @rpc(Integer, Integer, Decimal, Integer, Integer, Decimal, _returns=Unicode)
    def update_socio_economic(self, socio_id, student_id, penghasilan_ortu, jumlah_tanggungan, kip, jarak_rumah):
        """PUT /socio-economics/{id}"""
        if socio_id not in db_socio:
            return "Data sosial-ekonomi tidak ditemukan"
        db_socio[socio_id].update({"student_id": student_id, "penghasilan_ortu": penghasilan_ortu,
                                   "jumlah_tanggungan": jumlah_tanggungan, "kip": kip, "jarak_rumah": jarak_rumah})
        log_audit("admin", "UPDATE_SOCIOECONOMIC", f"sosial-ekonomi {socio_id}")
        return f"Data sosial-ekonomi {socio_id} berhasil diupdate"

    @rpc(Integer, _returns=Unicode)
    def delete_socio_economic(self, socio_id):
        """DELETE /socio-economics/{id}"""
        if socio_id not in db_socio:
            return "Data sosial-ekonomi tidak ditemukan"
        del db_socio[socio_id]
        log_audit("admin", "DELETE_SOCIOECONOMIC", f"sosial-ekonomi {socio_id}")
        return f"Data sosial-ekonomi {socio_id} berhasil dihapus"