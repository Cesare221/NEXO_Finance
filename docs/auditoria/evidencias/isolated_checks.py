"""Audit harness: synthetic, in-memory checks; no migrations or external connections."""
import os
import pathlib
import socket
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
API = ROOT / "apps/api"
sys.path.insert(0, str(API))
os.chdir(API)
os.environ.update({
    "ENVIRONMENT": "test", "DATABASE_URL": "postgresql://audit:audit@127.0.0.1:1/audit",
    "SECRET_KEY": "audit-only-synthetic-secret-" * 4, "REDIS_URL": "",
    "MAIL_PROVIDER": "console", "RESEND_API_KEY": "", "FIN_AI_PROVIDER": "rules",
    "GROQ_API_KEY": "", "SENTRY_DSN": "", "MFA_ENCRYPTION_KEYS": "",
    "PUBLIC_WEB_URL": "http://localhost:3017", "ALLOWED_ORIGINS": "http://localhost:3017",
    "PYTHONDONTWRITEBYTECODE": "1",
})

original_connect = socket.socket.connect

def blocked_connect(sock, address):
    # Windows asyncio creates its self-pipe through socket.socketpair().
    caller = sys._getframe(1)
    if caller.f_code.co_name == "_fallback_socketpair" and caller.f_code.co_filename == socket.__file__:
        return original_connect(sock, address)
    raise RuntimeError("AUDIT: external socket connection blocked")

socket.socket.connect = blocked_connect
socket.socket.connect_ex = blocked_connect

if __name__ == "__main__" and sys.argv[1] == "tests":
    import pytest
    raise SystemExit(pytest.main([
        "tests", "-q", "--tb=short", "-p", "no:cacheprovider",
        "--ignore=tests/test_identity_migration.py",
        "-k", "not test_alembic_migration_round_trips_sqlite_schema_and_dataset_ownership",
        "--junitxml=" + str(ROOT / "docs/auditoria/evidencias/api-tests.xml"),
    ]))
