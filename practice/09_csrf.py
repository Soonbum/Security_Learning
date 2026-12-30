"""9강 실습: CSRF(Cross-Site Request Forgery)

실행: python 09_csrf.py  (끝낼 때는 Ctrl+C)
내 PC 안에서만 접속되는 연습용 사이트 두 개를 띄웁니다.

  1. 관제 서버      http://127.0.0.1:8001  <- 먼저 열어서 로그인
  2. 공격자 사이트  http://localhost:8002  <- 같은 브라우저의 새 탭에서 열기

브라우저는 127.0.0.1과 localhost를 서로 다른 사이트로 취급합니다.
"""
import secrets
import threading
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

camera_on = True
sessions = {}          # 세션 번호 -> CSRF 토큰


class Base(BaseHTTPRequestHandler):
    def page(self, body, status=200, cookie=None):
        html = ("<!DOCTYPE html><html lang='ko'><meta charset='utf-8'><title>9강 실습</title>"
                "<style>body{font-family:sans-serif;max-width:640px;margin:32px auto;padding:0 16px;"
                "line-height:1.8}button{font:inherit;padding:8px 14px}</style>" + body)
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        if cookie:
            self.send_header("Set-Cookie", cookie)
        self.end_headers()
        self.wfile.write(html.encode())

    def log_message(self, *args):
        pass


class Control(Base):
    """관제 서버"""

    def session(self):
        cookie = SimpleCookie(self.headers.get("Cookie", ""))
        sid = cookie["sid"].value if "sid" in cookie else None
        return sid if sid in sessions else None

    def do_GET(self):
        global camera_on
        sid = self.session()
        if self.path == "/login":
            sid = secrets.token_urlsafe(32)
            sessions[sid] = secrets.token_urlsafe(32)
            return self.page("<p>관리자로 로그인했습니다. <a href='/'>관제 화면으로</a></p>",
                             cookie="sid=" + sid + "; HttpOnly; SameSite=Lax; Path=/")
        if self.path == "/on":
            camera_on = True
            return self.page("<p>카메라를 켰습니다. <a href='/'>관제 화면으로</a></p>")
        if self.path == "/camera/off":           # 취약: 상태를 바꾸는 일을 GET으로 처리한다
            if not sid:
                return self.page("<h1>거부: 로그인 정보가 없습니다</h1>", 401)
            camera_on = False
            return self.page("<h1>카메라가 꺼졌습니다!</h1><p>링크를 눌렀을 뿐인데 관리자 권한으로 실행되었습니다."
                             "</p><p><a href='/'>관제 화면으로</a></p>")
        if self.path != "/":
            return self.page("<p>없는 주소입니다</p>", 404)
        if not sid:
            return self.page("<h1>관제 서버</h1><p><a href='/login'>관리자로 로그인</a></p>")
        self.page("<h1>관제 서버</h1><p id='state'>카메라: <b>" + ("켜짐" if camera_on else "꺼짐") + "</b></p>"
                  "<form method='post' action='/safe/off'>"
                  "<input type='hidden' name='token' value='" + sessions[sid] + "'>"
                  "<button>카메라 끄기 (안전한 방식)</button></form><p><a href='/on'>카메라 다시 켜기</a></p>")

    def do_POST(self):
        global camera_on
        size = int(self.headers.get("Content-Length") or 0)
        form = parse_qs(self.rfile.read(size).decode())
        if self.path != "/safe/off":
            return self.page("<p>없는 주소입니다</p>", 404)
        sid = self.session()
        if not sid:                              # 첫 번째 겹: SameSite 쿠키
            return self.page("<h1>거부: 로그인 정보가 없습니다</h1>"
                             "<p>다른 사이트에서 온 POST라서 브라우저가 쿠키를 붙이지 않았습니다.</p>", 401)
        token = form.get("token", [""])[0]
        if not secrets.compare_digest(token.encode(), sessions[sid].encode()):   # 두 번째 겹: CSRF 토큰
            return self.page("<h1>거부: CSRF 토큰이 맞지 않습니다</h1>", 403)
        camera_on = False
        self.page("<p>카메라를 껐습니다. <a href='/'>관제 화면으로</a></p>")


class Attacker(Base):
    """공격자 사이트"""

    def do_GET(self):
        self.page("<h1>경품에 당첨되셨습니다!</h1>"
                  "<p><a id='get' href='http://127.0.0.1:8001/camera/off'>경품 받기</a> (GET 공격)</p>"
                  "<form method='post' action='http://127.0.0.1:8001/safe/off'>"
                  "<button id='post'>경품 받기</button> (POST 공격)</form>")


if __name__ == "__main__":
    for port, handler in ((8001, Control), (8002, Attacker)):
        server = ThreadingHTTPServer(("127.0.0.1", port), handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
    print("관제 서버     : http://127.0.0.1:8001")
    print("공격자 사이트 : http://localhost:8002")
    print("끝내려면 Ctrl+C를 누르세요")
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        pass
