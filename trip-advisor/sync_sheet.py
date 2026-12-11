#!/usr/bin/env python3
"""구글 시트 일정표 → trip-advisor 자료 갱신 (GitHub Actions에서 실행, 페이지의 [시트에서 갱신] 버튼)

여행 폴더마다 환경변수 TRIP_SHEET_<폴더 이름 대문자, '-'→'_'> 에 Apps Script 웹 앱 URL이 있으면
(apps_script.gs 참고) 그 시트의 「일정표」 탭을 받아:

  1. 시간표(구분·지역 행 + 시간 행)를 날짜 × 시간 칸으로 읽고, 칸 색을 초록(g)·노랑(y)·주황(o)으로 바꿈
       - 칸 안에서 줄을 바꾸면(Alt+Enter) 첫 줄 = 페이지에 보이는 요약(sum), 둘째 줄부터 = 눌러서 펼치는 상세(det)
       - 줄바꿈이 없는 칸은 전체 글을 한 줄로 줄여 보여 주고, 누르면 전체가 보임
  2. 예약번호·접수번호·항공권번호 같은 코드를 지움 (공개 페이지)
  3. 칸마다 지도에 이을 장소를 정함
       - 글이 지난번과 같으면 지난번 연결을 그대로 씀
       - 글만 다듬어서 나오는 장소(kw)가 그대로면 지난번 연결을 그대로 씀
       - 장소가 바뀌었거나 새 칸이면 places.json 의 kw(장소 이름 키워드)가 나오는 순서대로 연결
         (단 '사 둔 도시락', '전날 둘러봄'처럼 다른 때를 되짚는 줄은 빼고 찾음)
       - 하루 동선이 한 곳만 들렀다 되돌아오면(공항 › 역 › 공항, 숙소 제외) sync.json 의 revisits 와 페이지 ⚠️로 알려 줌
       - '(선택)'으로 시작하면 선택 일정(기본 동선에서 빠짐)
  4. 일정표 아래 '고려할 맛집' 목록으로 장소의 끼니 구분·평점·메모·예약완료를 갱신
       - 장소 목록에 없는 새 가게는 sync.json 의 unmatched 로 알려 줌 (좌표를 넣어 places.json 에 추가해야 지도에 나옴)

출력: <여행>/data/schedule.json, places.json, sync.json (평문, 커밋 안 됨)
      →  이어서 build.py 가 암호화해 <여행>/data.enc.json·index.html 생성 (먼저 tripcrypt.py unpack 으로 풀어 둠)

    python3 trip-advisor/sync_sheet.py              # 환경변수의 URL에서 받기
    python3 trip-advisor/sync_sheet.py --file x.json sapporo-2701   # 받아 둔 JSON으로 시험
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
KST = dt.timezone(dt.timedelta(hours=9))

# ---------- 공개 페이지에서 지울 것 ----------
CODE_WORDS = r"(?:예약번호|접수번호|확인번호|호텔 확인번호|항공권번호|TableCheck|타베로그|핫페퍼|아고다|하나투어)"
SANITIZE = [
    (re.compile(CODE_WORDS + r"\s*[:：]?\s*[A-Za-z0-9-]{4,}"), ""),      # 예: '아고다 1234567890', 'TableCheck AB12CD'
    (re.compile(r"\b(?=[A-Z0-9]*\d)(?=[A-Z0-9]*[A-Z])[A-Z0-9]{6,}\b"), ""),  # 예: 'X1Y2Z3' 같은 영숫자 코드
    (re.compile(r"\b\d{7,}\b"), ""),                                      # 긴 숫자(예약·항공권 번호)
    (re.compile(r"[\d,]+\s*원\b"), ""),                                    # 결제 금액(원화)
]
TIDY = [
    (re.compile(r"\(\s*[,·]\s*"), "("), (re.compile(r"\s*[,·]\s*\)"), ")"), (re.compile(r"\(\s*\)"), ""),
    (re.compile(r"\s*[,·]\s*,\s*"), ", "), (re.compile(r"\s*,\s*·\s*"), ", "), (re.compile(r"\s*·\s*·\s*"), " · "),
    (re.compile(r"\s+([,)])"), r"\1"), (re.compile(r"\s{2,}"), " "),
]


def sanitize(t: str) -> str:
    t = (t or "").strip()
    for rx, rep in SANITIZE:
        t = rx.sub(rep, t)
    t = re.sub(r"\s*<\s*([^<>]*?)\s*>\s*", r" — \1 ", t)   # <유의사항> → ' — 유의사항'
    t = t.replace(">", "›").replace("<", "")
    for _ in range(2):
        for rx, rep in TIDY:
            t = rx.sub(rep, t)
    return t.strip(" ,·")


def color_class(hexcol: str) -> str | None:
    """시트 칸 색 → g(초록 준비완료) / y(노랑 현장대응) / o(주황 유의사항) / None"""
    h = (hexcol or "").lstrip("#")
    if len(h) != 6:
        return None
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    if r > .95 and g > .95 and b > .95:
        return None
    if g > r + .08 and g > b + .1:
        return "g"
    if r > .9 and g > .85 and b < .6:
        return "y"
    if r > .9 and .45 < g <= .85 and b < .55:
        return "o"
    return None


# ---------- 시트 읽기 ----------
def parse_timetable(values: list[list[str]], bg: list[list[str]]):
    """반환: [{label, title, rows:[{h,text,c,opt,(sum,det)}]}...] (날짜 열 순서)"""
    cell = lambda r, c: (values[r][c] if r < len(values) and c < len(values[r]) else "").strip()
    color = lambda r, c: (bg[r][c] if r < len(bg) and c < len(bg[r]) else "")
    hr = next((i for i, row in enumerate(values) if row and row[0].strip() == "구분"), None)
    if hr is None:
        raise SystemExit("일정표 탭에서 '구분' 행을 찾지 못했습니다.")
    cols = [c for c in range(1, len(values[hr])) if re.match(r"\d{1,2}/\d{1,2}", cell(hr, c))]
    title_row = hr + 1 if cell(hr + 1, 0) == "지역" else None
    days = [{"label": cell(hr, c), "title": cell(title_row, c) if title_row is not None else "", "rows": []} for c in cols]
    r = hr + 1
    while r < len(values):
        a = cell(r, 0)
        if a == "지역":
            r += 1
            continue
        if not re.fullmatch(r"\d{1,2}", a):
            if any(d["rows"] for d in days):
                break           # 시간 행이 끝남
            r += 1
            continue
        h = int(a)
        for d, c in zip(days, cols):
            raw = cell(r, c)
            if raw:
                lines = [x for x in (sanitize(ln) for ln in raw.splitlines()) if x]
                if not lines:
                    continue
                row = {"h": h, "text": " ".join(lines), "c": color_class(color(r, c)), "opt": raw.startswith("(선택)"),
                       "link": " ".join(ln for i, ln in enumerate(lines) if i == 0 or not BACKREF.search(ln))}   # 첫 줄(요약)은 늘 포함
                if len(lines) > 1:      # 첫 줄 = 요약, 나머지 = 상세
                    row["sum"], row["det"] = lines[0], "\n".join(lines[1:])
                d["rows"].append(row)
        r += 1
    return days


MEAL_RX = re.compile(r"^(?P<slot>[월화수목금토일]\s*(?:아침|점심|저녁|간식|야식)|디저트)\s+(?P<name>.+)$")


def parse_food(values: list[list[str]]):
    cell = lambda r, c: (values[r][c] if r < len(values) and c < len(values[r]) else "").strip()
    start = next((i for i, row in enumerate(values) for c in range(len(row)) if row[c].strip() == "고려할 맛집"), None)
    if start is None:
        return []
    c0 = next(c for c in range(len(values[start])) if values[start][c].strip() == "고려할 맛집")
    out = []
    for r in range(start + 1, len(values)):
        m = MEAL_RX.match(re.sub(r"\s+", " ", cell(r, c0)))
        if not m:
            if out and not cell(r, c0):
                break
            continue
        slot = re.sub(r"\s+", " ", m.group("slot"))
        out.append({"slot": slot, "name": m.group("name").strip(), "note_raw": cell(r, c0 + 1), "rating": cell(r, c0 + 2)})
    return out


# ---------- 장소 연결 ----------
# 그 시각에 있는 곳이 아니라 다른 때·다른 곳을 되짚는 상세 줄은 지도 연결에서 뺌
#   예: '11:30에 사 둔 도시락', '공항에서 사 온', '전날 밤 유키토로 때 둘러봄', '다누키코지는 오후에 다녀옴'
BACKREF = re.compile(r"사\s?[온둔]|에서 산\b|전날|어제|이미 (?:다녀|봄|본)|다녀옴|다녀왔|둘러봄|둘러봤")


def match_places(text: str, places: list[dict]) -> list[str]:
    hits = []
    for p in places:
        pos = [text.find(k) for k in p.get("kw", []) if k and k in text]
        if pos:
            hits.append((min(pos), p["id"]))
    seen, out = set(), []
    for _, pid in sorted(hits):
        if pid not in seen:
            seen.add(pid)
            out.append(pid)
    return out


def base_route(rows: list[dict], by: dict) -> list[str]:
    """페이지(template.html baseRoute)와 같은 기본 동선: 선택 일정·지도 밖 장소 빼고, 연달아 같은 곳은 한 번"""
    out = []
    for r in rows:
        if r.get("opt"):
            continue
        for pid in r.get("ids", []):
            p = by.get(pid)
            if p and not p.get("offmap") and (not out or out[-1] != pid):
                out.append(pid)
    return out


def revisits(days: list[dict], by: dict) -> list[dict]:
    """하루 동선에서 한 곳만 들렀다 바로 되돌아오는 경우 (예: 공항 › 역 › 공항).
    칸에 그 시각에 없는 장소가 적혀 지도에 잘못 찍혔을 때 생김. 숙소로 돌아오는 건 정상이라 뺌"""
    out = []
    for d in days:
        route = base_route(d["rows"], by)
        for a, b, c in zip(route, route[1:], route[2:]):
            if a == c and by[a].get("cat") != "stay":
                out.append({"day": d["label"], "id": a, "name": by[a].get("name", a), "via": by[b].get("name", b),
                            "route": " › ".join(by[x].get("name", x) for x in route)})
    return out


def parse_rating(s: str) -> dict:
    parts = [x.strip() for x in (s or "").split("/")]
    rt = {}
    if parts and re.match(r"\d", parts[0]):
        rt["tb"] = re.sub(r"\s*\(.*", "", parts[0])
    if len(parts) > 1 and re.match(r"\d", parts[1]):
        rt["g"] = re.sub(r"\s*\(.*", "", parts[1])
    return rt


# ---------- 여행 하나 갱신 ----------
def sync_trip(folder: Path, data: dict) -> dict:
    dd = folder / "data"
    sch = json.loads((dd / "schedule.json").read_text(encoding="utf-8"))
    pl = json.loads((dd / "places.json").read_text(encoding="utf-8"))
    places, by = pl["places"], {p["id"]: p for p in pl["places"]}
    tab = data.get("sheets", {}).get("일정표")
    if not tab:
        raise SystemExit("받은 자료에 '일정표' 탭이 없습니다.")
    vals, bg = tab["values"], tab.get("bg") or []
    days = parse_timetable(vals, bg)
    old_days = sch["days"]
    changed, auto = 0, []
    new_days = []
    for i, d in enumerate(days):
        old = old_days[i] if i < len(old_days) else None
        oldrows = {(r["h"], r["text"]): r for r in (old["rows"] if old else [])}
        oldhour = {r["h"]: r for r in (old["rows"] if old else [])}
        rows = []
        for r in d["rows"]:
            prev = oldrows.get((r["h"], r["text"]))
            if prev is None:    # 글만 다듬은 칸(요약·상세로 나눔 등): 같은 시간 칸에 나오는 장소가 그대로면 지난번 연결 유지
                same = oldhour.get(r["h"])
                if same is not None and set(match_places(same["text"], places)) == set(match_places(r["link"], places)):
                    prev = same
                    changed += 1
            if prev is not None:
                ids = prev.get("ids", [])
            else:
                ids = match_places(r["link"], places)
                changed += 1
                auto.append({"day": d["label"], "h": r["h"], "text": r["text"], "ids": ids})
            row = {"h": r["h"], "text": r["text"], "ids": ids}
            if r["c"]:
                row["c"] = r["c"]
            if r["opt"]:
                row["opt"] = True
            if r.get("sum"):
                row["sum"], row["det"] = r["sum"], r["det"]
            rows.append(row)
        key = old["key"] if old else f"d{i + 1}"
        color = old["color"] if old else ["#1971c2", "#2b8a3e", "#6741d9", "#0c8599", "#5c940d", "#495057", "#1864ab"][i % 7]  # 페이지는 template.html DAY_COLORS로 덮어씀
        date = old["date"] if old else ""
        new_days.append({"key": key, "date": date, "label": d["label"], "title": d["title"] or (old or {}).get("title", ""), "color": color, "rows": rows})
    removed = sum(len(o["rows"]) for o in old_days) - sum(len(d["rows"]) for d in new_days)

    # 맛집 후보
    unmatched, updated = [], 0
    for f in parse_food(vals):
        hit = match_places(f["name"], [p for p in places if p["cat"] == "food"])
        if not hit:
            if match_places(f["name"], [p for p in places if p["cat"] == "stay"]):
                continue        # 숙소 조식·야식 등은 숙소 카드 그대로 둠
            unmatched.append({"slot": f["slot"], "name": f["name"]})
            continue
        p = by[hit[0]]
        note = sanitize(f["note_raw"])
        rt = parse_rating(f["rating"])
        before = (p.get("slot"), p.get("note"), p.get("rt"), p.get("booked"))
        p["slot"] = f["slot"]
        if note:
            p["note"] = note
        if rt:
            p["rt"] = {**p.get("rt", {}), **rt}
        if "예약완료" in f["note_raw"]:
            p["booked"] = True
        if before != (p.get("slot"), p.get("note"), p.get("rt"), p.get("booked")):
            updated += 1

    now = dt.datetime.now(KST).strftime("%Y-%m-%d %H:%M")
    sch["days"] = new_days
    sch["trip"]["synced"] = now
    sch["trip"]["source"] = f"구글 시트 「{data.get('title', '')}」 일정표 탭 ({now} 갱신)"
    pl["updated"] = now[:10]
    (dd / "schedule.json").write_text(json.dumps(sch, ensure_ascii=False, indent=1), encoding="utf-8")
    (dd / "places.json").write_text(json.dumps(pl, ensure_ascii=False, indent=1), encoding="utf-8")
    status = {"synced": now, "ok": True, "days": len(new_days), "rows": sum(len(d["rows"]) for d in new_days),
              "changed_rows": changed, "removed_rows": max(0, removed), "places_updated": updated,
              "auto_linked": auto, "unmatched": unmatched, "revisits": revisits(new_days, by)}
    (dd / "sync.json").write_text(json.dumps(status, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[{folder.name}] 날짜 {len(new_days)} · 칸 {status['rows']} (바뀐 칸 {changed}) · 장소 갱신 {updated} · 목록에 없는 가게 {len(unmatched)}")
    for a in auto:
        print(f"   새/바뀐 칸 {a['day']} {a['h']}시 → {a['ids'] or '연결 없음'} | {a['text'][:50]}")
    for u in unmatched:
        print(f"   장소 목록에 없음: {u['slot']} {u['name']}")
    for v in status["revisits"]:
        print(f"   ⚠️ {v['day']} 동선이 {v['name']} › {v['via']} › {v['name']}로 되돌아옴: {v['route']}")
    return status


def fetch(url: str) -> dict:
    import requests
    last = None
    for i in range(3):
        try:
            r = requests.get(url, timeout=60, allow_redirects=True)
            r.raise_for_status()
            return r.json()
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(5 * (i + 1))
    raise SystemExit(f"시트를 받지 못했습니다: {last}")


def env_name(folder: str) -> str:
    return "TRIP_SHEET_" + re.sub(r"[^A-Z0-9]", "_", folder.upper())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", help="받아 둔 JSON으로 시험")
    ap.add_argument("trips", nargs="*")
    a = ap.parse_args()
    folders = [d for d in sorted(ROOT.iterdir()) if (d / "data" / "schedule.json").exists()]
    if a.trips:
        folders = [d for d in folders if d.name in a.trips]
    done = 0
    for d in folders:
        if a.file:
            data = json.loads(Path(a.file).read_text(encoding="utf-8"))
        else:
            url = os.environ.get(env_name(d.name))
            if not url:
                print(f"[{d.name}] {env_name(d.name)} 가 없어 건너뜀")
                continue
            data = fetch(url)
        sync_trip(d, data)
        done += 1
    if not done:
        sys.exit("갱신한 여행이 없습니다. 저장소 Secret(TRIP_SHEET_<여행 폴더>)을 확인하세요.")


if __name__ == "__main__":
    main()
