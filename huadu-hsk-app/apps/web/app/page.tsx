\"use client\";
import { useState } from "react";

type BatchResult = { text: string; score: number; level: number };

export default function Home() {
  const [text, setText] = useState("");
  const [result, setResult] = useState<any>(null);
  const [reco, setReco] = useState<string[] | null>(null);
  const [practice, setPractice] = useState<any>(null);
  const [batch, setBatch] = useState<BatchResult[] | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const api = process.env.NEXT_PUBLIC_API_URL;

  const checkApi = () => {
    if (!api) {
      setError("请在 Vercel 环境变量中设置 NEXT_PUBLIC_API_URL（指向 Railway 后端地址）");
      return false;
    }
    setError(null);
    return true;
  };

  const onScore = async () => {
    if (!checkApi()) return;
    if (!text.trim()) return;
    setLoading(true);
    setReco(null);
    setPractice(null);
    try {
      const r = await fetch(api + "/score", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text })
      });
      const json = await r.json();
      setResult(json);
    } catch (e:any) {
      setError(e?.message || "评分失败");
    } finally {
      setLoading(false);
    }
  };

  const onRecommend = async () => {
    if (!checkApi()) return;
    if (!text.trim()) return;
    setLoading(true);
    try {
      const r = await fetch(api + "/recommend", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text })
      });
      const json = await r.json();
      setReco(json.candidates);
    } catch (e:any) {
      setError(e?.message || "获取推荐失败");
    } finally {
      setLoading(false);
    }
  };

  const onPractice = async () => {
    if (!checkApi()) return;
    if (!text.trim()) return;
    setLoading(true);
    try {
      const r = await fetch(api + "/practice", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text })
      });
      const json = await r.json();
      setPractice(json);
    } catch (e:any) {
      setError(e?.message || "生成练习失败");
    } finally {
      setLoading(false);
    }
  };

  const parseCSV = async (file: File): Promise<string[]> => {
    const txt = await file.text();
    const lines = txt.split(/\r?\n/).filter(Boolean);
    const header = lines[0].split(",").map(s => s.trim());
    const textIdx = header.findIndex(h => h.toLowerCase() === "text");
    if (textIdx === -1) throw new Error("CSV 首行需包含 text 列");
    const rows: string[] = [];
    for (let i=1;i<lines.length;i++) {
      const cols = lines[i].split(",");
      if (cols[textIdx]) rows.push(cols[textIdx]);
    }
    return rows;
  };

  const onUploadCSV = async (e: React.ChangeEvent<HTMLInputElement>) => {
    if (!checkApi()) return;
    const file = e.target.files?.[0];
    if (!file) return;
    setLoading(true);
    setBatch(null);
    try {
      const texts = await parseCSV(file);
      const items = texts.slice(0, 100).map(t => ({ text: t })); // 限制最多100条，避免过大
      const r = await fetch(api + "/score_batch", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ items })
      });
      const json = await r.json();
      setBatch(json.results || []);
    } catch (e:any) {
      setError(e?.message || "批量评分失败");
    } finally {
      setLoading(false);
      e.target.value = "";
    }
  };

  return (
    <main className="max-w-4xl mx-auto p-6 space-y-5">
      <h1 className="text-2xl font-bold">华读 · 阅读难度评估（Web 版）</h1>

      {error && <div className="p-3 rounded bg-red-50 border border-red-200 text-red-700">{error}</div>}

      <section className="bg-white border rounded p-4 space-y-3">
        <textarea
          className="w-full h-48 p-3 border rounded"
          placeholder="粘贴中文文本，点击评分 → 会返回华读指数"
          value={text}
          onChange={(e) => setText(e.target.value)}
        />
        <div className="flex flex-wrap gap-2">
          <button onClick={onScore} disabled={loading || !text.trim()} className="px-4 py-2 rounded bg-black text-white disabled:opacity-50">评分</button>
          <button onClick={onRecommend} disabled={loading || !text.trim()} className="px-4 py-2 rounded border">同级推荐</button>
          <button onClick={onPractice} disabled={loading || !text.trim()} className="px-4 py-2 rounded border">生成练习</button>
        </div>

        {result && (
          <div className="border rounded p-3 space-y-2 bg-gray-50">
            <div className="text-lg">华读指数：<b>{result.score}</b> · 等级：<b>{result.level}</b></div>
            <pre className="bg-white p-2 text-sm rounded overflow-auto">{JSON.stringify(result.explain, null, 2)}</pre>
          </div>
        )}

        {reco && (
          <div className="border rounded p-3 space-y-2">
            <div className="font-semibold">同级推荐（样例）：</div>
            <ul className="list-disc pl-5">
              {reco.map((t,i) => <li key={i}>{t}</li>)}
            </ul>
          </div>
        )}

        {practice && (
          <div className="border rounded p-3 space-y-2">
            <div className="font-semibold">词汇填空（样例）：</div>
            <div className="p-2 bg-gray-50 rounded">{practice.stem}</div>
            <div className="text-sm text-gray-600">选项：{(practice.options || []).join(" / ")}</div>
          </div>
        )}
      </section>

      <section className="bg-white border rounded p-4 space-y-3">
        <div className="font-semibold">批量评分（CSV）</div>
        <p className="text-sm text-gray-600">上传一个包含 <code>text</code> 列的 CSV 文件（前100行），将返回每条文本的分数与等级。</p>
        <input type="file" accept=".csv" onChange={onUploadCSV} />
        {batch && (
          <div className="overflow-auto border rounded">
            <table className="min-w-full text-sm">
              <thead>
                <tr className="bg-gray-100">
                  <th className="text-left p-2">文本（前40字）</th>
                  <th className="text-left p-2">分数</th>
                  <th className="text-left p-2">等级</th>
                </tr>
              </thead>
              <tbody>
                {batch.map((r,i) => (
                  <tr key={i} className={i % 2 ? "bg-white" : "bg-gray-50"}>
                    <td className="p-2">{r.text}</td>
                    <td className="p-2">{r.score}</td>
                    <td className="p-2">{r.level}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </main>
  );
}
