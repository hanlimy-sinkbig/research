# 야구 분석 — 오버플로우 2025–2026 🔒

사내 야구동호회의 2025·2026 정규시즌 기록으로 선수별 장단점과 2027 보강 포인트를 정리한 페이지입니다. **비밀번호로 잠겨 있습니다**(포트폴리오·여행 계획과 다른 야구 분석 전용 비밀번호, 기기 기억 `bb_pw_v1`).

- 페이지: https://hanlimy-sinkbig.github.io/research/#baseball (단독: `/research/baseball/`)
- 저장소에는 잠금 화면(`index.html`)과 암호문(`page.enc.json`)만 있습니다. 암호문 안에 `page.html`(페이지 전체)과 `stats.json`(구글 드라이브 한림운동 폴더의 OVERFLOW_2025-2026_기록.xlsx 를 옮긴 것)이 들어 있습니다.
- 고치기: `PAGE_PASSWORD=… python3 baseball/bbcrypt.py unpack` → `page.html`·`stats.json` 수정 → `… pack`. 평문은 `.gitignore` 라 커밋되지 않습니다.
- 암호 형식은 `_shared/pagecrypt.py`·`shared/lock.js` 와 같습니다.
