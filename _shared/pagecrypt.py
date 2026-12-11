"""리서치 페이지 암호화 공통 (고교 진학 등). 형식은 portfolio-data 매매일지·trip-advisor 와 같음.

{"v":1,"kdf":"pbkdf2-sha256","iter":200000,"gz":1,"salt","nonce","ct","tag"} (base64)
  - 키: PBKDF2-SHA256(비밀번호, salt, 20만 회) 64바이트 → 앞 32 = 암호 키, 뒤 32 = 검증 키
  - 암호: HMAC-SHA256(암호 키, nonce‖블록번호 4바이트) 키 스트림과 XOR (gzip 압축한 평문)
  - 검증: tag = HMAC-SHA256(검증 키, nonce‖ct)
  - salt·nonce 는 평문과 비밀번호에서 정해서, 자료가 그대로면 암호문도 그대로 (바뀐 게 없으면 커밋 안 함)
브라우저 쪽 풀기: shared/lock.js

비밀번호는 포트폴리오 매매일지(JOURNAL_PASSWORD)와 같은 것. check_journal() 이 research journal 브랜치의
journal.enc.json 을 그 비밀번호로 검증해서, 다른 비밀번호로 잠그는 실수를 막습니다.
"""
from __future__ import annotations

import base64
import gzip
import hashlib
import hmac
import json
import os
import time
import urllib.request

ITER = 200_000
JOURNAL_URL = "https://raw.githubusercontent.com/{repo}/journal/journal.enc.json"


def password() -> str:
    pw = os.environ.get("PAGE_PASSWORD", "")
    if not pw:
        raise SystemExit("환경변수 PAGE_PASSWORD(포트폴리오 매매일지와 같은 비밀번호)가 없습니다. "
                         "Actions라면 research 저장소 Settings → Secrets → Actions 에 JOURNAL_PASSWORD 를 넣으세요 "
                         "(portfolio-data 의 JOURNAL_PASSWORD 와 같은 값).")
    return pw


def _keys(pw: str, salt: bytes, it: int) -> tuple[bytes, bytes]:
    bits = hashlib.pbkdf2_hmac("sha256", pw.encode("utf-8"), salt, it, 64)
    return bits[:32], bits[32:]


def _stream(key: bytes, nonce: bytes, n: int) -> bytes:
    out = bytearray()
    i = 0
    while len(out) < n:
        out += hmac.new(key, nonce + i.to_bytes(4, "big"), hashlib.sha256).digest()
        i += 1
    return bytes(out[:n])


def encrypt_bytes(raw: bytes, pw: str) -> dict:
    seed = hmac.new(pw.encode("utf-8"), raw, hashlib.sha256).digest()
    salt, nonce = seed[:16], seed[16:32]
    ek, mk = _keys(pw, salt, ITER)
    pt = gzip.compress(raw, mtime=0)
    ct = bytes(a ^ b for a, b in zip(pt, _stream(ek, nonce, len(pt))))
    tag = hmac.new(mk, nonce + ct, hashlib.sha256).digest()
    b = lambda x: base64.b64encode(x).decode()  # noqa: E731
    return {"v": 1, "kdf": "pbkdf2-sha256", "iter": ITER, "gz": 1,
            "salt": b(salt), "nonce": b(nonce), "ct": b(ct), "tag": b(tag)}


def verify(j: dict, pw: str) -> bool:
    d = base64.b64decode
    _, mk = _keys(pw, d(j["salt"]), j["iter"])
    return hmac.compare_digest(hmac.new(mk, d(j["nonce"]) + d(j["ct"]), hashlib.sha256).digest(), d(j["tag"]))


def decrypt_bytes(j: dict, pw: str) -> bytes:
    d = base64.b64decode
    salt, nonce, ct, tag = d(j["salt"]), d(j["nonce"]), d(j["ct"]), d(j["tag"])
    ek, mk = _keys(pw, salt, j["iter"])
    if not hmac.compare_digest(hmac.new(mk, nonce + ct, hashlib.sha256).digest(), tag):
        raise SystemExit("비밀번호가 맞지 않습니다 (PAGE_PASSWORD 확인).")
    pt = bytes(a ^ b for a, b in zip(ct, _stream(ek, nonce, len(ct))))
    return gzip.decompress(pt) if j.get("gz") else pt


def check_journal(pw: str) -> None:
    """포트폴리오 매매일지 암호문이 이 비밀번호로 풀리는지 확인.
    Actions 에서는 못 받아 오면 멈춤(다른 비밀번호로 잠그지 않도록), 로컬에서는 경고만."""
    repo = os.environ.get("GITHUB_REPOSITORY", "hanlimy-sinkbig/research")
    err = None
    for i in range(3):
        try:
            with urllib.request.urlopen(JOURNAL_URL.format(repo=repo), timeout=20) as r:
                j = json.load(r)
            break
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(5 * (i + 1) if os.environ.get("GITHUB_ACTIONS") else 0)
    else:
        if os.environ.get("GITHUB_ACTIONS"):
            raise SystemExit(f"[중단] 매매일지 암호문을 받지 못해 비밀번호가 같은지 확인하지 못했습니다: {err} — 잠시 뒤 다시 실행하세요.")
        print(f"::warning::매매일지 암호문을 받지 못해 비밀번호가 같은지 확인하지 못했습니다: {err}", flush=True)
        return
    if not verify(j, pw):
        raise SystemExit("[중단] 이 비밀번호로는 포트폴리오 매매일지가 풀리지 않습니다. 같은 비밀번호로 잠그려면 "
                         "research 저장소 Settings → Secrets → Actions 에 JOURNAL_PASSWORD 를 "
                         "portfolio-data 의 JOURNAL_PASSWORD 와 같은 값으로 넣어 주세요.")
    print("비밀번호 확인: 포트폴리오 매매일지와 같음", flush=True)
