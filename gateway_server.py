import subprocess
import sys

import uvicorn

REST_PORT = 8002
SOAP_PORT = 8001
GATEWAY_PORT = 8000


def main():
    print("=" * 60)
    print("ASGARD API GATEWAY")
    print("=" * 60)
    print(f"Gateway : http://localhost:{GATEWAY_PORT}  (docs: /docs)")
    print(f"-> REST : http://localhost:{REST_PORT}/api/v1/  (docs: /docs)")
    print(f"-> SOAP : http://localhost:{SOAP_PORT}/  (wsdl: /?wsdl)")
    print("=" * 60)

    procs = [
        subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "asgard_rest:app",
             "--host", "0.0.0.0", "--port", str(REST_PORT)],
        ),
        subprocess.Popen(
            [sys.executable, "-m", "asgard_soap"],
        ),
    ]
    try:
        uvicorn.run("gateway:app", host="0.0.0.0", port=GATEWAY_PORT, log_level="info")
    finally:
        print("\nMenghentikan backend...")
        for p in procs:
            p.terminate()
        for p in procs:
            try:
                p.wait(timeout=10)
            except subprocess.TimeoutExpired:
                p.kill()


if __name__ == "__main__":
    main()