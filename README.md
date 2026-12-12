# research

주제별 조사 리포트 모음. 폴더 하나가 리포트 하나이고, 각 폴더의 `index.html`은 GitHub Pages 웹페이지로, `README.md`는 요약 문서로 볼 수 있습니다.

## 🔒 비밀번호 (2026-12)
| | 여는 페이지 | 들어 있는 곳 (Secret) | 기기 기억 |
|---|---|---|---|
| 비번1 (민감 정보) | 💼 포트폴리오 · 🏫 고교 진학 | portfolio-data `JOURNAL_PASSWORD`, research `JOURNAL_PASSWORD` (같은 값) | `pf_pw_v1` |
| 비번2 (외부 공유용) | ✈️ 여행 계획 | research `TRIP_PASSWORD` | `trip_pw_v1` |
| 비번3 (야구 동호회 공유용) | ⚾ 야구 분석 | 없음 (`baseball/bbcrypt.py` 로 직접 암호화) | `bb_pw_v1` |

- 비번2로는 포트폴리오·고교 진학을 열 수 없고, 그 페이지들은 기기에 기억된 비번2를 읽지도 않습니다. 고교 진학 워크플로도 `JOURNAL_PASSWORD`만 씁니다.
- 여행 계획은 비번1을 기억한 기기(본인)에서는 비번1로도 한 번 열어 보지만, 열리는 건 비번2로 잠긴 여행 자료뿐이라 비번2가 맞아야 열립니다.

## 통합 페이지

- https://hanlimy-sinkbig.github.io/research/ — 상단 탭(잠긴 💼 포트폴리오 · 🏫 고교 진학 · ✈️ 여행 계획 · ⚾ 야구 분석 │ 🏘️ 생활정보)으로 각 리포트를 바꿔 봅니다. 🌿 커밋 기록은 맨 위 "데일리 리포트 | 리서치" 옆 🌿 버튼으로 엽니다(데일리 리포트 사이트에도 같은 버튼). 탭은 각 폴더의 `index.html`을 그대로 띄웁니다. 맨 위 탭 아래의 상단(중간탭 → 제목·메타 → 갱신 버튼 → 섹션 탭)은 `shared/top.css`로 데일리 리포트와 같은 모양에 어두운 화면 고정으로 맞춥니다.
- 맨 위 왼쪽 `데일리 리포트 | 리서치`로 두 사이트를 오갑니다(지금 사이트는 밝게, 다른 쪽은 링크). 데일리 리포트 쪽은 reports 저장소 `daily_digest/digest.py`에 같은 모양으로 있습니다.
- 주소로 탭 지정: `#living`, 페이지 안 탭까지 `#living/jamwon` · `#living/sinjeong` · `#high-school/<지역>` · `#trip-advisor/<여행>` · `#git-history/reports` · `#git-history/research`. 마지막으로 본 탭을 기억합니다.
- 개별 주소(`/research/living/` 등)도 단독 페이지로 그대로 열립니다. 상단 `새 창`은 지금 탭을 단독으로 엽니다.
- 탭 추가: 루트 `index.html`의 `TABS`에 한 줄 추가.

## 리포트 목록

