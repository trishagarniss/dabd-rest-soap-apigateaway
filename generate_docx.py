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
run = subtitle.add_run('Studi Kasus: ASGARD - Sistem Prediksi Risiko Dropout Siswa + API Gateway')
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
doc.add_heading('4. Contoh Implementasi (Studi Kasus: ASGARD)', level=1)

doc.add_paragraph(
    'ASGARD adalah sistem prediksi risiko dropout siswa (multi-tenant) yang '
    'diimplementasikan dengan 3 lapis: REST API (FastAPI), SOAP Service (Spyne), '
    'dan API Gateway yang menjadi single entry point. Total 42 operasi, dipetakan '
    '1:1 antara REST dan SOAP.'
)

arch_code = '''
Client ──► API Gateway :8000 ──┬──► REST :8002  (/api/v1/*)
                               └──► SOAP :8001  (/soap + /soap?wsdl)

| Layer    | Teknologi | Port | Docs              |
|----------|-----------|------|-------------------|
| Gateway  | FastAPI   | 8000 | /docs             |
| REST     | FastAPI   | 8002 | /docs (Swagger)   |
| SOAP     | Spyne     | 8001 | /?wsdl            |

Jalankan semua: python gateway_server.py
'''
add_code_block(doc, arch_code, "Arsitektur")

doc.add_paragraph()

# --- REST API ---
doc.add_heading('4.1 REST API dengan FastAPI', level=2)
doc.add_paragraph(
    'REST API dibuat dengan FastAPI di package asgard_rest/. Semua endpoint berada '
    'di prefix /api/v1. FastAPI otomatis menghasilkan Swagger UI yang bisa dipakai '
    'testing langsung di browser. Berikut contoh router (daftar siswa):'
)

rest_code = '''
# asgard_rest/routers/students.py
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from ..db import db_students, find_student, log_audit, next_id

router = APIRouter(prefix="/api/v1/students", tags=["Students"])

class StudentIn(BaseModel):
    nis: str
    nama: str
    kelas: str
    jenis_kelamin: str = "L"
    alamat: str
    is_active: bool = True

@router.post("", status_code=status.HTTP_201_CREATED, summary="Tambah siswa")
def create_student(body: StudentIn):
    if any(s["nis"] == body.nis for s in db_students.values()):
        raise HTTPException(status_code=409, detail="NIS sudah terdaftar")
    sid = next_id(db_students)
    db_students[sid] = {"id": sid, **body.model_dump()}
    log_audit("admin", "CREATE_STUDENT", body.nis)
    return {"message": "Siswa berhasil ditambahkan", "data": db_students[sid]}

@router.get("", summary="List siswa")
def list_students():
    return {"data": list(db_students.values()), "total": len(db_students)}
'''
add_code_block(doc, rest_code, "Python (FastAPI) - Auto Swagger UI")

doc.add_paragraph()

doc.add_heading('Cara Akses REST API (via Gateway):', level=3)
rest_access = '''
1. Jalankan semua server:        python gateway_server.py
2. Login untuk ambil token:
   POST http://localhost:8000/api/v1/auth/login
   body: {"email": "trisha@asgard.com", "password": "password123"}
3. Gunakan token di header:      Authorization: Bearer fake-jwt.1.SUPERADMIN
4. Contoh:
   GET  http://localhost:8000/api/v1/students        -> list siswa
   POST http://localhost:8000/api/v1/students        -> tambah siswa
   GET  http://localhost:8000/api/v1/predictions/student/1
5. Swagger UI: http://localhost:8002/docs (langsung ke REST)
'''
add_code_block(doc, rest_access, "HTTP Methods")

doc.add_paragraph()

# --- SOAP ---
doc.add_heading('4.2 SOAP dengan Spyne', level=2)
doc.add_paragraph(
    'SOAP dibuat dengan Spyne di package asgard_soap/. Spyne otomatis menghasilkan '
    'WSDL (Web Services Description Language) yang mendeskripsikan seluruh operasi. '
    'Melalui gateway, WSDL bisa diakses di /soap?wsdl.'
)

soap_code = '''
# asgard_soap/services/students.py
from spyne import Array, Service, rpc
from spyne.model.primitive import Boolean, Integer, Unicode

from ..db import db_students, log_audit, next_id
from ..models import StudentModel

class StudentService(Service):
    @rpc(Unicode, Unicode, Unicode, Unicode, Unicode, Boolean(default=True), _returns=Unicode)
    def create_student(self, nis, nama, kelas, jenis_kelamin, alamat, is_active=True):
        if any(s["nis"] == nis for s in db_students.values()):
            return "NIS sudah terdaftar"
        sid = next_id(db_students)
        db_students[sid] = {"id": sid, "nis": nis, "nama": nama, "kelas": kelas,
                            "jenis_kelamin": jenis_kelamin, "alamat": alamat, "is_active": is_active}
        log_audit("admin", "CREATE_STUDENT", nis)
        return f"Siswa berhasil ditambahkan (id={sid})"

    @rpc(_returns=Array(StudentModel))
    def get_all_students(self):
        return [StudentModel(**s) for s in db_students.values()]
'''
add_code_block(doc, soap_code, "Python (Spyne) - Auto WSDL")

