# 여행 폴더

- 웹페이지: https://hanlimy-sinkbig.github.io/research/trip-advisor/ (🔒 비밀번호로 잠김)
- 원본: 구글 시트 일정표·예약정보 탭

## 자료

- `data.enc.json` — 일정표(`schedule`)·장소(`places`)·마지막 갱신 결과(`sync`)를 암호화한 파일. 내용은 페이지에서 비밀번호로 열거나, `TRIP_PASSWORD=… python3 trip-advisor/tripcrypt.py unpack` 으로 `data/`에 풀어서 봅니다(`data/`는 커밋하지 않음).
  - `schedule` — 시간 행, 칸 색 g/y/o, 연결 장소 id, `opt`는 선택 일정
  - `places` — `slot`은 시트의 끼니 구분, `booked`는 예약완료, `rt`는 타베로그(tb)/구글(g) 평점, `gid`는 구글 장소 ID
- `sync.json` — 마지막 갱신 시각만
