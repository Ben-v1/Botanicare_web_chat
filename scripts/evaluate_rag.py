import csv
import json
import os
from pathlib import Path

import requests
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[1]
EVAL_FILE = PROJECT_ROOT / "eval" / "eval_questions.json"
CSV_REPORT = PROJECT_ROOT / "eval" / "rag_eval_report.csv"
JSON_REPORT = PROJECT_ROOT / "eval" / "rag_eval_report.json"

load_dotenv(PROJECT_ROOT / ".env")
BASE_URL = os.getenv("BASE_URL", "http://localhost:8000").rstrip("/")


def normalize(text: str) -> str:
    return text.lower().strip()


def run_eval() -> None:
    questions = json.loads(EVAL_FILE.read_text(encoding="utf-8"))
    rows = []

    for item in questions:
        response = requests.post(
            f"{BASE_URL}/api/chat",
            json={"question": item["question"], "chat_history": [], "top_k": 4},
            timeout=120,
        )
        response.raise_for_status()
        data = response.json()

        answer = normalize(data["answer"])
        expected_keywords = [normalize(keyword) for keyword in item["expected_keywords"]]
        found = [keyword for keyword in expected_keywords if keyword in answer]
        keyword_score = len(found) / len(expected_keywords) if expected_keywords else 0
        source_score = 1 if data.get("sources") else 0
        final_score = round((keyword_score * 0.75) + (source_score * 0.25), 2)

        row = {
            "question": item["question"],
            "expected_keywords": ", ".join(item["expected_keywords"]),
            "found_keywords": ", ".join(found),
            "keyword_score": round(keyword_score, 2),
            "source_score": source_score,
            "final_score": final_score,
            "mode": data.get("mode"),
            "sources_count": len(data.get("sources", [])),
            "answer": data["answer"].replace("\n", " "),
        }
        rows.append(row)
        print(f"[{final_score:.0%}] {item['question']}")

    with CSV_REPORT.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    JSON_REPORT.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nRelatórios salvos em:\n- {CSV_REPORT}\n- {JSON_REPORT}")


if __name__ == "__main__":
    run_eval()
