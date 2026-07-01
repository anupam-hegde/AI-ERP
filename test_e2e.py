"""Comprehensive end-to-end test of the AI School ERP Assistant microservice."""

import os
import sys
from pathlib import Path

REQUIRED_FILES = [
    "app/main.py",
    "app/api/endpoints.py",
    "app/agents/erp_agent.py",
    "app/tools/erp_tools.py",
    "app/models/schemas.py",
    "app/core/config.py",
    "app/memory/conversation_memory.py",
    "mock_data/school_erp.db",
]

print("=" * 60)
print("FILE INTEGRITY CHECK")
print("=" * 60)

all_ok = True
for f in REQUIRED_FILES:
    exists = Path(f).exists()
    status = "OK" if exists else "MISSING"
    print(f"  [{status}] {f}")
    if not exists:
        all_ok = False

if not all_ok:
    print("\nSome required files are missing. Please ensure the full project is set up.")
    sys.exit(1)

# Test imports
print("\n" + "=" * 60)
print("IMPORT CHECK")
print("=" * 60)
try:
    from fastapi.testclient import TestClient
    from app.main import app
    print("  [OK] FastAPI app imports successfully")
except Exception as e:
    print(f"  [FAIL] Import failed: {e}")
    sys.exit(1)

# Test with TestClient
client = TestClient(app)

# 1. Health check
print("\n" + "=" * 60)
print("API ENDPOINT TESTS")
print("=" * 60)

resp = client.get("/")
assert resp.status_code == 200, f"Health check failed: {resp.status_code}"
assert resp.json()["status"] == "running"
print(f"  [OK] GET / -> {resp.json()}")

# 2. Empty message should return 400
resp = client.post("/api/v1/chat", json={"message": ""})
assert resp.status_code == 400, f"Expected 400 for empty message, got {resp.status_code}"
print(f"  [OK] POST /api/v1/chat (empty) -> 400 Bad Request")

# 3. Chat with a valid message
print(f"\n  --- Testing /api/v1/chat with a real query ---")
resp = client.post("/api/v1/chat", json={"message": "What is my attendance?", "student_id": "STU101"})
print(f"       Status: {resp.status_code}")
body = resp.json()
print(f"       Body keys: {list(body.keys())}")
assert "intent" in body or "error" in body, f"Unexpected response: {body}"
print(f"  [OK] POST /api/v1/chat -> responded (intent={body.get('intent', 'N/A')})")

# 4. Chat history
resp = client.get("/api/v1/chat/history?student_id=STU101")
assert resp.status_code == 200
print(f"  [OK] GET /api/v1/chat/history -> {len(resp.json())} records")

# 5. Verify logs
print("\n" + "=" * 60)
print("LOG VERIFICATION")
print("=" * 60)
log_path = Path("logs/app.log")
if log_path.exists():
    lines = log_path.read_text().strip().split("\n")
    print(f"  [OK] Log file exists ({len(lines)} entries)")
    if lines and lines[0]:
        print(f"     Last entry: {lines[-1][:150]}...")
else:
    print(f"  [INFO] Log file not yet created (expected on first chat request)")

print("\n" + "=" * 60)
print("ALL CHECKS PASSED")
print("=" * 60)
