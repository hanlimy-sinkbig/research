#!/usr/bin/env python3
"""야구 분석 잠금 — 페이지와 자료를 통째로 암호화 (2026-12-12).

공개 저장소·Pages 에는 잠금 화면(index.html)과 암호문(page.enc.json)만 올립니다.
page.enc.json 안: page.html(페이지 전체) + stats.json(엑셀 기록)
비밀번호는 야구 분석 전용(포트폴리오·여행 계획과 다름). 환경변수 PAGE_PASSWORD 로 넘깁니다.

    PAGE_PASSWORD=… python3 baseball/bbcrypt.py unpack   # page.enc.json → page.html·stats.json (평문, 커밋 안 됨)
    (page.html · stats.json 고치기 — 풀어 둔 page.html 은 python3 -m http.server 로 바로 열어 볼 수 있음)
    PAGE_PASSWORD=… python3 baseball/bbcrypt.py pack     # 다시 암호화 → page.enc.json
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_shared"))
import pagecrypt  # noqa: E402

ENC = HERE / "page.enc.json"


def main() -> None:
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd not in ("unpack", "pack"):
        raise SystemExit(__doc__)
    pw = os.environ.get("PAGE_PASSWORD", "")
    if not pw:
        raise SystemExit("환경변수 PAGE_PASSWORD(야구 분석 비밀번호)가 없습니다.")
    if cmd == "unpack":
        obj = json.loads(pagecrypt.decrypt_bytes(json.loads(ENC.read_text(encoding="utf-8")), pw))
        (HERE / "page.html").write_text(obj["page.html"], encoding="utf-8")
        (HERE / "stats.json").write_text(json.dumps(obj["stats.json"], ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        print("풀기 완료 → baseball/page.html · stats.json")
    else:
        obj = {"page.html": (HERE / "page.html").read_text(encoding="utf-8"),
               "stats.json": json.loads((HERE / "stats.json").read_text(encoding="utf-8"))}
        raw = json.dumps(obj, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode("utf-8")
        ENC.write_text(json.dumps(pagecrypt.encrypt_bytes(raw, pw), separators=(",", ":")), encoding="utf-8")
        print(f"암호화 완료 → baseball/page.enc.json ({ENC.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
