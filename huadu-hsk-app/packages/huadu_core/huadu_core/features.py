import re
import jieba
from typing import List, Dict

# --- 连接词词典（可扩展） ---
CONNECTIVES = {
    "causal": ["因为", "因此", "所以", "由于", "致使"],
    "adversative": ["但是", "然而", "不过", "却"],
    "additive": ["并且", "而且", "此外", "同时"]
}

# --- 分句规则 ---
SENT_SPLIT = re.compile(r"[。！？!?；;]\s*")

def split_sentences(text: str) -> List[str]:
    text = text.strip()
    sents = SENT_SPLIT.split(text)
    return [s for s in sents if s]

def tokenize(text: str) -> List[str]:
    return [w for w in jieba.lcut(text) if w.strip()]

def type_token_ratio(tokens: List[str]) -> float:
    if not tokens:
        return 0.0
    return len(set(tokens)) / len(tokens)

def count_connectives(text: str) -> Dict[str, int]:
    res = {}
    for k, words in CONNECTIVES.items():
        res[k] = sum(text.count(w) for w in words)
    return res

def avg_sentence_length(sents: List[str], tokens_by_sent: List[List[str]]):
    if not sents:
        return 0.0, 0.0
    char_lens = [len(s) for s in sents]
    token_lens = [len(t) for t in tokens_by_sent]
    return sum(char_lens)/len(char_lens), sum(token_lens)/len(token_lens)

def extract_basic_features(text: str):
    """
    返回基础特征，用于后续建模或启发式评分。
    """
    sents = split_sentences(text)
    tokens = tokenize(text)
    tokens_by_sent = [tokenize(s) for s in sents]

    feat = {}
    feat["ttr"] = type_token_ratio(tokens)
    feat["connectives"] = count_connectives(text)

    char_avg, token_avg = avg_sentence_length(sents, tokens_by_sent)
    feat["avg_sent_len_char"] = char_avg
    feat["avg_sent_len_token"] = token_avg

    # 粗略估算：将四字词近似视为成语
    feat["idiom_density"] = sum(1 for t in tokens if len(t) == 4) / (len(tokens) or 1)

    # HSK 占比暂时留空（等集成词表后填充）
    feat["hsk_ratio"] = {}

    return feat
