"""16강 실습: 명령 인젝션

실행: python 16_command_injection.py  (윈도우, 맥, 리눅스 공통)
글자를 출력하는 무해한 명령만 씁니다.
"""
import ipaddress
import subprocess
import sys

PRINT = "import sys; print('확인할 카메라:', sys.argv[1])"


def check_bad(address):
    """취약: 명령을 한 줄의 글자로 이어 붙여 셸에 넘긴다"""
    result = subprocess.run("echo CAMERA " + address, shell=True, capture_output=True, text=True)
    return result.stdout.split("\n")


def check_good(address):
    """안전: 주소가 맞는지 확인하고, 명령과 값을 따로 넘긴다"""
    ipaddress.ip_address(address)                      # IP 주소가 아니면 ValueError
    result = subprocess.run([sys.executable, "-X", "utf8", "-c", PRINT, address],
                            capture_output=True, encoding="utf-8")
    return result.stdout.split("\n")


for text in ("192.0.2.10", "192.0.2.10 && echo ATTACKER-COMMAND"):
    print("입력:", text)
    print("  취약:", [line.strip() for line in check_bad(text) if line.strip()])
    try:
        print("  안전:", [line.strip() for line in check_good(text) if line.strip()])
    except ValueError:
        print("  안전: 거부 (IP 주소가 아님)")
