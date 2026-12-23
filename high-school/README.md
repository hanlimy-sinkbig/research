# high-school — 고등학교 진학 가이드 (지역 탭)

- 페이지: https://hanlimy-sinkbig.github.io/research/high-school/ (🔒 비밀번호로 잠김, 2026-12 reports 저장소에서 옮김)
- 지역 탭마다 ① 기본 정보·진학 실적 ② 분위기·입시 성향 ③ 입학 일정·방법
- 탭 추가: `curated.json` 의 `regions` 에 항목 하나(id·label·gus·문구·schools)를 넣고 다시 암호화 → 수집 스크립트와 페이지가 자동으로 따라감

## 🔒 잠금 (2026-12)
GitHub Pages 와 이 저장소는 공개라서, 페이지와 자료를 통째로 **암호문(`page.enc.json`)으로만** 올립니다.

- `index.html` — 잠금 화면만 있는 껍데기. 비밀번호를 넣으면 브라우저 안에서 `page.enc.json` 을 풀어 그 안의 `page.html` 을 그대로 띄우고, 페이지는 자료(json)도 같은 암호문에서 읽습니다.
- 비밀번호는 **포트폴리오 대시보드 매매일지와 같은 것**. 한 번 열면 그 기기 브라우저에 기억해서 포트폴리오와 함께 바로 열립니다. 여행 계획은 외부 공유용 다른 비밀번호(`TRIP_PASSWORD`)이고 여기에 쓰이지 않습니다 (`shared/lock.js`).
- 암호화 방식은 매매일지와 같음 (PBKDF2-SHA256 20만 회 + HMAC 키 스트림, `_shared/pagecrypt.py`).
- 평문(`page.html`, `curated.json`, `schools.json`, `status.json`, `competition.json`)과 경쟁률 수집 원본(`raw_comp/`)은 `.gitignore` 로 **커밋하지 않습니다**.
- Actions 는 Secret `JOURNAL_PASSWORD`(portfolio-data 의 것과 같은 값)로만 풀고 다시 잠급니다. 그 비밀번호로 포트폴리오 매매일지(`journal` 브랜치)가 풀리는지 먼저 확인하고, 다르면 멈춥니다.
- 2026-12-11 잠그기 전 커밋 기록에는 예전 평문이 남아 있습니다.

### 내용 고치기
```
export PAGE_PASSWORD=…                       # 포트폴리오 비밀번호
python3 high-school/hscrypt.py unpack        # page.enc.json → page.html · *.json (평문, 커밋 안 됨)
(page.html · curated.json 고치기. 브라우저로 page.html 을 직접 열면 평문 json 으로 확인 가능)
python3 high-school/hscrypt.py pack          # 다시 암호화 → page.enc.json 만 커밋
```

## 데이터가 오는 곳
| 자료 | 파일 | 갱신 방법 |
|---|---|---|
| 주소·전화·홈페이지·남녀 구분·설립·개교일 | `schools.json` | 페이지 **[업데이트]** 버튼 → NEIS 오픈 API |
| 올해 학년별 학급 수, 앞으로 90일 학사일정, 양천구 기타 고교 목록 | `schools.json` | 위와 같음 (**NEIS_API_KEY 필요**) |
| 학생·교사 수, 진학률, 서울대·의약학 실적, 평가·입시 성향, 고입 일정 | `curated.json`, `page.html` | 위 「내용 고치기」로 풀어서 고친 뒤 다시 암호화해 push |
| 연·고·성·서·한·KAIST 합격 건수 (`schools[].major`: y·b(기준)·src·u{연,고,서강,성,한,KAIST,POSTECH}·note) | `curated.json` | 학교·언론 공개 자료를 손으로 옮김. 없는 학교는 `major` 생략 → '공개 자료 없음' |
| 학교 소식·분위기 (`schools[].news`: d·t·u·s, `schools[].mood`: t·u·s = 날짜·글·원문 링크·출처 이름) | `curated.json` | 학교 홈페이지·언론 기사를 손으로 옮김(자동 갱신 아님). 못 찾은 학교는 빈 목록 → '찾지 못했습니다' |
| 학교알리미 공시 원본(선택) | `raw_schoolinfo/apiType_*.json` | `SCHOOLINFO_API_KEY` 가 있으면 저장만 함 |

## 자사고·특목고 경쟁률 (competition.py)
- 업데이트 버튼 때 서울교육소식 보도자료(enews.sen.go.kr)에서 「NNNN학년도 … 자기주도학습전형 원서접수 현황」 최신 글을 찾아 첨부 HWP/HWPX의 '최근 3개 학년도 자사고 원서접수 현황' 표를 읽음 → `competition.json`
- 대상: `curated.json` 에서 type 에 자사고·외고·국제고·과학고가 들어간 학교. 일반전형(남/여 구분 학교는 따로)·사회통합전형의 모집정원·지원자, 지원율은 지원자÷정원으로 계산
- HWP 해석은 워크플로에서 `pip install pyhwp`(실패해도 다른 수집은 계속)
- 실패하면 지난 `competition.json` 유지, 무엇을 봤는지는 `raw_comp/`(목록·글 HTML, 첨부 원본, diag.json)에 남음 → 커밋하지 않고 Actions 실행 결과의 Artifacts `high-school-raw`(7일 보관)로 받아 봄
- 교육청 발표는 매년 12월 원서 접수 마감 당일~다음 날

## 업데이트 버튼 동작
1. 버튼 → GitHub API로 `high-school` 워크플로 실행 (`workflow_dispatch`) → 풀기·수집·다시 암호화 → `page.enc.json` 을 main 에 커밋
2. 실행이 끝날 때까지 10초마다 확인 → Pages 반영 후 새 `page.enc.json` 을 다시 받아 풀어 화면 갱신
3. 처음 한 번 GitHub 토큰을 물어봅니다: Fine-grained 토큰, 저장소 `research` 만, 권한 **Actions: Read and write**.
   토큰은 그 기기 브라우저(localStorage)에만 저장되고 페이지·저장소에는 올라가지 않습니다.
   토큰 없이 하려면 Actions 탭 → high-school → Run workflow.

## 처음 설정
1. NEIS 인증키 발급: https://open.neis.go.kr → 활용가이드 → 인증키 신청 (즉시 발급)
2. 저장소 Settings → Secrets and variables → Actions → `NEIS_API_KEY` 등록
   - 키가 없어도 동작하지만 학교별 기본정보(주소·전화·홈페이지·남녀 구분)만 받습니다.
3. (선택) 학교알리미 공시 OpenAPI 키 → `SCHOOLINFO_API_KEY`. 받을 공시 종류는 Variables `SCHOOLINFO_API_TYPES`(쉼표 구분, 기본 `0`).
   원본을 저장해 두므로 필드 이름을 확인한 뒤 학생 수·졸업생 진로를 화면에 연결하면 됩니다.

## 실패 처리
- 네트워크 요청은 `_shared/net_retry.py` 로 3번까지 재시도.
- NEIS에서 학교를 하나도 못 받으면 지난 `schools.json` 을 그대로 두고, `status.json` 에 실패를 기록 → 페이지 상단에 빨간 안내 표시.

## 로컬 실행
```
pip install -r high-school/requirements.txt
NEIS_API_KEY=... python high-school/update.py --site /tmp/high-school   # 시험 출력 (생략하면 이 폴더에 저장)
```
