"""ETF 入門小助手：3 個不同題目 + Ollama 串流輸出。

注意：docs/results.json 中的「現行實測」只會在本程式成功呼叫模型後建立。
不會產生示意回答、也不會自動改寫模型原文。
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

MODEL = "qwen2.5:0.5b"
API = "http://127.0.0.1:11434/api/generate"
BASE = Path(__file__).resolve().parent
DATA_FILE = BASE / "docs" / "results.json"
TEXT_FILE = BASE / "docs" / "result.txt"

# 3 個獨立測試：定義與交易、分散投資的限制、淨值與市場價格。
TESTS = [
    (
        "測試 1：定義與交易",
        "請用繁體中文，三句以內說明 ETF（交易所交易基金）是什麼，"
        "以及一般投資人如何在證券交易所買賣 ETF 受益憑證。"
        "不要把 ETF 誤說成不能交易，或說它一定跨不同交易所。",
    ),
    (
        "測試 2：分散投資與風險",
        "請用繁體中文，三點以內說明 ETF 是否一定能分散風險。"
        "請區分單一產業集中風險和整體市場下跌風險。",
    ),
    (
        "測試 3：市價與淨值",
        "請用繁體中文簡短說明 ETF 的市場交易價格和每單位淨值（NAV）"
        "有什麼不同，是否可能出現折價或溢價。",
    ),
]


def stream_answer(prompt: str) -> str:
    """讀取 Ollama 的 NDJSON 串流，保留模型回傳的原始文字。"""
    payload = json.dumps({
        "model": MODEL,
        "prompt": prompt,
        "stream": True,
        "options": {"temperature": 0.2},
    }, ensure_ascii=False).encode("utf-8")
    request = Request(API, data=payload, headers={"Content-Type": "application/json"})
    parts = []
    finished = False
    with urlopen(request, timeout=240) as response:
        for raw_line in response:
            if not raw_line.strip():
                continue
            chunk = json.loads(raw_line)
            if chunk.get("error"):
                raise RuntimeError(str(chunk["error"]))
            text = chunk.get("response", "")
            if text:
                parts.append(text)
                print(text, end="", flush=True)
            if chunk.get("done"):
                finished = True
                break
    if not finished:
        raise RuntimeError("串流沒有收到 done=true，結果可能不完整")
    answer = "".join(parts)
    if not answer.strip():
        raise RuntimeError("模型沒有回傳文字")
    return answer  # 不修字、不補答案，完整保留 LLM 輸出。


def main() -> int:
    print(f"模型：{MODEL}；共 {len(TESTS)} 筆不同測試。")
    results = []
    in_actions = os.environ.get("GITHUB_ACTIONS", "").lower() == "true"
    run_origin = (
        "GitHub Actions 的 Ubuntu runner 實際執行 Ollama /api/generate，逐段串流合併；模型原文未編修"
        if in_actions else
        "使用者電腦本機實際執行 Ollama /api/generate，逐段串流合併；模型原文未編修"
    )
    for index, (title, prompt) in enumerate(TESTS, 1):
        print(f"\n===== {title}（{index}/{len(TESTS)}）=====", flush=True)
        print("問題：" + prompt + "\n模型原始回答：", flush=True)
        try:
            answer = stream_answer(prompt)
        except (URLError, HTTPError, RuntimeError, ValueError, UnicodeError) as exc:
            print(f"\n第 {index} 題失敗：{exc}", file=sys.stderr)
            print("請確認 Ollama 正在執行，且已下載 qwen2.5:0.5b。", file=sys.stderr)
            print("為避免誤把不完整回答當實測，本次沒有覆寫結果檔。", file=sys.stderr)
            return 1
        results.append({
            "id": index,
            "title": title,
            "prompt": prompt,
            "answer": answer,
            "model": MODEL,
            "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
            "origin": run_origin,
        })
        print("\n", flush=True)

    data = json.loads(DATA_FILE.read_text(encoding="utf-8")) if DATA_FILE.exists() else {}
    # 若本機有上一次結果，僅更新 current_runs；不動原始錯誤案例與查核說明。
    data["current_runs"] = results
    data["execution_environment"] = "GitHub Actions (Ubuntu, CPU)" if in_actions else "本機"
    data["updated_at"] = datetime.now().astimezone().isoformat(timespec="seconds")
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    DATA_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    # 保留文字版，方便直接在 GitHub 檢查輸出。
    lines = [f"3 筆 Ollama 真實輸出 | {MODEL} | {data['updated_at']}", "執行環境：" + data["execution_environment"], "模型回答為原文，未經修正；內容可能有錯。", ""]
    for item in results:
        lines += [item["title"], "問題：" + item["prompt"], "模型原始回答：", item["answer"], ""]
    TEXT_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"完成！已儲存 {len(results)} 筆真實模型輸出：")
    print(f"  {DATA_FILE}")
    print(f"  {TEXT_FILE}")
    print("真實輸出已生成；如果在 GitHub Actions 中執行，接著會部署 Pages。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
