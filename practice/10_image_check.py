"""10강 문제 풀이 실습: 사진 검사는 어디까지 막아 줄까?

준비: pip install pillow
실행: python 10_image_check.py
메모리 안에서만 동작합니다. 숨긴 내용은 실행되지 않는 단순한 글자입니다.
"""
import io

from PIL import Image

HIDDEN = b"<% HIDDEN-CODE %>"


def make_jpeg():
    out = io.BytesIO()
    Image.new("RGB", (64, 64), "steelblue").save(out, "JPEG")
    return out.getvalue()


def header_ok(data):
    """앞부분이 JPEG 표시(FF D8 FF)로 시작하는가"""
    return data.startswith(b"\xff\xd8\xff")


def decode_ok(data):
    """실제로 사진으로 열리는가"""
    try:
        Image.open(io.BytesIO(data)).load()
        return True
    except Exception:
        return False


def remake(data):
    """사진으로 연 뒤, 화면의 점만 가지고 새 파일을 만든다"""
    source = Image.open(io.BytesIO(data)).convert("RGB")
    clean = Image.new("RGB", source.size)
    clean.paste(source)
    out = io.BytesIO()
    clean.save(out, "JPEG")
    return out.getvalue()


photo = make_jpeg()
files = {
    "진짜 사진": photo,
    "이름만 바꾼 코드": HIDDEN,
    "앞부분만 흉내 낸 코드": b"\xff\xd8\xff" + HIDDEN,
    "진짜 사진 뒤에 코드를 붙임": photo + HIDDEN,
}
word = {True: "통과", False: "거부"}

for name, data in files.items():
    print("[" + name + "]")
    print("  헤더 확인:", word[header_ok(data)], "/ 디코딩:", word[decode_ok(data)])
    if decode_ok(data):
        print("  숨은 코드: 원본", HIDDEN in data, "-> 다시 만든 뒤", HIDDEN in remake(data))
