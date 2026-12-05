#!/usr/bin/env python3
"""trip-advisor/index.html 생성기.

여행마다 폴더(<여행>/data/schedule.json, places.json)를 두고 이 스크립트를 실행하면
template.html에 모든 여행 데이터를 넣어 index.html을 만듭니다. 여행 폴더가 늘면 탭이 늘어납니다.

    python3 trip-advisor/build.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def load_trips():
    trips = {}
    for d in sorted(ROOT.iterdir()):
        sch, pl = d / "data" / "schedule.json", d / "data" / "places.json"
        if d.is_dir() and sch.exists() and pl.exists():
            schedule = json.loads(sch.read_text(encoding="utf-8"))
            places = json.loads(pl.read_text(encoding="utf-8"))
            ids = {p["id"] for p in places["places"]}
            missing = sorted({i for day in schedule["days"] for r in day["rows"] for i in r.get("ids", []) if i not in ids})
            if missing:
                raise SystemExit(f"{d.name}: 일정표에 있는데 places.json에 없는 장소 {missing}")
            trips[schedule["trip"]["key"]] = {"schedule": schedule, "places": places}
    return trips


def main():
    trips = load_trips()
    html = (ROOT / "template.html").read_text(encoding="utf-8")
    data = json.dumps(trips, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    (ROOT / "index.html").write_text(html.replace("/*__TRIPS__*/", data), encoding="utf-8")
    print(f"index.html 생성: 여행 {len(trips)}개 ({', '.join(trips)})")


if __name__ == "__main__":
    main()
