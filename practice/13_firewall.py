"""13강 실습: 방화벽 규칙은 어떻게 판단할까?

실행: python 13_firewall.py
실제 방화벽을 바꾸지 않고, 규칙을 위에서부터 읽는 과정만 흉내 냅니다.
RULES_A와 RULES_B를 고쳐 가며 결과가 어떻게 바뀌는지 확인해 보세요.
"""

ANY = "모두"

# (동작, 출발지, 목적지, 포트)
RULES_A = [
    ("허용", "업무망", "관제 서버", 443),
    ("허용", "카메라망", ANY, ANY),
    ("차단", "카메라망", "업무망", ANY),
]
RULES_B = [
    ("허용", "업무망", "관제 서버", 443),
    ("허용", "카메라망", "관제 서버", 8554),
]

TRAFFIC = [
    ("직원이 관제 화면을 봄", "업무망", "관제 서버", 443),
    ("카메라가 영상을 보냄", "카메라망", "관제 서버", 8554),
    ("카메라망에서 직원 PC로 접속", "카메라망", "업무망", 445),
    ("카메라망에서 인터넷으로 접속", "카메라망", "인터넷", 443),
    ("인터넷에서 관제 서버로 접속", "인터넷", "관제 서버", 443),
]


def decide(rules, src, dst, port):
    """위에서부터 읽다가 처음 맞는 규칙을 따른다. 맞는 규칙이 없으면 차단한다"""
    for number, (action, r_src, r_dst, r_port) in enumerate(rules, 1):
        if r_src in (ANY, src) and r_dst in (ANY, dst) and r_port in (ANY, port):
            return action, "%d번 규칙" % number
    return "차단", "맞는 규칙 없음"


for title, rules in (("A: 넓게 허용하고 나중에 차단", RULES_A), ("B: 필요한 것만 허용", RULES_B)):
    print("=====", title, "=====")
    for name, src, dst, port in TRAFFIC:
        print("  %s -> %s (%s)" % ((name,) + decide(rules, src, dst, port)))
    print()
