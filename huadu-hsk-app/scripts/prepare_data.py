#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
说明：本脚本在你本地或服务器运行，用于自动下载公开语料（HSK词表、成语、常用词频、中文维基样本）。
运行方式：
    python scripts/prepare_data.py
文件会输出到 datasets/ 目录。
"""
import os, json, pathlib, urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / "datasets"
DATA.mkdir(parents=True, exist_ok=True)

def download(url, to_path):
    print(f"↓ downloading: {url}")
    urllib.request.urlretrieve(url, to_path)
    print(f"✓ saved to: {to_path}")

def main():
    resources = {
        "hsk_json": "https://raw.githubusercontent.com/iamxiaodong/hsk-words/master/hsk.json",
        "idiom_json": "https://raw.githubusercontent.com/pwxcoo/chinese-xinhua/master/data/idiom.json",
        "char_freq": "https://raw.githubusercontent.com/pepebecker/chinese-simplified-character-frequency/master/charfreq.json",
        "wiki_sample": "https://raw.githubusercontent.com/brightmart/nlp_chinese_corpus/master/README.md"
    }
    outfiles = {}
    for name, url in resources.items():
        out = DATA / (f"{name}.json" if url.endswith(".json") else f"{name}.txt")
        download(url, out)
        outfiles[name] = str(out)

    print("\nAll done. Files:")
    for k, v in outfiles.items():
        print("-", k, "->", v)

if __name__ == "__main__":
    main()
