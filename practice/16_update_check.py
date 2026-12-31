"""16강 실습: 업데이트 파일이 진짜인지 어떻게 확인할까?

준비: pip install cryptography
실행: python 16_update_check.py
메모리 안에서만 동작하며 아무것도 설치하지 않습니다.
"""
import hashlib

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

maker_key = Ed25519PrivateKey.generate()       # 제작사의 개인키: 배포 서버가 아닌 곳에 보관한다
PUBLIC_KEY = maker_key.public_key()            # 공개키: 프로그램 안에 넣어 둔다
INSTALLED = 5                                  # 지금 설치된 버전


def publish(version, body, key):
    """배포 서버에 올릴 묶음을 만든다. 서명에는 버전도 함께 넣는다"""
    return {"version": version, "body": body, "hash": hashlib.sha256(body).hexdigest(),
            "sign": key.sign(b"%d|" % version + body)}


def check_hash(update):
    return hashlib.sha256(update["body"]).hexdigest() == update["hash"]


def check_sign(update):
    try:
        PUBLIC_KEY.verify(update["sign"], b"%d|" % update["version"] + update["body"])
        return True
    except InvalidSignature:
        return False


def check_all(update):
    return check_sign(update) and update["version"] > INSTALLED


attacker_key = Ed25519PrivateKey.generate()
normal = publish(6, b"new version", maker_key)
cases = {
    "정상 업데이트": normal,
    "전송 중 깨진 파일": dict(normal, body=b"new versiom"),
    "서버를 뚫고 파일과 해시를 함께 바꿈": publish(6, b"malware", attacker_key),
    "취약점이 있던 옛 버전을 다시 보냄": publish(3, b"old version", maker_key),
}
word = {True: "설치", False: "거부"}
for name, update in cases.items():
    print("[%s] 해시만: %s / 서명: %s / 서명+버전: %s" % (
        name, word[check_hash(update)], word[check_sign(update)], word[check_all(update)]))
