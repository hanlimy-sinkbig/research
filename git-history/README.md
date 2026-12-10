# 커밋 기록

reports·research 저장소의 main 커밋을 그래프로 봅니다. 아이패드·폰에서 보기 쉽게 세로 목록 + 왼쪽 선 그림으로 그립니다.

- 페이지: https://hanlimy-sinkbig.github.io/research/git-history/ (통합 페이지 `#git-history`)
- 중간탭: 📰 데일리 리포트(reports) · 🔎 리서치(research). 주소 `#reports` · `#research`
- 보기: 전체 · 직접 작업(자동 커밋 숨김) · PR 만
- 선 그림
  - 파란 굵은 점: 직접 커밋, 회색 빈 점: 자동 커밋(github-actions), 고리 점: PR 합침
  - 점선: PR 브랜치. squash(커밋 하나로 묶어 합침)라 브랜치 커밋이 main에 남지 않아, PR이 갈라진 main 커밋에서 합친 커밋까지 점선으로 이어 줍니다. 갈라진 뒤 main에 다른 커밋이 없었으면 점선 없이 고리 점만 보입니다.
  - 실선 곁가지: 진짜 merge 커밋(예: reports PR #2)
  - 맨 위 "진행 중인 PR": 아직 합치지 않은 PR
- 그래프는 화면 높이의 약 70% 상자 안에서 스크롤합니다. 날짜 줄은 상자 맨 위에 붙어 지금 보는 날을 보여 주고, 내려가면 [↑ 맨 위로] 버튼이 생깁니다.
- 줄을 누르면 커밋 본문과 GitHub 링크(커밋·PR)가 펼쳐집니다.
- 최근 30일 막대: 날짜별 직접·자동 커밋 수. 막대를 누르면 그날 숫자.

## 자료

- 브라우저가 `api.github.com`을 바로 읽습니다(서버·워크플로 없음): `commits?sha=main`(최대 300개), `pulls?state=all`.
- 이 기기에 10분 저장. 로그인 없는 조회는 IP당 시간당 60회라, 한도를 넘으면 저장해 둔 자료를 보여 주고 풀리는 시각을 알려 줍니다.
- journal·market-data 같은 자료 브랜치와 비공개 저장소는 보여 주지 않습니다.
- 저장소 추가: `index.html`의 `REPOS`에 한 줄.
