"""12강 실습: 중간에서 엿보면 무엇이 보일까? (HTTP와 HTTPS 비교)

준비: pip install cryptography
실행: python 12_sniffing.py
내 PC 안에서 서버, 중계기, 접속 프로그램을 모두 띄웁니다. 다른 통신은 엿보지 않습니다.

  접속 프로그램 ──> 중계기(지나가는 내용을 기록) ──> 서버
"""
import datetime
import http.client
import os
import re
import socket
import ssl
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID

HOST = "cctv.example.com"          # 연습용 이름. 실제로는 내 PC(127.0.0.1)에 접속한다


def make_cert(folder):
    """연습용 인증서를 그때그때 새로 만든다"""
    key = ec.generate_private_key(ec.SECP256R1())
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, HOST)])
    now = datetime.datetime.now(datetime.timezone.utc)
    cert = (x509.CertificateBuilder().subject_name(name).issuer_name(name)
            .public_key(key.public_key()).serial_number(x509.random_serial_number())
            .not_valid_before(now - datetime.timedelta(days=1))
            .not_valid_after(now + datetime.timedelta(days=1))
            .add_extension(x509.SubjectAlternativeName([x509.DNSName(HOST)]), False)
            .add_extension(x509.BasicConstraints(ca=True, path_length=None), True)
            .sign(key, hashes.SHA256()))
    cert_file, key_file = os.path.join(folder, "cert.pem"), os.path.join(folder, "key.pem")
    with open(cert_file, "wb") as f:
        f.write(cert.public_bytes(serialization.Encoding.PEM))
    with open(key_file, "wb") as f:
        f.write(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                  serialization.NoEncryption()))
    return cert_file, key_file


class Server(BaseHTTPRequestHandler):
    def do_POST(self):
        self.rfile.read(int(self.headers["Content-Length"]))
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"login ok")

    def log_message(self, *args):
        pass


def start_server(tls=None):
    server = HTTPServer(("127.0.0.1", 0), Server)
    if tls:
        server.socket = tls.wrap_socket(server.socket, server_side=True)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server.server_address[1]


def start_relay(target, seen):
    """지나가는 내용을 seen에 적으면서 그대로 전달한다"""
    listener = socket.create_server(("127.0.0.1", 0))

    def pump(src, dst, record):
        try:
            while data := src.recv(65536):
                if record:
                    seen.extend(data)
                dst.sendall(data)
            dst.shutdown(socket.SHUT_WR)
        except OSError:
            pass

    def run():
        client, _ = listener.accept()
        server = socket.create_connection(("127.0.0.1", target))
        threading.Thread(target=pump, args=(client, server, True), daemon=True).start()
        pump(server, client, False)

    threading.Thread(target=run, daemon=True).start()
    return listener.getsockname()[1]


def login(port, tls=None):
    sock = socket.create_connection(("127.0.0.1", port))
    if tls:
        sock = tls.wrap_socket(sock, server_hostname=HOST)
    conn = http.client.HTTPConnection(HOST)
    conn.sock = sock
    conn.request("POST", "/login", "id=admin&pw=hello1234",
                 {"Content-Type": "application/x-www-form-urlencoded"})
    answer = conn.getresponse().read().decode()
    conn.close()
    return answer


def report(title, seen):
    print("=====", title, "=====")
    print("  엿본 내용 일부:", re.sub(rb"[^\x20-\x7e]", b".", bytes(seen))[-70:].decode())
    for label, word in (("비밀번호", b"hello1234"), ("접속 경로", b"/login"), ("도메인 이름", HOST.encode())):
        print("  %s 보임: %s" % (label, "예" if word in seen else "아니오"))
    print()


if __name__ == "__main__":
    seen = bytearray()
    login(start_relay(start_server(), seen))
    report("HTTP", seen)

    with tempfile.TemporaryDirectory() as folder:
        cert_file, key_file = make_cert(folder)
        server_tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        server_tls.load_cert_chain(cert_file, key_file)
        client_tls = ssl.create_default_context(cafile=cert_file)      # 인증서를 제대로 검증한다
        seen = bytearray()
        login(start_relay(start_server(server_tls), seen), client_tls)
        report("HTTPS", seen)
