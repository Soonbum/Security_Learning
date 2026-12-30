"""7강 실습: SQL 인젝션이 왜 되고, 어떻게 막히는지 확인하기

실행: python 07_sql_injection.py
메모리 안에만 만들어지는 연습용 DB를 쓰므로 다른 시스템에는 영향이 없습니다.
"""
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE users  (id TEXT, pw_hash TEXT, role TEXT);
CREATE TABLE events (no INTEGER, zone TEXT, memo TEXT);
INSERT INTO users  VALUES ('admin', 'HASH-A', 'admin'), ('kim', 'HASH-K', 'user');
INSERT INTO events VALUES (1, 'A', '울타리 진동'), (2, 'A', '차량 접근'), (3, 'B', '기밀 구역 침입');
""")


def search_bad(zone):
    """취약: 입력을 SQL 문장에 이어 붙인다"""
    sql = "SELECT no, memo FROM events WHERE zone = '" + zone + "'"
    print("  실행된 SQL:", sql)
    return db.execute(sql).fetchall()


def search_good(zone):
    """안전: SQL 문장과 값을 따로 보낸다"""
    sql = "SELECT no, memo FROM events WHERE zone = ?"
    print("  실행된 SQL:", sql, " 값:", repr(zone))
    return db.execute(sql, (zone,)).fetchall()


inputs = {
    "정상 입력": "A",
    "조건 무력화": "A' OR '1'='1",
    "다른 표 훔쳐보기": "A' UNION SELECT id, pw_hash FROM users --",
}

for name, search in (("취약한 코드", search_bad), ("안전한 코드", search_good)):
    print("=====", name, "=====")
    for title, value in inputs.items():
        print("[" + title + "]")
        print("  결과:", search(value))
    print()
