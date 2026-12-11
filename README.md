# Coding assessment execution service

## Runtime contract

Student programs read the test input from standard input and write the answer to standard output. Test cases are stored as JSON objects with string fields `input` and `expected`. Example:

```json
[
  {"input": "1 2 3", "expected": "6"},
  {"input": "-2 5", "expected": "3"}
]
```

The judge normalizes trailing whitespace and compares stdout to the expected output. Hidden expected values are never included in student-facing feedback. Current Judge0 language IDs are Python 3 (71), Java (62), C/GCC (50), and C++/G++ (54).

## Configure

Set these environment variables before starting the worker:

- `SKILLS_JUDGE0_URL`: base URL of your Judge0 CE server, for example `https://ce.judge0.com` for development/testing or your own private Judge0 deployment for institutional use.
- `SKILLS_JUDGE0_TOKEN`: optional API token when required by the Judge0 deployment.
- `SKILLS_JUDGE_CPU_SECONDS`: CPU limit (default 3).
- `SKILLS_JUDGE_WALL_SECONDS`: wall-clock limit (default 5).
- `SKILLS_JUDGE_MEMORY_KB`: memory limit in KB (default 128000).

Example (Linux/macOS):

```bash
export SKILLS_JUDGE0_URL="https://ce.judge0.com"
export SKILLS_JUDGE0_TOKEN=""
python judge/worker.py --loop
```

Windows PowerShell:

```powershell
$env:SKILLS_JUDGE0_URL="https://ce.judge0.com"
$env:SKILLS_JUDGE0_TOKEN=""
python judge/worker.py --loop
```

Run the FastAPI app separately with `uvicorn app:app --host 127.0.0.1 --port 8000`. The worker polls the same database queue. Do not expose the SQLite database over a network share; for multi-worker production deployment, migrate to PostgreSQL and use a durable queue with atomic job claiming.

## Security and deployment

The web process only validates and queues source code. All execution is delegated to Judge0, which must itself be deployed with its documented sandboxing and resource limits. For an academic demo, the public CE endpoint can be used subject to its availability, rate limits and terms. For real student data or institutional use, deploy a dedicated, patched Judge0 instance, restrict network egress, isolate worker infrastructure, rotate tokens, enable HTTPS, and conduct a security review. Never claim a public API or a locally configured integration is a production-certified execution service.

## Operational checks

1. Configure `SKILLS_JUDGE0_URL` and token.
2. Publish a challenge with known stdin/stdout examples.
3. Submit valid and invalid programs in each of the four languages.
4. Verify Accepted, Wrong Answer, Compilation Error, Runtime Error and Time Limit Exceeded handling.
5. Confirm students only see test pass/fail and safe diagnostics, never hidden expected outputs.
6. Confirm successful module coding submissions enter faculty review; only faculty approval unlocks the next module.
