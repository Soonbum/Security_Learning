"""10강 실습: 경로 조작(Path Traversal)

실행: python 10_path_traversal.py  (파이썬 3.9 이상)
임시 폴더를 만들어 실습하고, 끝나면 지웁니다. 다른 파일은 건드리지 않습니다.

  임시폴더/
    videos/cam1.txt           <- 보여 줘도 되는 파일
    videos-secret/plan.txt    <- 보여 주면 안 되는 파일
    config.txt                <- 보여 주면 안 되는 파일
"""
import tempfile
from pathlib import Path


def join_only(base, name):
    """취약 1: 폴더 이름 뒤에 그대로 이어 붙인다"""
    return Path(str(base) + "/" + name)


def remove_dots(base, name):
    """취약 2: ../ 를 지운다"""
    return Path(str(base) + "/" + name.replace("../", ""))


def check_prefix(base, name):
    """취약 3: 실제 경로를 구했지만, 글자의 앞부분만 비교한다"""
    path = (base / name).resolve()
    if not str(path).startswith(str(base)):
        raise PermissionError("폴더 밖")
    return path


def safe(base, name):
    """안전: 실제 경로를 구한 뒤, 정말 그 폴더 안인지 확인한다"""
    path = (base / name).resolve()
    if not path.is_relative_to(base):
        raise PermissionError("폴더 밖")
    return path


names = ["cam1.txt", "../config.txt", "....//config.txt", "../videos-secret/plan.txt"]

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp).resolve()
    base = root / "videos"
    base.mkdir()
    (root / "videos-secret").mkdir()
    (base / "cam1.txt").write_text("1번 카메라 영상", encoding="utf-8")
    (root / "videos-secret" / "plan.txt").write_text("[비밀] 경비 계획", encoding="utf-8")
    (root / "config.txt").write_text("[비밀] DB 비밀번호", encoding="utf-8")

    for func in (join_only, remove_dots, check_prefix, safe):
        print("=====", func.__doc__, "=====")
        for name in names:
            try:
                result = func(base, name).read_text(encoding="utf-8")
            except PermissionError as e:
                result = "거부: " + str(e)
            except OSError:
                result = "파일 없음"
            print("  %-28s -> %s" % (name, result))
        print()
