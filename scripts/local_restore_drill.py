#!/usr/bin/env python
"""
Run a local PostgreSQL backup/restore drill.

The drill creates two temporary databases on a local PostgreSQL instance:
source -> pg_dump -> restored. It then validates the restored database with
scripts/verify_restored_database.py and aggregate smoke counts.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path
from socket import socket
from urllib.request import urlopen
from urllib.parse import urlparse, urlunparse

import psycopg2
from psycopg2 import sql
from psycopg2.extras import RealDictCursor


DEFAULT_ADMIN_URL = "postgresql://postgres:fin123@localhost:5432/postgres"
DEFAULT_EXPECTED_HEAD = "e3b7a12c9d40"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run local restore drill")
    parser.add_argument(
        "--admin-database-url",
        default=os.environ.get("RESTORE_DRILL_ADMIN_DATABASE_URL", DEFAULT_ADMIN_URL),
        help="Admin PostgreSQL URL used to create/drop temporary databases",
    )
    parser.add_argument(
        "--expected-head",
        default=DEFAULT_EXPECTED_HEAD,
        help="Expected Alembic head revision",
    )
    parser.add_argument(
        "--pg-bin",
        help="Directory containing pg_dump and pg_restore",
    )
    return parser.parse_args()


def build_database_url(admin_url: str, database_name: str) -> str:
    parsed = urlparse(admin_url)
    return urlunparse(parsed._replace(path=f"/{database_name}"))


def find_pg_tool(tool: str, pg_bin: str | None) -> str:
    if pg_bin:
        candidate = Path(pg_bin) / f"{tool}.exe"
        if candidate.exists():
            return str(candidate)
        candidate = Path(pg_bin) / tool
        if candidate.exists():
            return str(candidate)

    found = shutil.which(tool)
    if found:
        return found

    program_files = os.environ.get("ProgramFiles")
    if program_files:
        root = Path(program_files) / "PostgreSQL"
        if root.exists():
            candidates = sorted(root.glob(f"*/bin/{tool}.exe"), reverse=True)
            if candidates:
                return str(candidates[0])

    raise RuntimeError(f"Could not find {tool}. Provide --pg-bin or add it to PATH.")


def admin_execute(admin_url: str, statement, params: tuple = ()) -> None:
    conn = psycopg2.connect(admin_url)
    conn.autocommit = True
    try:
        with conn.cursor() as cursor:
            cursor.execute(statement, params)
    finally:
        conn.close()


def create_database(admin_url: str, database_name: str) -> None:
    admin_execute(
        admin_url,
        sql.SQL("CREATE DATABASE {}").format(sql.Identifier(database_name)),
    )


def drop_database(admin_url: str, database_name: str) -> None:
    conn = psycopg2.connect(admin_url)
    conn.autocommit = True
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT pg_terminate_backend(pid)
                FROM pg_stat_activity
                WHERE datname = %s
                  AND pid <> pg_backend_pid()
                """,
                (database_name,),
            )
            cursor.execute(
                sql.SQL("DROP DATABASE IF EXISTS {}").format(sql.Identifier(database_name))
            )
    finally:
        conn.close()


def run(command: list[str], cwd: Path, env: dict[str, str] | None = None) -> str:
    result = subprocess.run(
        command,
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"Command failed ({result.returncode}): {' '.join(command)}\n"
            f"STDOUT:\n{result.stdout}\nSTDERR:\n{result.stderr}"
        )
    return result.stdout


def get_free_port() -> int:
    with socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def migrate_source(repo_root: Path, source_url: str) -> None:
    env = os.environ.copy()
    env["DATABASE_URL"] = source_url
    run(["uv", "run", "python", "-m", "alembic", "upgrade", "head"], repo_root / "apps/api", env)


def seed_source(source_url: str) -> None:
    conn = psycopg2.connect(source_url)
    try:
        with conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    WITH created_user AS (
                      INSERT INTO users (
                        name,
                        email,
                        password_hash,
                        email_verified_at,
                        privacy_policy_version,
                        privacy_accepted_at,
                        ai_data_processing_consent
                      )
                      VALUES (
                        'Restore Drill',
                        'restore-drill@example.invalid',
                        'restore-drill-password-hash',
                        NOW(),
                        '2026-08-07',
                        NOW(),
                        true
                      )
                      RETURNING id
                    ), created_account AS (
                      INSERT INTO financial_accounts (
                        user_id,
                        name,
                        type,
                        initial_balance,
                        is_archived
                      )
                      SELECT id, 'Restore Drill Account', 'checking', 100.00, false
                      FROM created_user
                      RETURNING id, user_id
                    ), created_category AS (
                      INSERT INTO categories (user_id, name, color, icon, is_archived)
                      SELECT user_id, 'Restore Drill Category', '#0f766e', 'wallet', false
                      FROM created_account
                      RETURNING id, user_id
                    )
                    INSERT INTO transactions (
                      user_id,
                      account_id,
                      category_id,
                      type,
                      amount,
                      description,
                      occurred_on,
                      origin,
                      is_deleted
                    )
                    SELECT
                      created_account.user_id,
                      created_account.id,
                      created_category.id,
                      'income',
                      42.50,
                      'Restore drill seed',
                      CURRENT_DATE,
                      'manual',
                      false
                    FROM created_account, created_category
                    """
                )
    finally:
        conn.close()


def run_verifier(repo_root: Path, restored_url: str, expected_head: str) -> dict:
    output = run(
        [
            "uv",
            "run",
            "python",
            "../../scripts/verify_restored_database.py",
            "--database-url",
            restored_url,
            "--expected-head",
            expected_head,
            "--json",
        ],
        repo_root / "apps/api",
    )
    return json.loads(output)


def smoke_counts(restored_url: str) -> dict[str, int]:
    conn = psycopg2.connect(restored_url, cursor_factory=RealDictCursor)
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                  (SELECT COUNT(*) FROM users) AS users,
                  (SELECT COUNT(*) FROM financial_accounts) AS financial_accounts,
                  (SELECT COUNT(*) FROM categories) AS categories,
                  (SELECT COUNT(*) FROM transactions) AS transactions
                """
            )
            row = cursor.fetchone()
            return {key: int(row[key]) for key in row}
    finally:
        conn.close()


