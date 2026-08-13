"""
Convenience startup script — sets all required env vars then starts uvicorn.
Run from the backend/ directory:
    python run.py

Secrets (GROQ_API_KEY etc.) are loaded from the .env file by pydantic-settings.
Never hard-code secrets here.
"""
import os
import subprocess
import sys
from pathlib import Path

# Load .env if present (pydantic-settings does this automatically, but we also
# load here so subprocess inherits the vars when using os.environ.setdefault).
_env_file = Path(__file__).parent / ".env"
if _env_file.exists():
    from dotenv import dotenv_values
    _env_vals = dotenv_values(_env_file)
    for _k, _v in _env_vals.items():
        os.environ.setdefault(_k, _v or "")

# ── Default env vars for local SQLite dev ────────────────────
os.environ.setdefault("APP_ENV", "development")
os.environ.setdefault("DEBUG", "true")
os.environ.setdefault("DEMO_MODE", "true")
os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///./agriplatform.db")
os.environ.setdefault("SECRET_KEY", "local-dev-secret-key-please-change-for-production")
os.environ.setdefault("MARKET_DATA_PROVIDER", "demo")
os.environ.setdefault("LLM_PROVIDER", "groq")
os.environ.setdefault("GROQ_MODEL", "llama-3.3-70b-versatile")
os.environ.setdefault("CORS_ORIGINS", "http://localhost:3000,http://localhost:5173")
os.environ.setdefault("DEMO_FARMER_EMAIL", "demo.farmer@agriplatform.in")
os.environ.setdefault("DEMO_FARMER_PASSWORD", "Demo@1234")
os.environ.setdefault("DEMO_BUYER_EMAIL", "demo.buyer@agriplatform.in")
os.environ.setdefault("DEMO_BUYER_PASSWORD", "Demo@1234")
os.environ.setdefault("DEMO_ADMIN_EMAIL", "admin@agriplatform.in")
os.environ.setdefault("DEMO_ADMIN_PASSWORD", "Admin@1234")
os.environ.setdefault("LOCAL_UPLOAD_DIR", "./uploads")
os.environ.setdefault("IBM_WATSONX_APIKEY", "")
os.environ.setdefault("IBM_WATSONX_PROJECT_ID", "")

groq_configured = bool(os.environ.get("GROQ_API_KEY"))
print("=" * 60)
print("  AgriConnect -- Cotton & Groundnut Market Platform")
print("  Local dev mode: SQLite + Demo data")
print("=" * 60)
print("  Backend API  : http://localhost:8000")
print("  API Docs     : http://localhost:8000/api/docs")
print(f"  LLM Provider : {os.environ.get('LLM_PROVIDER', 'auto')}")
print(f"  Groq AI      : {'CONFIGURED' if groq_configured else 'NOT CONFIGURED (rule-based fallback)'}")
print("=" * 60)

# Use --no-access-log to reduce noise; no --reload to avoid Windows subprocess issue
subprocess.run(
    [sys.executable, "-m", "uvicorn", "app.main:app",
     "--host", "0.0.0.0", "--port", "8000"],
    check=True,
)
