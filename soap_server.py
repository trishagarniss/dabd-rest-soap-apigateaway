from spyne import Application, Array, ComplexModel, Integer, Service, Unicode, rpc
from spyne.protocol.soap import Soap11
from spyne.server.wsgi import WsgiApplication
from wsgiref.simple_server import make_server

class Mahasiswa(ComplexModel):
    nim = Unicode
    nama = Unicode
    jurusan = Unicode
    semester = Integer

# Data dummy
db = [
    Mahasiswa(nim="10221001", nama="Andi Pratama", jurusan="Informatika", semester=4),
    Mahasiswa(nim="10221002", nama="Siti Rahmawati", jurusan="Sistem Informasi", semester=3),
]

class MahasiswaService(Service):
    @rpc(_returns=Array(Mahasiswa))
    def get_all(self):
        """Ambil semua data mahasiswa"""
        return db

    @rpc(Unicode, _returns=Array(Mahasiswa))
    def get_by_nim(self, nim):
        """Ambil data mahasiswa berdasarkan NIM"""
        for m in db:
            if m.nim == nim:
                return [m]
        return []

    @rpc(Unicode, Unicode, Unicode, Integer, _returns=Unicode)
    def create(self, nim, nama, jurusan, semester):
        """Tambah mahasiswa baru"""
        db.append(Mahasiswa(nim=nim, nama=nama, jurusan=jurusan, semester=semester))
        return f"Mahasiswa {nama} berhasil ditambahkan"

    @rpc(Unicode, Unicode, Unicode, Integer, _returns=Unicode)
    def update(self, nim, nama, jurusan, semester):
        """Update data mahasiswa"""
        for m in db:
            if m.nim == nim:
                m.nama = nama
                m.jurusan = jurusan
                m.semester = semester
                return f"Mahasiswa {nim} berhasil diupdate"
        return "Mahasiswa tidak ditemukan"

    @rpc(Unicode, _returns=Unicode)
    def delete(self, nim):
        """Hapus data mahasiswa"""
        global db
        db = [m for m in db if m.nim != nim]
        return f"Mahasiswa {nim} berhasil dihapus"

application = Application(
    [MahasiswaService],
    tns="mahasiswa.soap",
    in_protocol=Soap11(validator="lxml"),
    out_protocol=Soap11(),
)

wsgi_app = WsgiApplication(application)

if __name__ == "__main__":
    server = make_server("0.0.0.0", 8001, wsgi_app)
    print("=" * 50)
    print("SOAP SERVER BERJALAN")
    print("=" * 50)
    print("URL Service: http://localhost:8001/")
    print("WSDL      : http://localhost:8001/?wsdl")
    print("=" * 50)
    print("Buka browser ke URL WSDL untuk melihat deskripsi")
    print("layanan SOAP (karakteristik WSDL yang mirip")
    print("dengan Swagger UI pada REST API).")
    print("=" * 50)
    server.serve_forever()
