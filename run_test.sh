#!/usr/bin/env bash
set -e
# Run full E2E pipeline: start server, run tests, stop server
# Run app in background using uvicorn
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 &
PID=$!
trap "kill $PID" EXIT
# Wait briefly for server
sleep 1
pytest --json-report --json-report-file=tests/test_report.json -q
kill $PID || true
# Create test report summary
python - <<'PY'
import json
from pathlib import Path
p = Path('tests/test_report.json')
if not p.exists():
    print('No pytest report generated.')
    exit(1)
r = json.loads(p.read_text())
summary = {
    'total': r.get('summary',{}).get('total',0),
    'passed': r.get('summary',{}).get('passed',0),
    'failed': r.get('summary',{}).get('failed',0),
    'skipped': r.get('summary',{}).get('skipped',0),
}
Path('test_report_template.json').write_text(json.dumps(summary, indent=2))
print('Report written to test_report_template.json')
PY
