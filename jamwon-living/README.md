# jamwon-living — 잠원동 생활정보 (메이플자이 기준)

메이플자이(서초구 잠원동) 주변 생활시설을 분야별로 조사한 리포트입니다. 웹페이지 첫 탭 **오늘 일정**에서 갈 곳과 시간대를 고르면, 영업시간을 지키는 가장 빠른 방문 순서와 동선을 지도에 그려 줍니다.

- 웹페이지: https://hanlimy-sinkbig.github.io/research/jamwon-living/
- 탭 바로가기: [오늘 일정](https://hanlimy-sinkbig.github.io/research/jamwon-living/#plan) · [미용실](https://hanlimy-sinkbig.github.io/research/jamwon-living/#hair) · [세탁소](https://hanlimy-sinkbig.github.io/research/jamwon-living/#laundry) · [마트](https://hanlimy-sinkbig.github.io/research/jamwon-living/#mart) · [약국](https://hanlimy-sinkbig.github.io/research/jamwon-living/#pharmacy) · [병원](https://hanlimy-sinkbig.github.io/research/jamwon-living/#clinic) · [은행·관공서](https://hanlimy-sinkbig.github.io/research/jamwon-living/#bank)

## 오늘 일정 탭 사용법

1. 날짜·출발 시각·이동 수단(도보/차량)을 정합니다.
2. 분야와 장소를 골라 **추가**하거나, 각 분야 탭의 장소 카드에서 **+ 일정**을 누릅니다 (최대 10곳).
3. 장소마다 원하는 시간대(아무 때나·오전·점심·오후·저녁·시각 지정)와 머무는 시간을 정합니다. 미용실 예약처럼 시각이 정해진 곳은 **시각 지정**을 씁니다.
4. 영업시간·휴무일·시간대를 모두 지키면서 가장 일찍 끝나는 순서를 계산해 타임라인과 지도 동선으로 보여 줍니다. 조건을 다 지킬 수 없으면 경고와 함께 가장 덜 어긋나는 순서를 보여 줍니다.
5. **구글 지도로 전체 길찾기**를 누르면 그 순서대로 실제 길찾기가 열립니다.

- 계산 방식: 8곳까지는 모든 순서를 비교하고, 9곳 이상은 시간대 순서에서 시작해 순서를 바꿔 가며 개선합니다.
- 이동시간은 직선거리로 추정합니다(도보 분당 75m·우회 1.3배, 차량 평균 시속 18km + 주차 5분).
- 고른 곳은 쓰는 기기의 브라우저에 저장됩니다(다른 기기와 공유되지 않음).

## 분야별 리포트

| 탭 | 문서 | 대상 | 원자료 |
|---|---|---|---|
| 💇 미용실 | [hair-salons.md](hair-salons.md) | 23곳 | [json](data/hair-salons.json) · [csv](data/hair-salons.csv) |
| 👔 세탁소 | [laundry.md](laundry.md) | 17곳 | [json](data/laundry.json) · [csv](data/laundry.csv) |
| 🛒 마트 | [mart.md](mart.md) | 8곳 | [json](data/mart.json) · [csv](data/mart.csv) |
| 💊 약국 | [pharmacy.md](pharmacy.md) | 5곳 | [json](data/pharmacy.json) · [csv](data/pharmacy.csv) |
| 🏥 병원 | [clinic.md](clinic.md) | 10곳 | [json](data/clinic.json) · [csv](data/clinic.csv) |
| 🏦 은행·관공서 | [bank.md](bank.md) | 9곳 | [json](data/bank.json) · [csv](data/bank.csv) |

조사일은 모두 2026-12-04입니다. 영업시간은 Google 지도 기준이라 공휴일·의무휴업일은 반영되지 않습니다.

## 파일 구성

- `index.html` — 탭·지도·필터·일정 계산이 있는 웹페이지 (분야별 데이터를 함께 담음)
- `<분야>.md` — 분야별 요약·추천순 표·장소 상세
- `data/<분야>.json`, `data/<분야>.csv` — 원자료 (`oh`: 요일별 영업시간, 월=0, 분 단위)
