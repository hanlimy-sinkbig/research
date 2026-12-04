# jamwon-living — 잠원동 생활정보 (메이플자이 기준)

메이플자이(서초구 잠원동) 주변 생활시설을 분야별로 조사한 리포트입니다. 웹페이지에서는 위쪽 탭으로 분야를 바꿔 볼 수 있습니다.

- 웹페이지: https://hanlimy-sinkbig.github.io/research/jamwon-living/
- 탭 바로가기: [미용실](https://hanlimy-sinkbig.github.io/research/jamwon-living/#hair) · [세탁소](https://hanlimy-sinkbig.github.io/research/jamwon-living/#laundry)

## 분야별 리포트

| 탭 | 문서 | 대상 | 조사일 | 원자료 |
|---|---|---|---|---|
| 미용실 | [hair-salons.md](hair-salons.md) | 23곳 | 2026-12-04 | [json](data/hair-salons.json) · [csv](data/hair-salons.csv) |
| 세탁소 | [laundry.md](laundry.md) | 17곳 | 2026-12-04 | [json](data/laundry.json) · [csv](data/laundry.csv) |

## 파일 구성

- `index.html` — 탭·지도·필터가 있는 웹페이지 (분야별 데이터를 함께 담음)
- `<분야>.md` — 분야별 요약·추천순 표·매장 상세
- `data/<분야>.json`, `data/<분야>.csv` — 원자료

새 분야(예: 병원, 학원)를 추가하면 같은 형식의 탭이 하나 더 생깁니다.
