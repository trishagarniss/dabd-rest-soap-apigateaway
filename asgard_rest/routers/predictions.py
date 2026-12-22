from datetime import datetime
from typing import Optional

from fastapi import APIRouter, File, HTTPException, Query, UploadFile
from pydantic import BaseModel

from ..db import _skor_risiko, db_predictions, db_students, find_student, log_audit, next_prediction_id

router = APIRouter(prefix="/api/v1/predictions", tags=["Risk Prediction"])

_RISK_CODE_MAP = {
    "0": "RENDAH",
    "1": "SEDANG",
    "2": "TINGGI",
    "RENDAH": "RENDAH",
    "SEDANG": "SEDANG",
    "TINGGI": "TINGGI",
}


class ModelRefIn(BaseModel):
    model_id: int = 1


class BulkPredictIn(BaseModel):
    model_id: int = 1
    csv_content: str  # header harus berisi kolom "nis"


def _make_prediction(student_id: int, model_id: int) -> dict:
    pid = next_prediction_id()
    skor, level, ket = _skor_risiko(student_id)
    rec = {
        "id": pid,
        "student_id": student_id,
        "model_id": model_id,
        "skor_risiko": skor,
        "level": level,
        "keterangan": ket,
        "tanggal": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    db_predictions.append(rec)
    return rec


def _run_csv_prediction(csv_content: str, model_id: int) -> list[dict]:
    hasil = []
    for baris in csv_content.strip().splitlines()[1:]:  # skip header
        if not baris.strip():
            continue
        nis = baris.split(",")[0].strip()
        siswa = next((s for s in db_students.values() if s["nis"] == nis), None)
        if not siswa:
            hasil.append({"nis": nis, "skor_risiko": None, "level": "SISWA TIDAK DITEMUKAN"})
            continue
        rec = _make_prediction(siswa["id"], model_id)
        hasil.append({
            "nis": nis,
            "student_id": siswa["id"],
            "skor_risiko": rec["skor_risiko"],
            "level": rec["level"],
            "keterangan": rec["keterangan"],
        })
    return hasil


@router.post("/student/{student_id}", summary="Prediksi risiko siswa")
def predict_student(student_id: int, body: Optional[ModelRefIn] = None):
    find_student(student_id)
    rec = _make_prediction(student_id, body.model_id if body else 1)
    log_audit("counselor", "PREDICT", f"siswa {student_id}")
    return rec


@router.post("/bulk", summary="Prediksi massal via CSV (body JSON)")
def predict_bulk(body: BulkPredictIn):
    hasil = _run_csv_prediction(body.csv_content, body.model_id)
    log_audit("counselor", "PREDICT_BULK", f"{len(hasil)} baris")
    return {"message": "Prediksi bulk selesai", "hasil": hasil}


@router.post("/all", summary="Prediksi semua siswa yang belum pernah diprediksi")
def predict_all(body: Optional[ModelRefIn] = None):
    model_id = body.model_id if body else 1
    predicted_ids = {p["student_id"] for p in db_predictions}
    hasil = []
    for student_id in sorted(db_students.keys()):
        if student_id not in predicted_ids:
            hasil.append(_make_prediction(student_id, model_id))
    log_audit("counselor", "PREDICT_ALL", f"{len(hasil)} siswa baru diprediksi")
    return {
        "status": "success",
        "message": f"{len(hasil)} siswa berhasil diprediksi.",
        "data": hasil,
    }


@router.get("/student/all", summary="Riwayat prediksi seluruh siswa")
def get_all_student_predictions():
    return {"status": "success", "data": list(db_predictions)}


@router.get("/student/{student_id}", summary="Riwayat prediksi siswa")
def get_prediction_history(student_id: int):
    return {"data": [p for p in db_predictions if p["student_id"] == student_id]}


@router.get("/count", summary="Jumlah siswa yang sudah diprediksi")
def get_prediction_count():
    unique_students = len({p["student_id"] for p in db_predictions})
    return {
        "status": "success",
        "count": unique_students,
        "total_records": len(db_predictions),
    }


@router.get("", summary="Daftar prediksi terbaru per siswa (opsional filter risk_status)")
def get_all_predictions(risk_status: Optional[str] = Query(default=None, description="0/RENDAH, 1/SEDANG, atau 2/TINGGI")):
    latest_by_student: dict[int, dict] = {}
    for rec in db_predictions:
        latest_by_student[rec["student_id"]] = rec
    rows = list(latest_by_student.values())
    if risk_status is not None:
        normalized = _RISK_CODE_MAP.get(risk_status.strip().upper())
        if normalized is None:
            raise HTTPException(
                status_code=400,
                detail="risk_status tidak valid; gunakan 0/RENDAH, 1/SEDANG, atau 2/TINGGI.",
            )
        rows = [r for r in rows if r["level"] == normalized]
    return {"status": "success", "data": rows}


@router.post("/upload-csv", summary="Upload file CSV untuk prediksi massal")
async def upload_csv(file: UploadFile = File(...), model_id: int = Query(default=1)):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="File harus berformat CSV!")
    contents = (await file.read()).decode("utf-8", errors="replace")
    hasil = _run_csv_prediction(contents, model_id)
    log_audit("admin", "UPLOAD_CSV", f"{file.filename} ({len(hasil)} baris)")
    return {
        "status": "success",
        "message": f"Data berhasil diproses! {len(hasil)} baris dari {file.filename}.",
        "data": hasil,
    }