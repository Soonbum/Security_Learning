# Security_Learning

Claude와 대화하며 보안을 기초 이론부터 심화까지 공부한 기록입니다.

## 학습 노트

- 보안 학습 노트: [MD](notes/보안_학습_노트.md) · [PDF](notes/보안_학습_노트.pdf)

| 강 | 주제 | 날짜 |
|---|---|---|
| 1강 | 보안은 무엇을 지키는 일인가 | 2026-12-28 |
| 2강 | 위협 모델링: 공격 지점을 체계적으로 찾기 | 2026-12-29 |
| 3강 | 인증과 인가 | 2026-12-30 |
| 4강 | 암호의 기초: 대칭키와 공개키 | 2026-12-30 |
| 5강 | 해시와 비밀번호 저장 | 2026-12-30 |
| 6강 | 인증서와 TLS | 2026-12-30 |
| 7강 | SQL 인젝션 | 2026-12-30 |
| 8강 | XSS | 2026-12-30 |
| 9강 | CSRF | 2026-12-30 |
| 10강 | 파일 업로드와 경로 조작 | 2026-12-30 |
| 11강 | 웹 보안 종합 점검 | 2026-12-30 |
| 12강 | 네트워크 보안 (1): 엿보기와 사칭 | 2026-12-30 |
| 13강 | 네트워크 보안 (2): 방화벽과 망 분리 | 2026-12-30 |
| 14강 | 네트워크 보안 (3): DDoS와 가용성 | 2026-12-31 |
| 15강 | 시스템 보안 (1): 메모리와 버퍼 오버플로 | 2026-12-31 |
| 16강 | 시스템 보안 (2): PC와 모바일 앱 | 2026-12-31 |
| 17강 | 시스템 보안 (3): 권한 상승과 컨테이너 | 2026-12-31 |

## 실습

연습용 환경에서만 실행합니다. 허가받지 않은 시스템에 사용하면 안 됩니다.

- [7강 SQL 인젝션](practice/07_sql_injection.py): `python practice/07_sql_injection.py`
- [7강 문제 풀이: 따옴표를 지우면 안전할까?](practice/07_quiz_quote_removal.py): `python practice/07_quiz_quote_removal.py`
- [8강 XSS](practice/08_xss.html): 파일을 내려받아 브라우저로 엽니다
- [9강 CSRF](practice/09_csrf.py): `python practice/09_csrf.py` 실행 후 화면의 안내를 따릅니다
- [10강 경로 조작](practice/10_path_traversal.py): `python practice/10_path_traversal.py`
- [10강 문제 풀이: 사진 검사는 어디까지 막아 줄까?](practice/10_image_check.py): `pip install pillow` 후 `python practice/10_image_check.py`
- [12강 엿보기: HTTP와 HTTPS 비교](practice/12_sniffing.py): `pip install cryptography` 후 `python practice/12_sniffing.py`
- [13강 방화벽 규칙](practice/13_firewall.py): `python practice/13_firewall.py`
- [13강 문제 풀이: 차단 규칙은 앞에 둘까, 뒤에 둘까?](practice/13_quiz_rule_order.py): `python practice/13_quiz_rule_order.py`
- [14강 과부하와 침입 경보](practice/14_overload.py): `python practice/14_overload.py`
- [15강 버퍼 오버플로](practice/15_buffer_overflow.c): C 컴파일러(gcc)가 필요합니다. 실행 방법은 파일 첫머리에 있습니다
- [15강 문제 풀이: 보낸 쪽이 적은 길이를 믿지 않기](practice/15_quiz_packet.c): 위와 같습니다
- [16강 명령 인젝션](practice/16_command_injection.py): `python practice/16_command_injection.py`
- [16강 업데이트 확인](practice/16_update_check.py): `pip install cryptography` 후 `python practice/16_update_check.py`
- [17강 최소 권한](practice/17_least_privilege.py): 리눅스나 WSL(Windows Subsystem for Linux)에서 `sudo python3 practice/17_least_privilege.py`

## 대화 기록

- [2026-12-28](conversation/2026-12-28.md)
- [2026-12-29](conversation/2026-12-29.md)
- [2026-12-30](conversation/2026-12-30.md)
- [2026-12-31](conversation/2026-12-31.md)
