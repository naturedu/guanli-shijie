"""Offline lookup in the two public indexes. Python 3.9+, standard library only."""
import argparse
import csv
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]


def read_rows(file):
    with (ROOT / "data" / file).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def normalize(text):
    return "".join(text.split()).casefold()


def query(term, exact=True):
    q = normalize(term)
    if not q:
        raise ValueError("请输入非空姓名或主题")
    roster = read_rows("acknowledgements-2025.csv")
    people = {normalize(row["姓名"]): row for row in roster}
    papers = []
    for r in read_rows("papers.csv"):
        if exact:
            match = q in [normalize(x) for x in r["作者"].split("、")]
        else:
            match = any(q in normalize(r[k]) for k in ("题名", "方法或视角", "对读问题", "年份"))
        if match:
            papers.append(r)
    targets = [q] if exact else list(dict.fromkeys(
        normalize(x) for r in papers for x in r["作者"].split("、")
    ))
    return [people[k] for k in targets if k in people], papers


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="查询《管理世界》年度致谢姓名及论文选读")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--name", help="完全匹配致谢姓名与作者名，忽略空格")
    group.add_argument("--topic", help="检索论文题名、方法、对读问题或年份")
    args = parser.parse_args()
    exact = args.name is not None
    try:
        names, papers = query(args.name if exact else args.topic, exact)
    except ValueError as exc:
        parser.error(str(exc))
    print("仅作同名比对，不能确认身份或具体稿件的匿名评审。")
    if not exact:
        print("以下致谢姓名仅取自命中论文的同名作者。")
    print(f"2025 年度致谢同名 {len(names)} 条，选读论文 {len(papers)} 篇。")
    if exact and not names:
        print("本次转录表未查到这一写法。")
    for n in names:
        print(f"{n['姓名']}　图{n['图']} 第{n['行']}行 第{n['列']}列　{n['校对']}")
    for p in papers:
        print(f"\n[{p['编号']}] {p['作者']}（{p['年份']}）《{p['题名']}》")
        print(f"{p['方法或视角']}　·　{p['材料']}　{p['来源']}")
        print("对读时可问　" + p['对读问题'])


if __name__ == "__main__":
    main()
