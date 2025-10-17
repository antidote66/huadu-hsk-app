"""
训练一个轻量 XGBoost 回归模型，将文本特征映射到华读指数（300-1500）。
输入：datasets/train.csv，包含两列：text, label（数值，建议300~1500）
输出：models/huadu_xgb.json
"""
from __future__ import annotations
import os, pathlib, csv, numpy as np, xgboost as xgb
from .vectorizer import vectorize, FEATURE_NAMES

ROOT = pathlib.Path(__file__).resolve().parents[3]
DATA = ROOT / "datasets"
MODEL_DIR = ROOT / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)

def load_csv(path: pathlib.Path):
    texts, y = [], []
    with open(path, "r", encoding="utf-8") as f:
        r = csv.DictReader(f)
        for row in r:
            t = (row.get("text") or "").strip()
            if not t: continue
            try:
                label = float(row.get("label", ""))
            except:
                continue
            texts.append(t)
            y.append(label)
    return texts, np.array(y, dtype=float)

def main():
    train_file = DATA / "train.csv"
    if not train_file.exists():
        raise SystemExit(f"未找到 {train_file}，请先准备包含 text,label 两列的CSV。")
    texts, y = load_csv(train_file)
    X = []
    for t in texts:
        x, _ = vectorize(t)
        X.append(x[0])
    X = np.array(X, dtype=float)
    model = xgb.XGBRegressor(
        n_estimators=200,
        max_depth=4,
        learning_rate=0.08,
        subsample=0.9,
        colsample_bytree=0.9,
        reg_lambda=1.0
    )
    model.fit(X, y)
    model.save_model(MODEL_DIR / "huadu_xgb.json")
    print("✓ 模型已保存到", MODEL_DIR / "huadu_xgb.json")

if __name__ == "__main__":
    main()
