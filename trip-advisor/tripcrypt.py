#!/usr/bin/env python3
"""여행 자료 암호화 (portfolio-dashboard 매매일지와 같은 방식).

공개 저장소·Pages에는 암호문만 올리고, 페이지가 브라우저 안에서 비밀번호로 풉니다.
형식: {"v":1,"kdf":"pbkdf2-sha256","iter":200000,"gz":1,"salt","nonce","ct","tag"} (base64)
  - 키: PBKDF2-SHA256(비밀번호, salt, 20만 회) 64바이트 → 앞 32 = 암호 키, 뒤 32 = 검증 키
  - 암호: HMAC-SHA256(암호 키, nonce‖블록번호 4바이트) 키 스트림과 XOR (gzip 압축한 평문)
  - 검증: tag = HMAC-SHA256(검증 키, nonce‖ct)
  - salt·nonce는 평문과 비밀번호에서 정해서, 자료가 그대로면 암호문도 그대로 (바뀐 게 없으면 커밋 안 함)

비밀번호는 환경변수 TRIP_PASSWORD (Actions에서는 저장소 Secret).

    TRIP_PASSWORD=… python3 trip-advisor/tripcrypt.py unpack   # <여행>/data.enc.json → <여행>/data/*.json (평문, 커밋 안 됨)
    (data/*.json 고치기 · sync_sheet.py)
    TRIP_PASSWORD=… python3 trip-advisor/build.py              # 다시 암호화 + index.html
"""
from __future__ import annotations

import base64
import gzip
import hashlib
import hmac
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ITER = 200_000
FILES = ("schedule", "places", "sync")   # <여행>/data/<이름>.json


def password() -> str:
    pw = os.environ.get("TRIP_PASSWORD", "")
    if not pw:
        raise SystemExit("환경변수 TRIP_PASSWORD(여행 페이지 비밀번호)가 없습니다. "
                         "Actions라면 저장소 Settings → Secrets → Actions 에 TRIP_PASSWORD 를 넣으세요.")
    return pw


def _stream(key: bytes, nonce: bytes, n: int) -> bytes:
    out = bytearray()
    i = 0
    while len(out) < n:
        out += hmac.new(key, nonce + i.to_bytes(4, "big"), hashlib.sha256).digest()
        i += 1
    return bytes(out[:n])


def _keys(pw: str, salt: bytes, it: int) -> tuple[bytes, bytes]:
    bits = hashlib.pbkdf2_hmac("sha256", pw.encode("utf-8"), salt, it, 64)
    return bits[:32], bits[32:]


def encrypt(obj, pw: str) -> dict:
    raw = json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    seed = hmac.new(pw.encode("utf-8"), raw, hashlib.sha256).digest()
    salt, nonce = seed[:16], seed[16:32]
    ek, mk = _keys(pw, salt, ITER)
    pt = gzip.compress(raw, mtime=0)
    ct = bytes(a ^ b for a, b in zip(pt, _stream(ek, nonce, len(pt))))
    tag = hmac.new(mk, nonce + ct, hashlib.sha256).digest()
    b = lambda x: base64.b64encode(x).decode()  # noqa: E731
    return {"v": 1, "kdf": "pbkdf2-sha256", "iter": ITER, "gz": 1,
            "salt": b(salt), "nonce": b(nonce), "ct": b(ct), "tag": b(tag)}


def decrypt(j: dict, pw: str):
    d = base64.b64decode
    salt, nonce, ct, tag = d(j["salt"]), d(j["nonce"]), d(j["ct"]), d(j["tag"])
    ek, mk = _keys(pw, salt, j["iter"])
    if not hmac.compare_digest(hmac.new(mk, nonce + ct, hashlib.sha256).digest(), tag):
        raise SystemExit("비밀번호가 맞지 않습니다 (TRIP_PASSWORD 확인).")
    pt = bytes(a ^ b for a, b in zip(ct, _stream(ek, nonce, len(ct))))
    return json.loads(gzip.decompress(pt) if j.get("gz") else pt)


def trip_dirs():
    return [d for d in sorted(ROOT.iterdir()) if d.is_dir() and ((d / "data.enc.json").exists() or (d / "data" / "schedule.json").exists())]


def unpack(pw: str) -> None:
    """data.enc.json → data/*.json. 암호문이 아직 없는 여행(처음 전환)은 들어 있는 평문을 그대로 씀."""
    for d in trip_dirs():
        enc = d / "data.enc.json"
        if not enc.exists():
            print(f"[{d.name}] data.enc.json 없음 → data/ 평문 그대로 사용 (이번 빌드에서 암호화)")
            continue
        obj = decrypt(json.loads(enc.read_text(encoding="utf-8")), pw)
        (d / "data").mkdir(exist_ok=True)
        for k in FILES:
            if k in obj:
                (d / "data" / f"{k}.json").write_text(json.dumps(obj[k], ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"[{d.name}] 풀기 완료 → {d.name}/data/")


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "unpack":
        unpack(password())
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
