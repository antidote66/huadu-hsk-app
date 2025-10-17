# 华读 · Huadu Chinese Reading Level App (MVP)

一个可以 `在线输入中文文本 → 返回华读指数 + 分级建议 + 词汇特征解释` 的 Web App  
- 前端：Vercel 自动部署（Next.js）  
- 后端：Railway 自动部署（FastAPI）  
- 移动端：Expo（React Native）扫码即用

## 快速部署
1) 将本项目上传到你的 GitHub 仓库（例如 huadu-hsk-app）
2) **后端**：在 Railway 新建项目 → 选择 GitHub → 选择 `apps/api` 目录 → 部署完成后复制 API 地址（如 `https://xxxxx.railway.app`）
3) **前端**：在 Vercel 新建项目 → 选择 GitHub → 选择 `apps/web` 目录 → 在 Vercel 环境变量中设置：
   - `NEXT_PUBLIC_API_URL` = 你的后端地址（例如 `https://xxxxx.railway.app`）
4) 打开前端网址，粘贴中文文本，点击评分。

## 目录结构
```
huadu-hsk-app/
 ├─ apps/web              → Next.js（前端，部署到 Vercel）
 ├─ apps/api              → FastAPI（后端，部署到 Railway）
 ├─ apps/mobile           → Expo（React Native 移动端）
 ├─ packages/huadu_core   → 特征提取 & 评分模型
 ├─ scripts/prepare_data.py → 自动抓取语料
 ├─ vercel.json           → 指定前端路径
 ├─ railway.json          → 指定 API 启动命令
```

---

## 训练一个轻量模型（可选）
准备 `datasets/train.csv`，包含两列：`text,label`（label 建议在 300~1500 区间）。然后：

```bash
# 进入 packages/huadu_core（或任意位置用 python -m 路径）
python -m huadu_core.train_xgb
```

模型会保存到 `models/huadu_xgb.json`。上线前端仍可使用启发式评分，训练模型是增强准确度的可选步骤。

## API 端点说明
- `POST /score`：单段文本评分
- `POST /score_batch`：批量评分（传 `{items: [{text: "..."}]}`）
- `POST /recommend`：根据当前文本难度返回同级阅读候选（静态示例，可接数据库）
- `POST /practice`：根据文本自动生成词汇填空题（占位版）

## 批量评分工具（命令行）
在 `datasets/` 放入 `to_score.csv`（至少包含 `text` 列），然后运行：
```bash
python -m huadu_core.score_csv
```


## 使用 HSK 词表（更准）
运行脚本下载公开 HSK 词表：
```bash
python scripts/prepare_data.py
```
脚本会把 `hsk_json.json` 或 `hsk.json` 放到 `datasets/`。API 会自动检测并加载。
如果成功加载，访问 `GET /` 将返回 `{"hsk_loaded": true}`。

