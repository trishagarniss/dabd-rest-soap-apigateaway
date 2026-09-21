from datetime import datetime
from typing import List, Optional

from fastapi import HTTPException

# ---------------------------- In-memory DB ----------------------------
db_tenants = {
    1: {"id": 1, "nama": "SMAN 1 Bandung", "alamat": "Jl. Merdeka No.1", "email": "sman1@asgard.id", "reg_code": "RSI2025"},
    2: {"id": 2, "nama": "SMPN 2 Surabaya", "alamat": "Jl. Ahmad Yani No.2", "email": "smpn2@asgard.id", "reg_code": "ASGARD24"},
}
db_users = {
    1: {"id": 1, "nama": "Trisha Garnis W.", "email": "trisha@asgard.com", "password": "password123", "role": "SUPERADMIN"},
    2: {"id": 2, "nama": "Budi Santoso", "email": "budi@sman1.id", "password": "password123", "role": "ADMIN"},
    3: {"id": 3, "nama": "Siti Nurhaliza", "email": "siti@sman1.id", "password": "password123", "role": "COUNSELOR"},
}
db_students = {
    1: {"id": 1, "nis": "21001", "nama": "Andi Pratama", "kelas": "XI IPA 1", "jenis_kelamin": "L", "alamat": "Jl. Melati No.3", "is_active": True},
    2: {"id": 2, "nis": "21002", "nama": "Bella Anggraini", "kelas": "XI IPA 2", "jenis_kelamin": "P", "alamat": "Jl. Anggrek No.5", "is_active": True},
}
db_academics = {
    1: {"id": 1, "student_id": 1, "semester": 5, "rata_rata": 78.5, "jumlah_mapel_tidak_tuntas": 2},
    2: {"id": 2, "student_id": 2, "semester": 5, "rata_rata": 88.0, "jumlah_mapel_tidak_tuntas": 0},
}
db_attendances = {
    1: {"id": 1, "student_id": 1, "semester": 5, "hadir": 80, "sakit": 3, "izin": 2, "alpha": 15},
    2: {"id": 2, "student_id": 2, "semester": 5, "hadir": 95, "sakit": 2, "izin": 3, "alpha": 0},
}
db_socio = {
    1: {"id": 1, "student_id": 1, "penghasilan_ortu": 1500000, "jumlah_tanggungan": 5, "kip": 1, "jarak_rumah": 12.5},
    2: {"id": 2, "student_id": 2, "penghasilan_ortu": 8000000, "jumlah_tanggungan": 3, "kip": 0, "jarak_rumah": 3.0},
}
db_models = {
    1: {"id": 1, "nama": "Random Forest v1", "deskripsi": "Model default dropout", "akurasi": 0.87},
}
db_predictions: List[dict] = []
db_reset_tokens: dict = {}
db_audits: List[dict] = []

# ------------------------------ Helpers ------------------------------
def next_id(store: dict) -> int:
    return max(store.keys(), default=0) + 1


def next_prediction_id():
    return max((p["id"] for p in db_predictions), default=0) + 1


def log_audit(aktor: str, aksi: str, detail: str = "") -> None:
    db_audits.append({
        "id": len(db_audits) + 1,
        "aktor": aktor,
        "aksi": aksi,
        "detail": detail,
        "waktu": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    })


def find_user(email: str) -> Optional[dict]:
    return next((u for u in db_users.values() if u["email"] == email), None)


def find_student(student_id: int) -> dict:
    s = db_students.get(student_id)
    if not s:
        raise HTTPException(status_code=404, detail=f"Siswa {student_id} tidak ditemukan")
    return s


def _skor_risiko(student_id: int) -> tuple:
    att = next((a for a in db_attendances.values() if a["student_id"] == student_id), None)
    acd = next((a for a in db_academics.values() if a["student_id"] == student_id), None)
    soc = next((s for s in db_socio.values() if s["student_id"] == student_id), None)
    skor = 0.0
    catatan = []
    if att:
        if att["alpha"] >= 10:
            skor += 0.4
            catatan.append("alpha tinggi")
        if att["hadir"] < 85:
            skor += 0.2
    if acd and acd["rata_rata"] < 75:
        skor += 0.2
    if soc:
        if soc["penghasilan_ortu"] < 2000000:
            skor += 0.1
        if soc["jarak_rumah"] > 10:
            skor += 0.1
    level = "TINGGI" if skor >= 0.6 else ("SEDANG" if skor >= 0.3 else "RENDAH")
    return round(skor, 2), level, "; ".join(catatan) or "tidak ada indikator"