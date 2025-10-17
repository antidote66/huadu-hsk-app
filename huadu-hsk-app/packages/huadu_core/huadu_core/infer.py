import json, os
import jieba
from .features import extract_basic_features

DATASETS_DIR_CANDIDATES = [
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "datasets")),
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "datasets")),
]

def _default_hsk_path():
    for d in DATASETS_DIR_CANDIDATES:
        p = os.path.join(d, "hsk_json.json")
        if os.path.exists(p):
            return p
        p2 = os.path.join(d, "hsk.json")
        if os.path.exists(p2):
            return p2
    return None

class HuaduHeuristicScorer:
    """
    启发式评分器，支持加载 HSK 词表并基于分词计算 HSK 占比。
    分值区间：300 ~ 1500。
    """
    def __init__(self, hsk_json_path: str | None = None):
        if hsk_json_path is None:
            hsk_json_path = _default_hsk_path()
        self.hsk_map = {}
        if hsk_json_path and os.path.exists(hsk_json_path):
            try:
                with open(hsk_json_path, "r", encoding="utf-8") as f:
                    self.hsk_map = json.load(f)
                # 兼容不同格式：可能是 {词: 等级} 或 [{word, level}]
                if isinstance(self.hsk_map, list):
                    conv = {}
                    for it in self.hsk_map:
                        w = it.get("word") or it.get("词") or it.get("hanzi") or ""
                        lvl = it.get("level") or it.get("等级") or it.get("hsk") or 7
                        if w:
                            conv[w] = int(lvl) if str(lvl).isdigit() else 7
                    self.hsk_map = conv
            except Exception as e:
                print("⚠️ 加载 HSK 词表失败：", e)
                self.hsk_map = {}

    def _compute_hsk_ratio(self, tokens):
        basic, mid, high = 0, 0, 0
        for t in tokens:
            lvl = self.hsk_map.get(t, 7)  # 未知视为7
            if lvl <= 3:
                basic += 1
            elif lvl <= 5:
                mid += 1
            else:
                high += 1
        total = len(tokens) or 1
        return {"basic": basic / total, "mid": mid / total, "high": high / total}

    def score(self, text: str):
        feat = extract_basic_features(text)
        tokens = [w for w in jieba.lcut(text) if w.strip()]

        if self.hsk_map:
            hsk_ratio = self._compute_hsk_ratio(tokens)
        else:
            hsk_ratio = {"basic": 0.5, "mid": 0.3, "high": 0.2}

        base = 300
        score = base
        score += feat["avg_sent_len_char"] * 15
        score += feat["idiom_density"] * 200
        score += hsk_ratio["high"] * 600
        score += hsk_ratio["mid"] * 300
        score -= hsk_ratio["basic"] * 100
        score = max(300, min(score, 1500))

        if score < 450: level = 1
        elif score < 650: level = 2
        elif score < 900: level = 3
        elif score < 1200: level = 4
        else: level = 5

        explain = {
            "hsk_ratio": hsk_ratio,
            "avg_sent_len_char": feat["avg_sent_len_char"],
            "idiom_density": feat["idiom_density"],
            "connectives": feat.get("connectives", {}),
            "hsk_enabled": bool(self.hsk_map)
        }

        return {"score": round(score, 1), "level": level, "explain": explain}