def smoke_api(repo_root: Path, restored_url: str) -> dict:
    port = get_free_port()
    env = os.environ.copy()
    env.update(
        {
            "DATABASE_URL": restored_url,
            "ENVIRONMENT": "staging",
            "SECRET_KEY": (
                "restore-drill-secret-key-at-least-64-characters-long-"
                "for-local-validation-only"
            ),
            "ALLOWED_ORIGINS": f"http://127.0.0.1:{port}",
            "ALLOWED_HOSTS": "127.0.0.1,localhost",
            "MAIL_PROVIDER": "console",
            "PUBLIC_WEB_URL": f"http://127.0.0.1:{port}",
        }
    )
    process = subprocess.Popen(
        [
            "uv",
            "run",
            "python",
            "-m",
            "uvicorn",
            "app.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            str(port),
        ],
        cwd=repo_root / "apps/api",
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )

    try:
        deadline = time.time() + 30
        last_error = ""
        while time.time() < deadline:
            try:
                with urlopen(f"http://127.0.0.1:{port}/health", timeout=2) as response:
                    health = json.loads(response.read().decode("utf-8"))
                with urlopen(f"http://127.0.0.1:{port}/ready", timeout=2) as response:
                    ready = json.loads(response.read().decode("utf-8"))
                return {
                    "status": "pass",
                    "port": port,
                    "health": health,
                    "ready": ready,
                }
            except Exception as exc:
                last_error = str(exc)
                if process.poll() is not None:
                    break
                time.sleep(1)

        stdout, stderr = process.communicate(timeout=5)
        raise RuntimeError(
            "API smoke failed. "
            f"Last error: {last_error}\nSTDOUT:\n{stdout}\nSTDERR:\n{stderr}"
        )
    finally:
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()


def main() -> int:
    args = parse_args()
    repo_root = Path(__file__).resolve().parents[1]
    pg_dump = find_pg_tool("pg_dump", args.pg_bin)
    pg_restore = find_pg_tool("pg_restore", args.pg_bin)

    suffix = f"{int(time.time())}_{uuid.uuid4().hex[:8]}"
    source_db = f"nexo_restore_source_{suffix}"
    restored_db = f"nexo_restore_restored_{suffix}"
    source_url = build_database_url(args.admin_database_url, source_db)
    restored_url = build_database_url(args.admin_database_url, restored_db)
    backup_path = Path(tempfile.gettempdir()) / f"nexo-restore-drill-{suffix}.dump"
    started = time.perf_counter()

    try:
        create_database(args.admin_database_url, source_db)
        migrate_source(repo_root, source_url)
        seed_source(source_url)

        run([pg_dump, "-Fc", "-f", str(backup_path), source_url], repo_root)
        backup_bytes = backup_path.stat().st_size

        create_database(args.admin_database_url, restored_db)
        run(
            [pg_restore, "-d", restored_url, "--clean", "--if-exists", str(backup_path)],
            repo_root,
        )

        verifier = run_verifier(repo_root, restored_url, args.expected_head)
        counts = smoke_counts(restored_url)
        api_smoke = smoke_api(repo_root, restored_url)
        duration_seconds = round(time.perf_counter() - started, 2)

        report = {
            "status": (
                "PASS"
                if verifier.get("status") == "ok" and api_smoke.get("status") == "pass"
                else "FAIL"
            ),
            "source_database": source_db,
            "restored_database": restored_db,
            "backup_bytes": backup_bytes,
            "duration_seconds": duration_seconds,
            "expected_head": args.expected_head,
            "verifier_status": verifier.get("status"),
            "verifier_summary": verifier.get("summary"),
            "smoke_counts": counts,
            "api_smoke": api_smoke,
            "pg_dump": pg_dump,
            "pg_restore": pg_restore,
        }
        print(json.dumps(report, indent=2, sort_keys=True))
        return 0 if report["status"] == "PASS" else 1
    finally:
        for database_name in (restored_db, source_db):
            try:
                drop_database(args.admin_database_url, database_name)
            except Exception as exc:
                print(
                    f"WARN: failed to drop temporary database {database_name}: {exc}",
                    file=sys.stderr,
                )
        if backup_path.exists() and backup_path.parent == Path(tempfile.gettempdir()):
            backup_path.unlink()


if __name__ == "__main__":
    sys.exit(main())
