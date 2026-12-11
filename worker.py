"""Dedicated Judge0 worker. Never execute student source inside the web process.

Configure SKILLS_JUDGE0_URL (e.g. https://ce.judge0.com), optional
SKILLS_JUDGE0_TOKEN, then run: python judge/worker.py --loop
Challenge test_cases JSON format: [{"input":"stdin text", "expected":"stdout text"}].
Only pass/fail and safe diagnostics are stored; hidden expected outputs are never returned.
"""
from __future__ import annotations
import argparse, json, os, pathlib, sys, time
import httpx
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from app import SessionLocal, CodeSubmission, ModuleProgress

LANGUAGE_IDS = {"python": 71, "java": 62, "c": 50, "cpp": 54}
BASE_URL = os.getenv("SKILLS_JUDGE0_URL", "").rstrip("/")
TOKEN = os.getenv("SKILLS_JUDGE0_TOKEN", "")
CPU_TIME = float(os.getenv("SKILLS_JUDGE_CPU_SECONDS", "3"))
WALL_TIME = float(os.getenv("SKILLS_JUDGE_WALL_SECONDS", "5"))
MEMORY_KB = int(os.getenv("SKILLS_JUDGE_MEMORY_KB", "128000"))
MAX_OUTPUT = 10240

class JudgeError(RuntimeError): pass

def judge_headers():
    h = {"Content-Type": "application/json"}
    if TOKEN: h["X-Auth-Token"] = TOKEN
    return h

def run_case(client: httpx.Client, source: str, language: str, stdin: str) -> tuple[str, str, str]:
    if language not in LANGUAGE_IDS: raise JudgeError("Unsupported language")
    payload = {"source_code": source, "language_id": LANGUAGE_IDS[language], "stdin": stdin,
               "cpu_time_limit": CPU_TIME, "wall_time_limit": WALL_TIME,
               "memory_limit": MEMORY_KB, "enable_per_process_and_thread_time_limit": True,
               "max_file_size": 1024}
    response = client.post(f"{BASE_URL}/submissions?base64_encoded=false&wait=true", json=payload, headers=judge_headers())
    response.raise_for_status(); data = response.json()
    status = (data.get("status") or {}).get("description", "Unknown")
    stdout = (data.get("stdout") or "")[:MAX_OUTPUT]
    stderr = (data.get("stderr") or "")[:MAX_OUTPUT]
    compile_output = (data.get("compile_output") or "")[:MAX_OUTPUT]
    if status != "Accepted":
        detail = compile_output or stderr or status
        return status, "", detail
    return status, stdout, ""

def normalize_output(value: str) -> str:
    return "\n".join(line.rstrip() for line in value.strip().splitlines())

def evaluate(source: str, cases: list[dict], language: str = "python") -> tuple[int, int, str]:
    if not BASE_URL: raise JudgeError("SKILLS_JUDGE0_URL is not configured; submissions remain queued.")
    if not isinstance(cases, list) or not cases or len(cases) > 50: raise JudgeError("Challenge must contain 1–50 test cases.")
    passed, feedback = 0, []
    timeout = httpx.Timeout(WALL_TIME + 10, connect=10)
    with httpx.Client(timeout=timeout) as client:
        for idx, case in enumerate(cases, 1):
            if not isinstance(case, dict) or not isinstance(case.get("input"), str) or not isinstance(case.get("expected"), str):
                raise JudgeError("Invalid test-case schema. Use string input and expected fields.")
            status, stdout, detail = run_case(client, source, language, case["input"])
            ok = status == "Accepted" and normalize_output(stdout) == normalize_output(case["expected"])
            passed += int(ok)
            # Never disclose hidden expected output. Truncate all evaluator diagnostics.
            feedback.append(f"Test {idx}: {'PASS' if ok else 'FAIL'}" + (f" — {detail[:250]}" if detail and not ok else (f" — {status}" if not ok else "")))
    return passed, len(cases), "\n".join(feedback)

def process_one(db) -> bool:
    item = db.query(CodeSubmission).filter_by(status="Queued for isolated evaluation").order_by(CodeSubmission.created_at.asc()).first()
    if not item: return False
    item.status = "Evaluating"; db.commit()
    try:
        cases = json.loads(item.challenge.test_cases or "[]")
        language = item.language or "python"
        if language == "python":
            passed, total, feedback = evaluate(item.source_code, cases)
        else:
            passed, total, feedback = evaluate(item.source_code, cases, language=language)
        item.passed, item.total, item.status, item.feedback = passed, total, "Evaluated", feedback
        if item.module_id:
            progress = db.query(ModuleProgress).filter_by(student_id=item.student_id, module_id=item.module_id).first()
            if progress:
                progress.practical_score = round(100 * passed / total, 2) if total else 0
                progress.practical_status = "Submitted for faculty review" if total and passed == total else "Coding assessment failed"
                progress.practical_feedback = f"Automated coding assessment: {passed}/{total} tests passed.\n{feedback}"[:3000]
                progress.verified_score = 0; progress.completed = False
    except (httpx.HTTPError, JudgeError, ValueError, KeyError) as exc:
        item.status = "Evaluation error"; item.feedback = str(exc)[:1000]
    except Exception as exc:
        item.status = "Evaluation error"; item.feedback = f"Unexpected evaluator error: {str(exc)[:500]}"
    db.commit(); return True

if __name__ == "__main__":
    parser = argparse.ArgumentParser(); parser.add_argument("--loop", action="store_true"); parser.add_argument("--once", action="store_true")
    args = parser.parse_args();
    while True:
        db = SessionLocal()
        try: processed = process_one(db)
        finally: db.close()
        if not args.loop or not processed: 
            if not args.loop: break
            time.sleep(3)
        else: time.sleep(.25)
