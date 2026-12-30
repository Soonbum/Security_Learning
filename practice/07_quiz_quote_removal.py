"""7강 문제 풀이 실습: 작은따옴표를 지우면 안전할까?

실행: python 07_quiz_quote_removal.py
메모리 안에만 만들어지는 연습용 DB를 씁니다.
"""
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE users  (id TEXT, role TEXT);
CREATE TABLE events (no INTEGER, zone TEXT, camera_id INTEGER, memo TEXT);
INSERT INTO users  VALUES ('admin', 'admin'), ('kim', 'user');
INSERT INTO events VALUES (1, 'A', 1, '울타리 진동'), (2, 'A', 1, '차량 접근'), (3, 'B', 9, '기밀 구역 침입');
""")

SORTS = {"no": "no", "zone": "zone"}      # 허용 목록


def bad(zone, camera_id, sort):
    zone, camera_id, sort = (v.replace("'", "") for v in (zone, camera_id, sort))
    sql = ("SELECT no, memo FROM events WHERE zone = '" + zone + "'"
           " AND camera_id = " + camera_id + " ORDER BY " + sort)
    print("  SQL:", sql)
    return db.execute(sql).fetchall()


def good(zone, camera_id, sort):
    camera_id = int(camera_id)            # 숫자가 아니면 여기서 오류
    column = SORTS.get(sort, "no")        # 목록에 없으면 기본값
    sql = "SELECT no, memo FROM events WHERE zone = ? AND camera_id = ? ORDER BY " + column
    print("  SQL:", sql)
    return db.execute(sql, (zone, camera_id)).fetchall()


SPY = "CASE WHEN (SELECT COUNT(*) FROM users) > {} THEN no ELSE -no END"
tests = [
    ("정상", ("A", "1", "no")),
    ("zone 공격", ("A' OR '1'='1", "1", "no")),
    ("cameraId 공격", ("A", "1 OR 1=1", "no")),
    ("sort 공격: 사용자가 1명보다 많은가?", ("A", "1", SPY.format(1))),
    ("sort 공격: 사용자가 5명보다 많은가?", ("A", "1", SPY.format(5))),
]

for name, search in (("따옴표만 지운 코드", bad), ("고친 코드", good)):
    print("=====", name, "=====")
    for title, args in tests:
        print("[" + title + "]")
        try:
            print("  결과:", search(*args))
        except ValueError as e:
            print("  거부:", e)
    print()
