from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from ..db import db_models, log_audit, next_id

router = APIRouter(prefix="/api/v1/models", tags=["ML Models (SuperAdmin)"])


class ModelIn(BaseModel):
    nama: str
    deskripsi: str = ""
    akurasi: float = 0.0


@router.post("", status_code=status.HTTP_201_CREATED, summary="Upload model ML")
def upload_model(body: ModelIn):
    mid = next_id(db_models)
    db_models[mid] = {"id": mid, **body.model_dump()}
    log_audit("superadmin", "UPLOAD_MODEL", body.nama)
    return {"message": "Model berhasil diupload", "data": db_models[mid]}


@router.get("", summary="List model")
def list_models():
    return {"data": list(db_models.values()), "total": len(db_models)}


@router.put("/{model_id}", summary="Update model")
def update_model(model_id: int, body: ModelIn):
    if model_id not in db_models:
        raise HTTPException(status_code=404, detail="Model tidak ditemukan")
    db_models[model_id].update(body.model_dump())
    log_audit("superadmin", "UPDATE_MODEL", f"model {model_id}")
    return {"message": "Model berhasil diupdate", "data": db_models[model_id]}


@router.delete("/{model_id}", summary="Hapus model")
def delete_model(model_id: int):
    if model_id not in db_models:
        raise HTTPException(status_code=404, detail="Model tidak ditemukan")
    del db_models[model_id]
    log_audit("superadmin", "DELETE_MODEL", f"model {model_id}")
    return {"message": "Model berhasil dihapus"}