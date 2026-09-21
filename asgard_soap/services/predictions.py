from spyne import Array, Service, rpc
from spyne.model.primitive import Integer, Unicode

from ..db import _prediction_model, _record_prediction, db_predictions, db_students, log_audit
from ..models import PredictionModel

# 3 operasi — padanan /predictions
class PredictionService(Service):
    @rpc(Integer, Integer, _returns=PredictionModel)
    def predict_student(self, student_id, model_id):
        """POST /predictions/student/{id}"""
        if student_id not in db_students:
            return PredictionModel()
        pid, skor, level, ket, tgl = _record_prediction(student_id, model_id)
        log_audit("counselor", "PREDICT", f"siswa {student_id}")
        return _prediction_model(pid, student_id, model_id, skor, level, ket, tgl)

    @rpc(Unicode, Integer, _returns=Array(PredictionModel))
    def predict_bulk(self, csv_content, model_id):
        """POST /predictions/bulk  (csv_content: header + daftar NIS per baris)"""
        hasil = []
        for baris in csv_content.strip().splitlines()[1:]:
            nis = baris.split(",")[0].strip()
            siswa = next((s for s in db_students.values() if s["nis"] == nis), None)
            if not siswa:
                hasil.append(PredictionModel(id=0, student_id=0, model_id=model_id,
                                             skor_risiko=0, level="SISWA TIDAK DITEMUKAN",
                                             keterangan=f"NIS {nis} tidak ditemukan", tanggal=""))
                continue
            pid, skor, level, ket, tgl = _record_prediction(siswa["id"], model_id)
            hasil.append(_prediction_model(pid, siswa["id"], model_id, skor, level, ket, tgl))
        return hasil

    @rpc(Integer, _returns=Array(PredictionModel))
    def get_prediction_history(self, student_id):
        """GET /predictions/student/{id}"""
        return [PredictionModel(**p) for p in db_predictions if p["student_id"] == student_id]