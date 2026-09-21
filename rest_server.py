from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List

app = FastAPI(
    title="API Data Mahasiswa",
    description="Contoh REST API untuk mengelola data mahasiswa (CRUD).\n\n"
                "Buka Swagger UI: http://localhost:8000/docs",
    version="1.0.0",
)

class Mahasiswa(BaseModel):
    nim: str
    nama: str
    jurusan: str
    semester: int

# Data dummy
db: List[dict] = [
    {"nim": "10221001", "nama": "Andi Pratama", "jurusan": "Informatika", "semester": 4},
    {"nim": "10221002", "nama": "Siti Rahmawati", "jurusan": "Sistem Informasi", "semester": 3},
]

@app.get("/api/mahasiswa", summary="Ambil semua mahasiswa")
def get_all():
    return {"data": db, "total": len(db)}

@app.get("/api/mahasiswa/{nim}", summary="Ambil mahasiswa by NIM")
def get_by_nim(nim: str):
    for m in db:
        if m["nim"] == nim:
            return m
    raise HTTPException(status_code=404, detail="Mahasiswa tidak ditemukan")

@app.post("/api/mahasiswa", status_code=201, summary="Tambah mahasiswa baru")
def create(mhs: Mahasiswa):
    db.append(mhs.model_dump())
    return {"message": "Berhasil ditambahkan", "data": mhs.model_dump()}

@app.put("/api/mahasiswa/{nim}", summary="Update data mahasiswa")
def update(nim: str, mhs: Mahasiswa):
    for i, m in enumerate(db):
        if m["nim"] == nim:
            db[i] = mhs.model_dump()
            return {"message": "Berhasil diupdate", "data": mhs.model_dump()}
    raise HTTPException(status_code=404, detail="Mahasiswa tidak ditemukan")

@app.delete("/api/mahasiswa/{nim}", summary="Hapus data mahasiswa")
def delete(nim: str):
    global db
    for m in db:
        if m["nim"] == nim:
            db = [x for x in db if x["nim"] != nim]
            return {"message": f"Mahasiswa {nim} berhasil dihapus"}
    raise HTTPException(status_code=404, detail="Mahasiswa tidak ditemukan")
