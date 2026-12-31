"""13강 문제 풀이 실습: 차단 규칙은 앞에 둘까, 뒤에 둘까?

실행: python 13_quiz_rule_order.py
"""

ANY = "모두"
RULE_SETS = {
    "원래 규칙 (1-2-3-4-5)": [
        ("허용", ANY, "관제 서버", 443),
        ("허용", "카메라망", ANY, ANY),
        ("허용", ANY, "DB 서버", 5432),
        ("차단", "카메라망", "업무망", ANY),
        ("차단", ANY, ANY, ANY),
    ],
    "모두 차단을 맨 앞에 (5-4-1)": [
        ("차단", ANY, ANY, ANY),
        ("차단", "카메라망", "업무망", ANY),
        ("허용", ANY, "관제 서버", 443),
    ],
    "고친 규칙": [
        ("허용", "업무망", "관제 서버", 443),
        ("허용", "카메라망", "관제 서버", 8554),
        ("허용", "관제 서버", "DB 서버", 5432),
        ("차단", ANY, ANY, ANY),
    ],
}
TRAFFIC = [
    ("필요함", "직원이 관제 화면을 봄", "업무망", "관제 서버", 443),
    ("필요함", "카메라가 영상을 보냄", "카메라망", "관제 서버", 8554),
    ("필요함", "관제 서버가 DB를 씀", "관제 서버", "DB 서버", 5432),
    ("위험함", "인터넷에서 DB로 접속", "인터넷", "DB 서버", 5432),
    ("위험함", "카메라망에서 직원 PC로 접속", "카메라망", "업무망", 445),
]


def decide(rules, src, dst, port):
    for action, r_src, r_dst, r_port in rules:          # 위에서부터, 처음 맞는 규칙
        if r_src in (ANY, src) and r_dst in (ANY, dst) and r_port in (ANY, port):
            return action
    return "차단"


for title, rules in RULE_SETS.items():
    print("=====", title, "=====")
    for kind, name, src, dst, port in TRAFFIC:
        action = decide(rules, src, dst, port)
        good = (kind == "필요함") == (action == "허용")
        print("  [%s] %s -> %s %s" % (kind, name, action, "" if good else "<- 문제"))
    print()
