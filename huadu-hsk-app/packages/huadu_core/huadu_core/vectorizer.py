from __future__ import annotations
import json
import numpy as np
from .features import extract_basic_features

FEATURE_NAMES = [
    "ttr",
    "avg_sent_len_char",
    "avg_sent_len_token",
    "idiom_density",
    "conn_causal",
    "conn_adversative",
    "conn_additive"
]

def _flatten_connectives(conn: dict) -> tuple[float,float,float]:
    return float(conn.get("causal",0)), float(conn.get("adversative",0)), float(conn.get("additive",0))

def vectorize(text: str) -> tuple[np.ndarray, dict]:
    f = extract_basic_features(text)
    c = _flatten_connectives(f.get("connectives", {}))
    x = np.array([
        f.get("ttr",0.0),
        f.get("avg_sent_len_char",0.0),
        f.get("avg_sent_len_token",0.0),
        f.get("idiom_density",0.0),
        c[0], c[1], c[2]
    ], dtype=float).reshape(1, -1)
    return x, f
