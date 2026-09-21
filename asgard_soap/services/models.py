from spyne import Array, Service, rpc
from spyne.model.primitive import Decimal, Integer, Unicode

from ..db import db_models, log_audit, next_id
from ..models import ModelMlModel

# 4 operasi — padanan /models
class ModelService(Service):
    @rpc(Unicode, Unicode, Decimal, _returns=Unicode)
    def upload_model(self, nama, deskripsi, akurasi):
        """POST /models"""
        mid = next_id(db_models)
        db_models[mid] = {"id": mid, "nama": nama, "deskripsi": deskripsi, "akurasi": akurasi}
        log_audit("superadmin", "UPLOAD_MODEL", nama)
        return f"Model berhasil diupload (id={mid})"

    @rpc(_returns=Array(ModelMlModel))
    def get_all_models(self):
        """GET /models"""
        return [ModelMlModel(**m) for m in db_models.values()]

    @rpc(Integer, Unicode, Unicode, Decimal, _returns=Unicode)
    def update_model(self, model_id, nama, deskripsi, akurasi):
        """PUT /models/{id}"""
        if model_id not in db_models:
            return "Model tidak ditemukan"
        db_models[model_id].update({"nama": nama, "deskripsi": deskripsi, "akurasi": akurasi})
        log_audit("superadmin", "UPDATE_MODEL", f"model {model_id}")
        return f"Model {model_id} berhasil diupdate"

    @rpc(Integer, _returns=Unicode)
    def delete_model(self, model_id):
        """DELETE /models/{id}"""
        if model_id not in db_models:
            return "Model tidak ditemukan"
        del db_models[model_id]
        log_audit("superadmin", "DELETE_MODEL", f"model {model_id}")
        return f"Model {model_id} berhasil dihapus"