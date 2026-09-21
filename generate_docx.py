from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

doc = Document()

style = doc.styles['Normal']
font = style.font
font.name = 'Calibri'
font.size = Pt(11)

for section in doc.sections:
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(2.54)
    section.right_margin = Cm(2.54)

def set_cell_shading(cell, color):
    shading = OxmlElement('w:shd')
    shading.set(qn('w:fill'), color)
    shading.set(qn('w:val'), 'clear')
    cell._tc.get_or_add_tcPr().append(shading)

def add_bold_text(paragraph, text):
    run = paragraph.add_run(text)
    run.bold = True
    return run

def add_code_block(doc, code, language=""):
    if language:
        p = doc.add_paragraph()
        run = p.add_run(f"[{language}]")
        run.bold = True
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(100, 100, 100)

    for line in code.strip().split('\n'):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = Pt(14)
        run = p.add_run(line)
        run.font.name = 'Consolas'
        run.font.size = Pt(9)
        pf = p.paragraph_format
        pf.left_indent = Cm(1)

# ============ TITLE ============
title = doc.add_heading('Perbandingan REST API dan SOAP', level=0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER

subtitle = doc.add_paragraph()
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = subtitle.add_run('Studi Kasus: Sistem Informasi Data Mahasiswa')
run.font.size = Pt(12)
run.font.color.rgb = RGBColor(100, 100, 100)

doc.add_paragraph()

# ============ 1. PENGERTIAN ============
doc.add_heading('1. Pengertian', level=1)

doc.add_heading('REST API', level=2)
doc.add_paragraph(
    'REST (Representational State Transfer) adalah arsitektur web service yang menggunakan '
    'protokol HTTP/HTTPS untuk berkomunikasi. Data ditransfer dalam format JSON atau XML. '
    'REST bersifat stateless (tidak menyimpan status sesi di server) dan menggunakan '
    'metode HTTP seperti GET, POST, PUT, DELETE untuk operasi CRUD.'
)

doc.add_heading('SOAP', level=2)
doc.add_paragraph(
    'SOAP (Simple Object Access Protocol) adalah protokol berbasis XML untuk pertukaran '
    'informasi dalam implementasi web service. SOAP menggunakan format XML secara eksklusif, '
    'bisa berjalan di atas HTTP, SMTP, atau TCP, dan mendukung WS-Security untuk keamanan '
    'tingkat enterprise.'
)

# ============ 2. PERBEDAAN ============
doc.add_heading('2. Perbedaan REST API dan SOAP', level=1)

table = doc.add_table(rows=9, cols=3)
table.style = 'Table Grid'
table.alignment = WD_TABLE_ALIGNMENT.CENTER

headers = ['Aspek', 'REST API', 'SOAP']
perbedaan = [
    ['Protocol', 'HTTP/HTTPS', 'HTTP, SMTP, TCP, JMS'],
    ['Format Data', 'JSON, XML, HTML, Plain Text', 'XML saja'],
    ['Arsitektur', 'Stateless (tanpa status)', 'Bisa stateful & stateless'],
    ['Keamanan', 'HTTPS, OAuth, JWT', 'WS-Security (built-in)'],
    ['Performance', 'Ringan, cepat', 'Lebih berat karena XML overhead'],
    ['Deskripsi Service', 'OpenAPI/Swagger', 'WSDL (Web Services Description Language)'],
    ['Error Handling', 'HTTP Status Code (200, 404, 500)', 'Fault Message dalam SOAP Envelope'],
    ['Kasus Penggunaan', 'Web apps, mobile apps, public API', 'Enterprise, perbankan, sistem legacy'],
]

for i, h in enumerate(headers):
    cell = table.rows[0].cells[i]
    cell.text = h
    for paragraph in cell.paragraphs:
        for run in paragraph.runs:
            run.bold = True
            run.font.color.rgb = RGBColor(255, 255, 255)
    set_cell_shading(cell, '2E86AB')

for i, row_data in enumerate(perbedaan):
    for j, text in enumerate(row_data):
        cell = table.rows[i+1].cells[j]
        cell.text = text
        if j == 0:
            for paragraph in cell.paragraphs:
                for run in paragraph.runs:
                    run.bold = True
        if i % 2 == 0:
            set_cell_shading(cell, 'EDF2F4')

doc.add_paragraph()

# ============ 3. KELEBIHAN DAN KEKURANGAN ============
doc.add_heading('3. Kelebihan dan Kekurangan', level=1)

doc.add_heading('REST API', level=2)
table2 = doc.add_table(rows=1, cols=2)
table2.style = 'Table Grid'
hdr = table2.rows[0].cells
hdr[0].text = 'Kelebihan'
hdr[1].text = 'Kekurangan'
for cell in hdr:
    for p in cell.paragraphs:
        for r in p.runs:
            r.bold = True
            r.font.color.rgb = RGBColor(255, 255, 255)
    set_cell_shading(cell, '28A745')

row = table2.add_row()
row.cells[0].text = (
    '- Simpel dan mudah dipahami\n'
    '- Ringan (JSON lebih kecil dari XML)\n'
    '- Cacheable (bisa di-cache oleh browser)\n'
    '- Stateless = scalable\n'
    '- Banyak dukungan tools & framework\n'
    '- Swagger UI untuk dokumentasi interaktif'
)
row.cells[1].text = (
    '- Tidak ada standar baku untuk error handling\n'
    '- Keamanan tergantung implementasi (HTTPS, OAuth)\n'
    '- Tidak cocok untuk transaksi kompleks\n'
    '- Tidak built-in support untuk ACID transactions\n'
    '- Retry & idempotency harus diatur manual'
)

doc.add_paragraph()

doc.add_heading('SOAP', level=2)
table3 = doc.add_table(rows=1, cols=2)
table3.style = 'Table Grid'
hdr = table3.rows[0].cells
hdr[0].text = 'Kelebihan'
hdr[1].text = 'Kekurangan'
for cell in hdr:
    for p in cell.paragraphs:
        for r in p.runs:
            r.bold = True
            r.font.color.rgb = RGBColor(255, 255, 255)
    set_cell_shading(cell, 'DC3545')

row = table3.add_row()
row.cells[0].text = (
    '- WS-Security built-in (enkripsi, autentikasi)\n'
    '- Standar baku (WSDL, schema validation)\n'
    '- ACID transaction support\n'
    '- Reliable messaging (WS-ReliableMessaging)\n'
    '- Cocok untuk sistem enterprise & perbankan\n'
    '- WSDL sebagai kontrak layanan yang jelas'
)
row.cells[1].text = (
    '- XML overhead = lebih lambat & besar\n'
    '- Lebih kompleks untuk dipelajari\n'
    '- Kurang fleksibel (hanya XML)\n'
    '- Boilerplate code lebih banyak\n'
    '- Tidak se-cacheable REST\n'
    '- Kurang populer untuk aplikasi modern'
)

doc.add_paragraph()

# ============ 4. CONTOH IMPLEMENTASI ============
doc.add_heading('4. Contoh Implementasi (Studi Kasus: Data Mahasiswa)', level=1)

doc.add_paragraph(
    'Berikut implementasi CRUD (Create, Read, Update, Delete) untuk data mahasiswa '
    'menggunakan REST API dan SOAP dengan bahasa Python.'
)

# --- REST API ---
doc.add_heading('4.1 REST API dengan Flask', level=2)
doc.add_paragraph(
    'REST API menggunakan Flask sebagai framework. Endpoint tersedia di /api/mahasiswa '
    'dan mendukung operasi GET, POST, PUT, DELETE.'
)

rest_code = '''
from flask import Flask, jsonify, request

app = Flask(__name__)

# Data dummy
mahasiswa = [
    {"nim": "10221001", "nama": "Andi Pratama", "jurusan": "Informatika", "semester": 4},
    {"nim": "10221002", "nama": "Siti Rahmawati", "jurusan": "Sistem Informasi", "semester": 3},
]

# GET - Ambil semua data mahasiswa
@app.route('/api/mahasiswa', methods=['GET'])
def get_all():
    return jsonify({"data": mahasiswa, "total": len(mahasiswa)})

# GET - Ambil data mahasiswa berdasarkan NIM
@app.route('/api/mahasiswa/<nim>', methods=['GET'])
def get_by_nim(nim):
    mhs = next((m for m in mahasiswa if m["nim"] == nim), None)
    if mhs:
        return jsonify(mhs)
    return jsonify({"error": "Mahasiswa tidak ditemukan"}), 404

# POST - Tambah data mahasiswa
@app.route('/api/mahasiswa', methods=['POST'])
def create():
    data = request.get_json()
    mahasiswa.append(data)
    return jsonify({"message": "Berhasil ditambahkan", "data": data}), 201

# PUT - Update data mahasiswa
@app.route('/api/mahasiswa/<nim>', methods=['PUT'])
def update(nim):
    data = request.get_json()
    for mhs in mahasiswa:
        if mhs["nim"] == nim:
            mhs.update(data)
            return jsonify({"message": "Berhasil diupdate", "data": mhs})
    return jsonify({"error": "Mahasiswa tidak ditemukan"}), 404

# DELETE - Hapus data mahasiswa
@app.route('/api/mahasiswa/<nim>', methods=['DELETE'])
def delete(nim):
    global mahasiswa
    mahasiswa = [m for m in mahasiswa if m["nim"] != nim]
    return jsonify({"message": "Berhasil dihapus"})

if __name__ == '__main__':
    app.run(debug=True)
'''
add_code_block(doc, rest_code, "Python (Flask)")

doc.add_paragraph()

doc.add_heading('Cara Akses REST API:', level=3)
rest_access = '''
GET    http://localhost:5000/api/mahasiswa          -- Ambil semua data
GET    http://localhost:5000/api/mahasiswa/10221001  -- Ambil by NIM
POST   http://localhost:5000/api/mahasiswa           -- Tambah data (body: JSON)
PUT    http://localhost:5000/api/mahasiswa/10221001  -- Update data (body: JSON)
DELETE http://localhost:5000/api/mahasiswa/10221001  -- Hapus data
'''
add_code_block(doc, rest_access, "HTTP Methods")

doc.add_paragraph()

doc.add_heading('Tampilan REST API (Swagger UI)', level=3)
doc.add_paragraph(
    'Swagger UI adalah tool dokumentasi interaktif untuk REST API. '
    'Dengan Flask-RESTX atau FastAPI, Swagger UI otomatis ter-generate. '
    'Berikut contoh konfigurasi FastAPI yang menghasilkan Swagger UI:'
)

fastapi_code = '''
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="API Mahasiswa", version="1.0")

class Mahasiswa(BaseModel):
    nim: str
    nama: str
    jurusan: str
    semester: int

db = [
    {"nim": "10221001", "nama": "Andi Pratama",
     "jurusan": "Informatika", "semester": 4},
]

@app.get("/api/mahasiswa")
def get_all():
    return {"data": db}

@app.get("/api/mahasiswa/{nim}")
def get_by_nim(nim: str):
    for m in db:
        if m["nim"] == nim:
            return m
    return {"error": "Tidak ditemukan"}

@app.post("/api/mahasiswa", status_code=201)
def create(mhs: Mahasiswa):
    db.append(mhs.dict())
    return {"message": "Berhasil ditambahkan"}

@app.put("/api/mahasiswa/{nim}")
def update(nim: str, mhs: Mahasiswa):
    for i, m in enumerate(db):
        if m["nim"] == nim:
            db[i] = mhs.dict()
            return {"message": "Berhasil diupdate"}
    return {"error": "Tidak ditemukan"}

@app.delete("/api/mahasiswa/{nim}")
def delete(nim: str):
    global db
    db = [m for m in db if m["nim"] != nim]
    return {"message": "Berhasil dihapus"}

# Swagger UI otomatis tersedia di: http://localhost:8000/docs
# ReDoc tersedia di: http://localhost:8000/redoc
'''
add_code_block(doc, fastapi_code, "Python (FastAPI) - Auto Swagger UI")

doc.add_paragraph()
doc.add_paragraph(
    'Setelah menjalankan FastAPI, buka browser dan akses http://localhost:8000/docs '
    'untuk melihat Swagger UI. Di sana bisa langsung testing API (try it out) tanpa '
    'perlu Postman atau tool tambahan. Ini adalah keunggulan utama REST API dalam '
    'hal dokumentasi dan testing.'
)

# --- SOAP ---
doc.add_heading('4.2 SOAP dengan Spyne', level=2)
doc.add_paragraph(
    'SOAP menggunakan Spyne sebagai framework untuk membuat web service. '
    'Spyne otomatis menghasilkan WSDL (Web Services Description Language) '
    'yang berfungsi sama seperti Swagger UI untuk REST, yaitu mendeskripsikan '
    'seluruh operasi yang tersedia pada web service.'
)

soap_code = '''
from spyne import Application, Service, Unicode, Integer, \
    Array, ComplexModel
from spyne.protocol.soap import Soap11
from spyne.server.wsgi import WsgiApplication
from wsgiref.simple_server import make_server

# Definisi data model
class Mahasiswa(ComplexModel):
    nim = Unicode
    nama = Unicode
    jurusan = Unicode
    semester = Integer

# Data dummy
db = [
    Mahasiswa(nim="10221001", nama="Andi Pratama",
              jurusan="Informatika", semester=4),
    Mahasiswa(nim="10221002", nama="Siti Rahmawati",
              jurusan="Sistem Informasi", semester=3),
]

class MahasiswaService(Service):
    # GET ALL
    @staticmethod
    def get_all():
        return db

    # GET BY NIM
    @staticmethod
    def get_by_nim(nim):
        for m in db:
            if m.nim == nim:
                return [m]
        return []

    # CREATE
    @staticmethod
    def create(nim, nama, jurusan, semester):
        new = Mahasiswa(nim=nim, nama=nama,
                        jurusan=jurusan, semester=semester)
        db.append(new)
        return f"Mahasiswa {nama} berhasil ditambahkan"

    # UPDATE
    @staticmethod
    def update(nim, nama, jurusan, semester):
        for m in db:
            if m.nim == nim:
                m.nama = nama
                m.jurusan = jurusan
                m.semester = semester
                return f"Mahasiswa {nim} berhasil diupdate"
        return "Mahasiswa tidak ditemukan"

    # DELETE
    @staticmethod
    def delete(nim):
        global db
        db = [m for m in db if m.nim != nim]
        return f"Mahasiswa {nim} berhasil dihapus"

# Buat aplikasi SOAP
application = Application(
    [MahasiswaService],
    tns='mahasiswa.soap',
    in_protocol=Soap11(validator='lxml'),
    out_protocol=Soap11()
)

wsgi_app = WsgiApplication(application)

if __name__ == '__main__':
    server = make_server('0.0.0.0', 8000, wsgi_app)
    print("SOAP Server berjalan di http://localhost:8000")
    print("WSDL tersedia di http://localhost:8000?wsdl")
    server.serve_forever()
'''
add_code_block(doc, soap_code, "Python (Spyne) - Auto WSDL")

doc.add_paragraph()

doc.add_heading('Cara Akses SOAP:', level=3)
soap_access = '''
1. Jalankan server: python soap_server.py
2. Buka browser: http://localhost:8000?wsdl
3. WSDL otomatis ter-generate dan bisa dilihat strukturnya
4. Gunakan client untuk memanggil operasi:

   get_all()        -> Ambil semua data mahasiswa
   get_by_nim(nim)  -> Ambil data berdasarkan NIM
   create(...)      -> Tambah data baru
   update(...)      -> Update data
   delete(nim)      -> Hapus data
'''
add_code_block(doc, soap_access, "Akses SOAP")

doc.add_paragraph()

doc.add_heading('SOAP Request/Response Contoh', level=3)
doc.add_paragraph('Berikut contoh SOAP Request untuk mengambil data mahasiswa:')

soap_request = '''
<?xml version="1.0" encoding="UTF-8"?>
<soap:Envelope
    xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/"
    xmlns:mhs="mahasiswa.soap">
  <soap:Body>
    <mhs:get_by_nim>
      <mhs:nim>10221001</mhs:nim>
    </mhs:get_by_nim>
  </soap:Body>
</soap:Envelope>
'''
add_code_block(doc, soap_request, "SOAP Request (XML)")

doc.add_paragraph()

soap_response = '''
<?xml version="1.0" encoding="UTF-8"?>
<soap:Envelope
    xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/"
    xmlns:mhs="mahasiswa.soap">
  <soap:Body>
    <mhs:get_by_nimResponse>
      <mhs:Mahasiswa>
        <mhs:nim>10221001</mhs:nim>
        <mhs:nama>Andi Pratama</mhs:nim>
        <mhs:jurusan>Informatika</mhs:jurusan>
        <mhs:semester>4</mhs:semester>
      </mhs:Mahasiswa>
    </mhs:get_by_nimResponse>
  </soap:Body>
</soap:Envelope>
'''
add_code_block(doc, soap_response, "SOAP Response (XML)")

doc.add_paragraph()

# ============ 5. SWAGGER VS WSDL ============
doc.add_heading('5. Swagger UI vs WSDL', level=1)

doc.add_paragraph(
    'Swagger UI (untuk REST) dan WSDL (untuk SOAP) memiliki peran yang sama, '
    'yaitu mendeskripsikan seluruh operasi yang tersedia pada sebuah web service. '
    'Berikut perbandingannya:'
)

table4 = doc.add_table(rows=7, cols=3)
table4.style = 'Table Grid'
table4.alignment = WD_TABLE_ALIGNMENT.CENTER

headers4 = ['Aspek', 'Swagger UI (REST)', 'WSDL (SOAP)']
wsdl_data = [
    ['Format', 'JSON/YAML (OpenAPI Spec)', 'XML (WSDL Schema)'],
    ['Akses', 'Browser: /docs atau /swagger-ui', 'Browser: /?wsdl'],
    ['Fungsi', 'Dokumentasi + Testing interaktif', 'Deskripsi service + Kontrak layanan'],
    ['Generate', 'Otomatis dari FastAPI/Flask-RestX', 'Otomatis dari Spyne/Sudsy/Zeep'],
    ['Testing', 'Try It Out langsung di browser', 'Gunakan SoapUI / Eclipse'],
    ['Client Code', 'Bisa generate dari spec', 'Bisa generate stub dari WSDL'],
]

for i, h in enumerate(headers4):
    cell = table4.rows[0].cells[i]
    cell.text = h
    for p in cell.paragraphs:
        for r in p.runs:
            r.bold = True
            r.font.color.rgb = RGBColor(255, 255, 255)
    set_cell_shading(cell, '6F42C1')

for i, row_data in enumerate(wsdl_data):
    for j, text in enumerate(row_data):
        cell = table4.rows[i+1].cells[j]
        cell.text = text
        if j == 0:
            for p in cell.paragraphs:
                for r in p.runs:
                    r.bold = True
        if i % 2 == 0:
            set_cell_shading(cell, 'F3E8FF')

doc.add_paragraph()

# ============ 6. KESIMPULAN ============
doc.add_heading('6. Kesimpulan', level=1)

doc.add_paragraph(
    'REST API lebih cocok untuk aplikasi modern, mobile apps, dan public API '
    'karena lebih simpel, ringan, dan mudah diintegrasikan. SOAP lebih cocok '
    'untuk sistem enterprise, perbankan, dan aplikasi yang membutuhkan keamanan '
    'serta transaksi yang kuat. Keduanya memiliki tools dokumentasi tersendiri: '
    'Swagger UI untuk REST dan WSDL untuk SOAP.'
)

# Save
output_path = r'D:\Kuliah\S5\DABD\SOAP\Perbandingan_REST_API_dan_SOAP.docx'
doc.save(output_path)
print(f"Dokumen berhasil disimpan di: {output_path}")