| 폴더 | 내용 | 조사일 | 통합 탭 | 단독 페이지 |
|---|---|---|---|---|
| [portfolio-dashboard](portfolio-dashboard/) | 포트폴리오 대시보드 — 매매일지(암호화, `journal` 브랜치) + 전 종목 시세(`market-data` 브랜치, 평일 07:20·16:10 자동 수집)로 표·추세·경고 지표 | 자동 | [탭](https://hanlimy-sinkbig.github.io/research/#portfolio-dashboard) | [열기](https://hanlimy-sinkbig.github.io/research/portfolio-dashboard/) |
| [high-school](high-school/) | 고등학교 진학 가이드 — 🔒 비밀번호로 잠김(포트폴리오와 같은 비밀번호), 페이지 [업데이트] 버튼으로 NEIS 오픈 API·자사고 경쟁률 수동 갱신 | 수동 | [탭](https://hanlimy-sinkbig.github.io/research/#high-school) | [열기](https://hanlimy-sinkbig.github.io/research/high-school/) |
| [living](living/) | 생활정보 — 동네 탭(신정동 87곳 · 잠원동 100곳), 오늘 갈 곳 동선 계산 + 미용실·세탁소·마트·음식점·카페·약국·병원·은행·관공서 지도 | 2026-12-04 | [탭](https://hanlimy-sinkbig.github.io/research/#living) | [열기](https://hanlimy-sinkbig.github.io/research/living/) |
| [trip-advisor](trip-advisor/) | 여행 계획 — 비밀번호로 잠근 페이지(자료 암호화), 여행 탭, 일정표 + 동선 선택(일정표 동선 흐림·내 동선 진함, 드래그로 순서 변경)·동선 요약 + 맛집·쇼핑·숙박·관광·교통 지도와 장소 카드 | 2026-12-05 | [탭](https://hanlimy-sinkbig.github.io/research/#trip-advisor) | [열기](https://hanlimy-sinkbig.github.io/research/trip-advisor/) |
| [baseball](baseball/) | 야구 분석 — 🔒 비밀번호로 잠김(비번3), 사내 야구동호회 2025·2026 정규시즌 기록(엑셀을 `page.enc.json` 에 함께 암호화)으로 팀 요약·2027 보강 우선순위·타자/투수 표(정렬)·선수별 장단점 | 2026-12-12 | [탭](https://hanlimy-sinkbig.github.io/research/#baseball) | [열기](https://hanlimy-sinkbig.github.io/research/baseball/) |
| [git-history](git-history/) | 커밋 기록 — reports·research 저장소 main 커밋을 브랜치·합침 선 그래프로(PR 브랜치는 점선), 최근 30일 막대, 전체·직접 작업·PR 만 보기. 브라우저가 GitHub 공개 API를 바로 읽음(10분 저장) | 자동 | [탭](https://hanlimy-sinkbig.github.io/research/#git-history) | [열기](https://hanlimy-sinkbig.github.io/research/git-history/) |

> UI 시안(simagent-ui)은 2026-12-11 업무_공개 https://hanlimy-sinkbig.github.io/work_public/ 로 옮겼습니다. 옛 주소는 그쪽으로 넘어갑니다.

## 폴더 이름 규칙

- 영어 소문자, 단어 사이는 `-` (예: `living`)
- 폴더마다 `index.html`(웹페이지), `README.md`(요약), 원자료(json·csv)를 둡니다.
- 같은 지역의 여러 분야는 한 폴더·한 페이지에 모으고 카테고리 필터로 나눕니다 (예: `living`, 동네는 페이지 안의 탭).

## 자동 실행·브랜치

- `.github/workflows/portfolio-dashboard.yml` — 평일 시세 수집 → `market-data` 브랜치 (페이지는 main 그대로 게시)
- `.github/workflows/high-school.yml` — 수동 실행(페이지 버튼) → 풀기·수집·다시 암호화 → `high-school/page.enc.json` 을 main 에 커밋 (Secret `JOURNAL_PASSWORD`)
- `.github/workflows/trip-advisor.yml` — 수동 실행(페이지 [구글 시트에서 일정표 갱신] 버튼) → 구글 시트 일정표를 받아 암호화(`TRIP_PASSWORD` Secret)한 `trip-advisor/<여행>/data.enc.json`·`index.html` 을 main 에 커밋 (평문 자료는 올리지 않음)
- `journal` 브랜치 — 암호화된 매매일지·목표가격 (비공개 portfolio-data 저장소의 Actions `publish`가 올림)
- `_shared/net_retry.py` — 네트워크 재시도 공통 모듈
- `shared/top.css`·`shared/top.js` — 네 페이지 공통 상단 스타일(어두운 화면 색, 알약 중간탭, 세그먼트 섹션 탭)과 섹션 탭 스크롤 표시. 새 페이지는 `<head>` 끝에서 두 파일을 불러오면 같은 모양이 됩니다 (`_shared`는 GitHub Pages가 게시하지 않아 `shared`에 둠).
- 매일 받는 데일리 리포트(시장·AI·교육·야구·식단)는 [reports 저장소](https://hanlimy-sinkbig.github.io/reports/)에 있습니다.
