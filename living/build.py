"""생활정보 페이지 자료 다시 넣기

living/index.html 은 동네별 자료(<동네>/data/*.json)를 페이지 안 `const AREAS = {...};` 한 줄에 담고 있습니다.
json 을 고친 뒤 이 스크립트를 실행하면 그 한 줄만 새 자료로 바꿉니다(디자인·스크립트는 그대로).

사용
    python living/build.py            json → index.html 반영
    python living/build.py --check    반영이 안 된 자료가 있으면 알려 주고 1로 종료(고치지 않음)

동네 추가: living/<동네>/data/ 에 json 을 넣고, living/<동네>/page.json 에
    {"tab": "탭 이름", "title": "제목", "home": "집 이름", "homefull": "집 주소 설명"}
을 두면 탭이 하나 더 생깁니다. 이미 있는 동네의 탭 정보는 index.html 에 든 것을 그대로 씁니다.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAGE = HERE / "index.html"
MARK = "const AREAS = "
# 페이지 안 분류 키 → json 파일 이름 (순서 = 분류 탭 순서)
SETS = [("fav", "favorites"), ("hair", "hair-salons"), ("laundry", "laundry"), ("mart", "mart"),
        ("restaurant", "restaurant"), ("cafe", "cafe"), ("pharmacy", "pharmacy"), ("clinic", "clinic"), ("bank", "bank")]


def main(argv=None) -> int:
    check = "--check" in (argv if argv is not None else sys.argv[1:])
    html = PAGE.read_text(encoding="utf-8")
    i = html.index(MARK) + len(MARK)
    old, n = json.JSONDecoder().raw_decode(html[i:])
    areas = {}
    keys = list(old) + sorted(p.parent.name for p in HERE.glob("*/page.json") if p.parent.name not in old)
    for key in keys:
        pj = HERE / key / "page.json"
        page = json.loads(pj.read_text(encoding="utf-8")) if pj.exists() else old[key]["page"]
        page["key"] = key
        sets = {}
        for k, name in SETS:
            f = HERE / key / "data" / f"{name}.json"
            if f.exists():
                sets[k] = json.loads(f.read_text(encoding="utf-8"))
        if not sets:
            print(f"[living] {key}: data/*.json 이 없어 건너뜀")
            continue
        areas[key] = {"page": page, "sets": sets}
    new = json.dumps(areas, ensure_ascii=False).replace("</", "<\\/")
    if new == html[i:i + n]:
        print("[living] 바뀐 자료 없음")
        return 0
    if check:
        print("[living] json 과 index.html 이 다릅니다 → python living/build.py 실행 필요")
        return 1
    PAGE.write_text(html[:i] + new + html[i + n:], encoding="utf-8")
    print(f"[living] index.html 갱신: {', '.join(f'{k} {sum(len(s.get('salons', [])) for s in v['sets'].values())}곳' for k, v in areas.items())}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
