from wsgiref.simple_server import make_server

from . import wsgi_app

if __name__ == "__main__":
    server = make_server("0.0.0.0", 8001, wsgi_app)
    print("=" * 52)
    print("ASGARD SOAP SERVER BERJALAN")
    print("=" * 52)
    print("URL Service: http://localhost:8001/")
    print("WSDL       : http://localhost:8001/?wsdl")
    print("=" * 52)
    print("42 operasi SOAP tersedia (padanan REST /api/v1):")
    print("  Auth 2 | Tenant 6 | User 9 | Student 5 | Academic 4")
    print("  Attendance 4 | SocioEconomic 4 | Model 4 | Prediction 3 | Audit 1")
    print("  Detail operasi ada di WSDL: http://localhost:8001/?wsdl")
    print("=" * 52)
    server.serve_forever()