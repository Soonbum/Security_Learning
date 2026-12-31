"""14강 실습: 요청이 쏟아지면 침입 경보는 얼마나 늦어질까?

실행: python 14_overload.py
실제로 요청을 보내지 않고, 서버의 대기줄만 계산으로 흉내 냅니다.

가정: 서버는 1초에 100건을 처리한다. 침입 경보는 1초에 1건 들어온다.
      공격 요청은 1초에 1,000건씩 60초 동안 들어온다.
"""
from collections import deque

CAPACITY = 100          # 1초에 처리하는 양
SECONDS = 60
LIMIT = 5               # 한 곳에서 1초에 받아 줄 최대 요청 수


def simulate(sources, per_source, limit=None, alarm_lane=False):
    """마지막 경보가 처리되기까지 기다린 시간(초)을 돌려준다"""
    queue, alarms, waits = deque(), deque(), []
    second = 0
    while second < SECONDS or queue or alarms:
        if second < SECONDS:
            accepted = min(per_source, limit) if limit else per_source
            queue.extend([None] * (sources * accepted))
            (alarms if alarm_lane else queue).append(second)      # 경보가 들어온 시각
        for _ in range(CAPACITY):
            line = alarms or queue                                # 경보 전용 줄이 먼저
            if not line:
                break
            item = line.popleft()
            if item is not None:
                waits.append(second - item)
        second += 1
    return waits[-1]


cases = [
    ("공격 없음", dict(sources=0, per_source=0)),
    ("한 곳에서 공격, 대책 없음", dict(sources=1, per_source=1000)),
    ("한 곳에서 공격, 한 곳당 횟수 제한", dict(sources=1, per_source=1000, limit=LIMIT)),
    ("1,000곳에서 공격, 한 곳당 횟수 제한", dict(sources=1000, per_source=1, limit=LIMIT)),
    ("1,000곳에서 공격, 경보 전용 줄", dict(sources=1000, per_source=1, limit=LIMIT, alarm_lane=True)),
]
for name, options in cases:
    print("%s -> 마지막 경보의 대기 시간: %d초" % (name, simulate(**options)))
