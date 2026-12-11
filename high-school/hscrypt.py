#!/usr/bin/env python3
"""고교 진학 가이드 잠금 — 페이지와 자료를 통째로 암호화 (2026-12).

공개 저장소·Pages 에는 잠금 화면(index.html)과 암호문(page.enc.json)만 올립니다.
page.enc.json 안: page.html(페이지 전체) + curated.json · schools.json · status.json · competition.json
index.html 이 비밀번호로 풀어 page.html 을 그대로 띄우고, 페이지는 자료를 같은 암호문에서 읽습니다.
비밀번호는 포트폴리오 매매일지와 같은 것 (환경변수 PAGE_PASSWORD, Actions 에서는 Secret JOURNAL_PASSWORD).

    PAGE_PASSWORD=… python3 high-school/hscrypt.py unpack   # page.enc.json → page.html·*.json (평문, 커밋 안 됨)
    (page.html · curated.json 고치기, update.py 실행 등)
    PAGE_PASSWORD=… python3 high-school/hscrypt.py pack     # 다시 암호화 → page.enc.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_shared"))
import pagecrypt  # noqa: E402

ENC = HERE / "page.enc.json"
JSONS = ("curated.json", "schools.json", "status.json", "competition.json")


def unpack(pw: str) -> None:
    if not ENC.exists():   # 처음 전환: 저장소에 있던 평문을 그대로 씀
        print("page.enc.json 없음 → 들어 있는 평문(page.html·*.json) 그대로 사용 (이번 pack 에서 암호화)")
        return
    obj = json.loads(pagecrypt.decrypt_bytes(json.loads(ENC.read_text(encoding="utf-8")), pw))
    (HERE / "page.html").write_text(obj["page.html"], encoding="utf-8")
    for f in JSONS:
        if obj.get(f) is not None:
            (HERE / f).write_text(json.dumps(obj[f], ensure_ascii=False, indent=1), encoding="utf-8")
    print("풀기 완료 → high-school/page.html · " + " · ".join(f for f in JSONS if obj.get(f) is not None))


def pack(pw: str) -> None:
    obj = {"page.html": (HERE / "page.html").read_text(encoding="utf-8")}
    for f in JSONS:
        p = HERE / f
        obj[f] = json.loads(p.read_text(encoding="utf-8")) if p.exists() else None
    raw = json.dumps(obj, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode("utf-8")
    ENC.write_text(json.dumps(pagecrypt.encrypt_bytes(raw, pw), separators=(",", ":")), encoding="utf-8")
    print(f"암호화 완료 → high-school/page.enc.json ({ENC.stat().st_size:,} bytes)")


def main() -> None:
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd not in ("unpack", "pack", "check"):
        raise SystemExit(__doc__)
    pw = pagecrypt.password()
    pagecrypt.check_journal(pw)
    if cmd == "unpack":
        unpack(pw)
    elif cmd == "pack":
        pack(pw)


if __name__ == "__main__":
    main()
