from spyne import Array, Service, rpc
from spyne.model.primitive import Integer, Unicode

from ..db import _prediction_model, _record_prediction, db_predictions, db_students, log_audit
from ..models import PredictionModel

_RISK_CODE_MAP = {
    "0": "RENDAH",
    "1": "SEDANG",
    "2": "TINGGI",
    "RENDAH": "RENDAH",
    "SEDANG": "SEDANG",
    "TINGGI": "TINGGI",
}


def _csv_predict(csv_content, model_id):
    hasil = []
    for baris in (csv_content or "").strip().splitlines()[1:]:
        if not baris.strip():
            continue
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


# 8 operasi — padanan lengkap /predictions (setara rsi-project)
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
        hasil = _csv_predict(csv_content, model_id)
        log_audit("counselor", "PREDICT_BULK", f"{len(hasil)} baris")
        return hasil

    @rpc(Integer, _returns=Array(PredictionModel))
    def predict_all(self, model_id):
        """POST /predictions/all — prediksi semua siswa yang belum pernah diprediksi"""
        predicted_ids = {p["student_id"] for p in db_predictions}
        hasil = []
        for student_id in sorted(db_students.keys()):
            if student_id not in predicted_ids:
                pid, skor, level, ket, tgl = _record_prediction(student_id, model_id)
                hasil.append(_prediction_model(pid, student_id, model_id, skor, level, ket, tgl))
        log_audit("counselor", "PREDICT_ALL", f"{len(hasil)} siswa baru diprediksi")
        return hasil

    @rpc(_returns=Array(PredictionModel))
    def get_all_student_predictions(self):
        """GET /predictions/student/all — seluruh riwayat prediksi semua siswa"""
        return [PredictionModel(**p) for p in db_predictions]

    @rpc(Integer, _returns=Array(PredictionModel))
    def get_prediction_history(self, student_id):
        """GET /predictions/student/{id}"""
        return [PredictionModel(**p) for p in db_predictions if p["student_id"] == student_id]

    @rpc(_returns=Integer)
    def get_prediction_count(self):
        """GET /predictions/count — jumlah siswa unik yang sudah diprediksi"""
        return len({p["student_id"] for p in db_predictions})

    @rpc(Unicode, _returns=Array(PredictionModel))
    def get_all_predictions(self, risk_status):
        """GET /predictions?risk_status=... — prediksi terbaru per siswa (opsional filter)"""
        latest_by_student = {}
        for p in db_predictions:
            latest_by_student[p["student_id"]] = p
        rows = list(latest_by_student.values())
        if risk_status and risk_status.strip():
            normalized = _RISK_CODE_MAP.get(risk_status.strip().upper())
            if normalized is None:
                return []
            rows = [r for r in rows if r["level"] == normalized]
        return [PredictionModel(**r) for r in rows]

    @rpc(Unicode, Integer, _returns=Array(PredictionModel))
    def upload_csv(self, csv_content, model_id):
        """POST /predictions/upload-csv — upload isi CSV (header + NIS per baris)"""
        hasil = _csv_predict(csv_content, model_id)
        log_audit("admin", "UPLOAD_CSV", f"{len(hasil)} baris")
        return hasil