# 신정동 생활정보

신정동 현대아파트 101동(양천구 신목로 23, 목동14단지 옆) 주변 생활시설 87곳(미용실·세탁소·마트·약국·병원·은행·관공서)을 한 페이지에 모은 리포트입니다. [잠원동 생활정보](../jamwon/)와 같은 구성입니다.

- 웹페이지: https://hanlimy-sinkbig.github.io/research/living/#sinjeong · [생활정보 목차](../README.md)

## 페이지 구성

1. **오늘 갈 곳과 최적 동선** — 날짜·출발 시각·도보/차량을 정하고 **+ 갈 곳 추가**를 누른 뒤, 지도의 점이나 아래 업체 카드를 눌러 갈 곳을 고릅니다(최대 10곳). 장소마다 원하는 시간대와 머무는 시간을 정하면 영업시간·휴무일·시간대를 지키며 가장 일찍 끝나는 순서를 타임라인과 지도 동선으로 보여 줍니다.
2. **지도** — 모든 장소가 카테고리별 색으로 표시되고, 지도 위 1차 필터로 보고 싶은 카테고리만 고를 수 있습니다.
3. **업체 카드** — 2차 필터(지금 영업중·도보 5분·도보 15분 이내·리뷰 있음·가격 공개·세부 분류)와 정렬(추천순·가까운순·별점순·리뷰 많은순).

- 이동시간은 직선거리로 추정합니다(도보 분당 75m·우회 1.3배, 차량 평균 시속 18km + 주차 5분).
- 고른 곳은 쓰는 기기의 브라우저에 저장됩니다. 동네별로 따로 저장됩니다.

## 분야별 리포트

| 카테고리 | 문서 | 대상 | 원자료 |
|---|---|---|---|
| ⭐ 자주 가는 곳 | [favorites.md](favorites.md) | 3곳 | [json](data/favorites.json) · [csv](data/favorites.csv) |
| 🍽️ 음식점 | [restaurant.md](restaurant.md) | 17곳 | [json](data/restaurant.json) · [csv](data/restaurant.csv) |
| ☕ 카페·베이커리 | [cafe.md](cafe.md) | 12곳 | [json](data/cafe.json) · [csv](data/cafe.csv) |
| 💇 미용실 | [hair-salons.md](hair-salons.md) | 13곳 | [json](data/hair-salons.json) · [csv](data/hair-salons.csv) |
| 👔 세탁소 | [laundry.md](laundry.md) | 9곳 | [json](data/laundry.json) · [csv](data/laundry.csv) |
| 🛒 마트 | [mart.md](mart.md) | 8곳 | [json](data/mart.json) · [csv](data/mart.csv) |
| 💊 약국 | [pharmacy.md](pharmacy.md) | 5곳 | [json](data/pharmacy.json) · [csv](data/pharmacy.csv) |
| 🏥 병원 | [clinic.md](clinic.md) | 11곳 | [json](data/clinic.json) · [csv](data/clinic.csv) |
| 🏦 은행·관공서 | [bank.md](bank.md) | 9곳 | [json](data/bank.json) · [csv](data/bank.csv) |

조사일은 모두 2026-12-04입니다. 평점·영업시간은 Google 지도 기준이라 네이버와 다를 수 있고, 공휴일·대형마트 의무휴업일은 반영되지 않습니다. 구글 지도에 등록되지 않은 동네 가게(특히 세탁소)는 빠져 있을 수 있습니다.

## 파일 구성

- `index.html` — 일정 계산·지도·필터·업체 카드가 있는 한 페이지 웹페이지
- `<분야>.md` — 분야별 요약·추천순 표·장소 상세
- `data/<분야>.json`, `data/<분야>.csv` — 원자료 (`oh`: 요일별 영업시간, 월=0, 분 단위)
