#!/usr/bin/env python3
"""trip-advisor/index.html 생성기.

여행마다 폴더(<여행>/data/schedule.json, places.json, sync.json — 평문, 커밋 안 됨)를 두고 실행하면
  - <여행>/data.enc.json : 그 여행 자료를 암호화해 저장 (다음 갱신 때 tripcrypt.py unpack 으로 풂)
  - <여행>/sync.json     : 마지막 갱신 시각만 (페이지가 갱신 반영을 기다릴 때 읽음)
  - index.html           : template.html에 모든 여행 자료를 암호화해 넣음 (페이지에서 비밀번호로 풂)
여행 폴더가 늘면 탭이 늘어납니다. 비밀번호는 환경변수 TRIP_PASSWORD (tripcrypt.py 참고).

    TRIP_PASSWORD=… python3 trip-advisor/build.py
"""
import json
from pathlib import Path

from tripcrypt import encrypt, password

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
            sy = d / "data" / "sync.json"
            sync = json.loads(sy.read_text(encoding="utf-8")) if sy.exists() else None
            trips[schedule["trip"]["key"]] = {"dir": d, "schedule": schedule, "places": places, "sync": sync}
    return trips


def dump(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def main():
    pw = password()
    trips = load_trips()
    if not trips:
        raise SystemExit("여행 자료가 없습니다. 먼저 TRIP_PASSWORD=… python3 trip-advisor/tripcrypt.py unpack")
    for t in trips.values():
        d = t.pop("dir")
        (d / "data.enc.json").write_text(dump(encrypt(t, pw)) + "\n", encoding="utf-8")
        stamp = {"synced": (t["sync"] or {}).get("synced") or t["schedule"]["trip"].get("synced")}
        (d / "sync.json").write_text(dump(stamp) + "\n", encoding="utf-8")
    html = (ROOT / "template.html").read_text(encoding="utf-8")
    data = dump(encrypt(trips, pw)).replace("</", "<\\/")
    (ROOT / "index.html").write_text(html.replace("/*__TRIPS__*/", data), encoding="utf-8")
    print(f"index.html 생성(암호화): 여행 {len(trips)}개")


if __name__ == "__main__":
    main()
