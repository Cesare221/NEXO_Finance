"""Isolated audit preview. Ephemeral data; no real email, AI or database."""
import isolated_checks
from datetime import datetime, timezone
from tests.conftest import Base, engine_test, TestingSessionLocal
from app.main import app
from app.services.auth_service import register_user
from app.services.demo_dataset_service import install_demo_dataset
import uvicorn
import asyncio

# The test fixture shares one SQLite connection; serialize preview requests.
# Production/PostgreSQL concurrency is not modeled by this audit harness.
preview_lock = asyncio.Lock()
@app.middleware("http")
async def serialize_preview(request, call_next):
    async with preview_lock:
        return await call_next(request)

Base.metadata.create_all(engine_test)
with TestingSessionLocal() as db:
    user = register_user(db,"Pessoa Teste","visual@example.com","SyntheticAudit!2026",True)
    user.email_verified_at=datetime.now(timezone.utc)
    db.commit()
    install_demo_dataset(db,user.id)
print("AUDIT PREVIEW: in-memory synthetic data; external sockets blocked",flush=True)
uvicorn.run(app,host="127.0.0.1",port=8017,access_log=False)
