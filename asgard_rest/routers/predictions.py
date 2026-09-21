from datetime import datetime

from fastapi import APIRouter
from pydantic import BaseModel

from ..db import _skor_risiko, db_predictions, db_students, find_student, log_audit, next_prediction_id

router = APIRouter(prefix="/api/v1/predictions", tags=["Risk Prediction"])


class ModelRefIn(BaseModel):
    model_id: int = 1


class BulkPredictIn(BaseModel):
    model_id: int
    csv_content: str  # header harus berisi kolom "nis"


@router.post("/student/{student_id}", summary="Prediksi risiko siswa")
def predict_student(student_id: int, body: ModelRefIn = None):
    find_student(student_id)
    pid = next_prediction_id()
    skor, level, ket = _skor_risiko(student_id)
    rec = {
        "id": pid,
        "student_id": student_id,
        "model_id": body.model_id if body else 1,
        "skor_risiko": skor,
        "level": level,
        "keterangan": ket,
        "tanggal": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    db_predictions.append(rec)
    log_audit("counselor", "PREDICT", f"siswa {student_id}")
    return rec


@router.post("/bulk", summary="Prediksi massal via CSV")
def predict_bulk(body: BulkPredictIn):
    hasil = []
    for baris in body.csv_content.strip().splitlines()[1:]:  # skip header
        nis = baris.split(",")[0].strip()
        siswa = next((s for s in db_students.values() if s["nis"] == nis), None)
        if not siswa:
            hasil.append({"nis": nis, "skor_risiko": None, "level": "SISWA TIDAK DITEMUKAN"})
            continue
        skor, level, ket = _skor_risiko(siswa["id"])
        pid = next_prediction_id()
        db_predictions.append({
            "id": pid, "student_id": siswa["id"], "model_id": body.model_id,
            "skor_risiko": skor, "level": level, "keterangan": ket,
            "tanggal": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        })
        hasil.append({"nis": nis, "skor_risiko": skor, "level": level, "keterangan": ket})
    return {"message": "Prediksi bulk selesai", "hasil": hasil}


@router.get("/student/{student_id}", summary="Riwayat prediksi siswa")
def get_prediction_history(student_id: int):
    return {"data": [p for p in db_predictions if p["student_id"] == student_id]}