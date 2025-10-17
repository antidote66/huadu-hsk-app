import sys, os, random
from fastapi import FastAPI
from pydantic import BaseModel

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PKG_DIR = os.path.abspath(os.path.join(CURRENT_DIR, "..", "..", "packages"))
if PKG_DIR not in sys.path:
    sys.path.append(PKG_DIR)

from huadu_core.huadu_core.infer import HuaduHeuristicScorer, _default_hsk_path

app = FastAPI(title="Huadu Chinese Reading API", version="0.3")

hsk_path = _default_hsk_path()
scorer = HuaduHeuristicScorer(hsk_json_path=hsk_path)

class ScoreRequest(BaseModel):
    text: str
    meta: dict | None = None

@app.get("/")
def root():
    return {"message": "Huadu API is running. Use POST /score, /score_batch, /recommend, /practice", "hsk_loaded": bool(hsk_path)}

@app.post("/score")
def score_text(req: ScoreRequest):
    result = scorer.score(req.text)
    return {
        "input_length": len(req.text),
        "score": result["score"],
        "level": result["level"],
        "explain": result["explain"]
    }

class BatchItem(BaseModel):
    text: str

class BatchReq(BaseModel):
    items: list[BatchItem]

@app.post("/score_batch")
def score_batch(req: BatchReq):
    out = []
    for item in req.items:
        r = scorer.score(item.text)
        out.append({"text": item.text[:40], "score": r["score"], "level": r["level"]})
    return {"results": out, "count": len(out)}

@app.post("/recommend")
def recommend(req: ScoreRequest):
    r = scorer.score(req.text)
    lvl = r["level"]
    pool = {
        1: ["小学科普：四季变化", "校园记事：我的一天", "绘本短文：小猫钓鱼"],
        2: ["科普：为什么天会下雨", "人物：司马光砸缸", "故事：小鹿过河"],
        3: ["科技：手机是怎么识别人脸的", "历史：郑和下西洋", "地理：黄河与长江"],
        4: ["观察：城市交通的系统", "议论：效率与公平", "科技：电动车的电池"],
        5: ["社论：数字经济的边界", "历史评论：从甲午看近代化", "科普长文：人工智能与社会"]
    }
    return {"level": lvl, "candidates": pool.get(lvl, pool[3])}

@app.post("/practice")
def practice(req: ScoreRequest):
    r = scorer.score(req.text)
    words = list(set([w for w in req.text if w.strip()]))[:8]
    random.shuffle(words)
    blanks = words[:3]
    stem = req.text
    for b in blanks:
        stem = stem.replace(b, "＿", 1)
    options = words[:6]
    random.shuffle(options)
    return {"level": r["level"], "stem": stem[:200], "options": options, "answers": blanks}
