"""17강 실습: 같은 취약점도 권한에 따라 피해가 달라진다

실행: sudo python3 17_least_privilege.py  (리눅스 또는 윈도우의 WSL)
임시 폴더에서 실습하고 끝나면 지웁니다. 시스템 파일은 읽을 수 있는지만 확인하고 내용은 출력하지 않습니다.
"""
import os
import subprocess
import sys
import tempfile

LIMITED = "nobody"        # 권한이 거의 없는 계정

if not hasattr(os, "geteuid") or os.geteuid() != 0:
    sys.exit("리눅스에서 sudo로 실행해 주세요")


def can_read(path, user):
    """그 계정으로 파일을 열 수 있는가"""
    return subprocess.run(["head", "-c", "1", path], user=user, group="nogroup" if user == LIMITED else None,
                          extra_groups=[] if user == LIMITED else None, capture_output=True).returncode == 0


def try_append(path, user):
    """그 계정으로 파일 끝에 한 줄을 덧붙일 수 있는가"""
    return subprocess.run(["sh", "-c", 'echo "echo 공격자가 넣은 명령, 실행한 계정: \\$(id -un)" >> "$1"', "sh", path],
                          user=user, group="nogroup", extra_groups=[], capture_output=True).returncode == 0


with tempfile.TemporaryDirectory() as folder:
    os.chmod(folder, 0o755)
    video = os.path.join(folder, "cam1.txt")
    with open(video, "w") as f:
        f.write("video")
    os.chmod(video, 0o644)

    print("== 1. 경로 조작 취약점으로 읽을 수 있는 파일 ==")
    for name, path in (("영상 파일", video), ("시스템의 비밀번호 해시 파일", "/etc/shadow")):
        for user, label in (("root", "최고 권한으로 실행"), (LIMITED, "제한된 계정으로 실행")):
            print("  %s / %s: %s" % (name, label, "읽힘" if can_read(path, user) else "거부"))

    print("== 2. 최고 권한이 매일 실행하는 백업 스크립트를 고칠 수 있는가 ==")
    for mode, label in ((0o777, "누구나 고칠 수 있음"), (0o755, "주인만 고칠 수 있음")):
        script = os.path.join(folder, "backup.sh")
        with open(script, "w") as f:
            f.write("echo 백업 완료\n")
        os.chmod(script, mode)
        changed = try_append(script, LIMITED)
        output = subprocess.run(["sh", script], capture_output=True, text=True).stdout.split("\n")
        print("  [%s] 제한된 계정의 수정: %s" % (label, "성공" if changed else "거부"))
        for line in filter(None, output):
            print("    백업 실행 결과:", line)