doc.add_paragraph()

doc.add_heading('Cara Akses SOAP (via Gateway):', level=3)
soap_access = '''
1. Jalankan semua server:    python gateway_server.py
2. Buka WSDL di browser:     http://localhost:8000/soap?wsdl
3. Panggil operasi dengan request XML ber-namespace asgard.soap:
   POST http://localhost:8000/soap
   content-type: text/xml

   Operasi tersedia: Auth (2), Tenant (6), User (9), Student (5),
   Academic (4), Attendance (4), SocioEconomic (4), Model (4),
   Prediction (3), Audit (1) -> total 42.
'''
add_code_block(doc, soap_access, "Akses SOAP")

doc.add_paragraph()

doc.add_heading('SOAP Request/Response Contoh', level=3)
doc.add_paragraph('Berikut contoh SOAP Request untuk mengambil data siswa:')

soap_request = '''
<?xml version="1.0" encoding="UTF-8"?>
<soap:Envelope
    xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/"
    xmlns:asg="asgard.soap">
  <soap:Body>
    <asg:get_all_students/>
  </soap:Body>
</soap:Envelope>
'''
add_code_block(doc, soap_request, "SOAP Request (XML)")

doc.add_paragraph()

soap_response = '''
<?xml version="1.0" encoding="UTF-8"?>
<soap:Envelope
    xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/"
    xmlns:asg="asgard.soap">
  <soap:Body>
    <asg:get_all_studentsResponse>
      <asg:StudentModel>
        <asg:id>1</asg:id>
        <asg:nis>21001</asg:nis>
        <asg:nama>Andi Pratama</asg:nama>
        <asg:kelas>XI IPA 1</asg:kelas>
        <asg:jenis_kelamin>L</asg:jenis_kelamin>
        <asg:alamat>Jl. Melati No.3</asg:alamat>
        <asg:is_active>true</asg:is_active>
      </asg:StudentModel>
    </asg:get_all_studentsResponse>
  </soap:Body>
</soap:Envelope>
'''
add_code_block(doc, soap_response, "SOAP Response (XML)")

doc.add_paragraph()

# --- API Gateway ---
doc.add_heading('4.3 API Gateway', level=2)
doc.add_paragraph(
    'API Gateway adalah single entry point yang duduk di depan REST dan SOAP backend. '
    'Semua request masuk melalui gateway (port 8000) yang lalu mem-forward ke backend '
    'yang sesuai. Keuntungan: auth & RBAC terpusat, rate limiting, logging, CORS, '
    'dan mudah diperluas tanpa menyentuh kode backend.'
)

gw_features = '''
| Fitur           | Keterangan                                             |
|-----------------|--------------------------------------------------------|
| Centralized auth| /api/v1 selain /auth wajib Bearer fake-jwt.{id}.{role} |
| RBAC            | /tenants & /models hanya SUPERADMIN (selain itu 403)   |
| Rate limiting   | 60 req/menit/IP umum; 20 req/menit/IP untuk /auth      |
| CORS            | allow all origin                                       |
| Logging         | ip, method, path, status, durasi (GET /gateway/logs)   |
| Health check    | GET /health -> status gateway + REST + SOAP            |
| Reverse proxy   | httpx forward, header hop-by-hop dibuang               |
'''
add_code_block(doc, gw_features, "Fitur API Gateway")

doc.add_paragraph()
doc.add_paragraph(
    'Contoh routing di gateway: request GET /api/v1/students diteruskan ke REST '
    'backend (port 8002) as-is; request ke /soap (GET ?wsdl atau POST XML) diteruskan '
    'ke SOAP backend (port 8001). Backend sendiri hanya melayani internal, client '
    'hanya mengenal satu pintu: gateway.'
)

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
    ['Akses', 'Browser: http://localhost:8002/docs', 'Browser: http://localhost:8000/soap?wsdl'],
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
    'Swagger UI untuk REST dan WSDL untuk SOAP. Pada project ini, keduanya '
    'disatukan di balik API Gateway sehingga client hanya berinteraksi dengan '
    'satu titik masuk, sementara autentikasi, rate limiting, logging, dan routing '
    'dikelola terpusat di gateway.'
)

# Save
output_path = r'D:\Kuliah\S5\DABD\SOAP\Perbandingan_REST_API_dan_SOAP.docx'
doc.save(output_path)
print(f"Dokumen berhasil disimpan di: {output_path}")
