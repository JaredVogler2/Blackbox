#!/usr/bin/env bash
set -euo pipefail
mkdir -p build_state/performance
python -m uvicorn app:app --host 127.0.0.1 --port 8765 > build_state/performance/server.log 2>&1 &
pid=$!
trap 'kill "$pid" 2>/dev/null || true; wait "$pid" 2>/dev/null || true' EXIT
python - <<'PY'
import time,httpx
deadline=time.monotonic()+60
while time.monotonic()<deadline:
    try:
        if httpx.get("http://127.0.0.1:8765/v1/health",timeout=2,trust_env=False).json().get("enterprise_connected") is False:break
    except (httpx.HTTPError,ValueError):pass
    time.sleep(.5)
else:raise SystemExit("Synthetic server did not become ready")
PY
python -m performance.load_test --base http://127.0.0.1:8765
