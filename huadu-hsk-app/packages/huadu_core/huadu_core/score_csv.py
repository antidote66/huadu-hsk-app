"""
批量评分：读取 datasets/to_score.csv（text 列），输出 datasets/scored.csv（新增 score, level）
"""
import csv, pathlib, json
from .infer import HuaduHeuristicScorer

ROOT = pathlib.Path(__file__).resolve().parents[3]
DATA = ROOT / "datasets"

def main():
    inp = DATA / "to_score.csv"
    out = DATA / "scored.csv"
    if not inp.exists():
        raise SystemExit(f"未找到 {inp}，请先在 datasets/ 放入 to_score.csv（text 列）。")
    scorer = HuaduHeuristicScorer()
    rows = []
    with open(inp, "r", encoding="utf-8") as f:
        r = csv.DictReader(f)
        for row in r:
            text = row.get("text","")
            if not text: continue
            res = scorer.score(text)
            row["score"] = res["score"]
            row["level"] = res["level"]
            rows.append(row)
    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print("✓ 批量评分完成，结果保存在", out)

if __name__ == "__main__":
    main()
