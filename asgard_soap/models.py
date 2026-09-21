from spyne import ComplexModel
from spyne.model.primitive import Boolean, Decimal, Integer, Unicode


class TenantModel(ComplexModel):
    id = Integer
    nama = Unicode
    alamat = Unicode
    email = Unicode
    reg_code = Unicode


class UserModel(ComplexModel):
    id = Integer
    nama = Unicode
    email = Unicode
    role = Unicode
    password = Unicode


class StudentModel(ComplexModel):
    id = Integer
    nis = Unicode
    nama = Unicode
    kelas = Unicode
    jenis_kelamin = Unicode
    alamat = Unicode
    is_active = Boolean


class AcademicModel(ComplexModel):
    id = Integer
    student_id = Integer
    semester = Integer
    rata_rata = Decimal
    jumlah_mapel_tidak_tuntas = Integer


class AttendanceModel(ComplexModel):
    id = Integer
    student_id = Integer
    semester = Integer
    hadir = Integer
    sakit = Integer
    izin = Integer
    alpha = Integer


class SocioEconomicModel(ComplexModel):
    id = Integer
    student_id = Integer
    penghasilan_ortu = Decimal
    jumlah_tanggungan = Integer
    kip = Integer
    jarak_rumah = Decimal


class ModelMlModel(ComplexModel):
    id = Integer
    nama = Unicode
    deskripsi = Unicode
    akurasi = Decimal


class PredictionModel(ComplexModel):
    id = Integer
    student_id = Integer
    model_id = Integer
    skor_risiko = Decimal
    level = Unicode
    keterangan = Unicode
    tanggal = Unicode


class AuditModel(ComplexModel):
    id = Integer
    aktor = Unicode
    aksi = Unicode
    detail = Unicode
    waktu = Unicode


class AuthModel(ComplexModel):
    token = Unicode
    role = Unicode
    email = Unicode
    message = Unicode