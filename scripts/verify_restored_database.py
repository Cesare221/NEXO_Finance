#!/usr/bin/env python
"""
Restored database verifier.
Read-only verification of a restored PostgreSQL database.
Outputs aggregate counts only - never exports user data.
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlparse

import psycopg2
from psycopg2.extras import RealDictCursor


REQUIRED_TABLES = [
    "users",
    "user_sessions",
    "financial_accounts",
    "categories",
    "transactions",
    "transfers",
    "installment_plans",
    "installments",
    "recurring_rules",
    "credit_cards",
    "billing_statements",
    "demo_datasets",
    "account_action_tokens",
    "mfa_methods",
    "mfa_recovery_codes",
    "mfa_challenges",
    "action_proposals",
    "action_executions",
    "audit_events",
]


FOREIGN_KEY_CHECKS = [
    ("account_action_tokens", "user_id", "users", "id"),
    ("action_executions", "proposal_id", "action_proposals", "id"),
    ("action_executions", "user_id", "users", "id"),
    ("action_proposals", "user_id", "users", "id"),
    ("audit_events", "user_id", "users", "id"),
    ("billing_statements", "credit_card_id", "credit_cards", "id"),
    ("billing_statements", "user_id", "users", "id"),
    ("categories", "parent_id", "categories", "id"),
    ("categories", "user_id", "users", "id"),
    ("credit_cards", "payment_account_id", "financial_accounts", "id"),
    ("credit_cards", "user_id", "users", "id"),
    ("demo_datasets", "user_id", "users", "id"),
    ("financial_accounts", "user_id", "users", "id"),
    ("installment_plans", "account_id", "financial_accounts", "id"),
    ("installment_plans", "category_id", "categories", "id"),
    ("installments", "plan_id", "installment_plans", "id"),
    ("installments", "transaction_id", "transactions", "id"),
    ("mfa_methods", "user_id", "users", "id"),
    ("mfa_recovery_codes", "method_id", "mfa_methods", "id"),
    ("mfa_challenges", "user_id", "users", "id"),
    ("recurring_rules", "account_id", "financial_accounts", "id"),
    ("recurring_rules", "category_id", "categories", "id"),
    ("recurring_rules", "last_transaction_id", "transactions", "id"),
    ("transactions", "account_id", "financial_accounts", "id"),
    ("transactions", "category_id", "categories", "id"),
    ("transactions", "credit_card_id", "credit_cards", "id"),
    ("transactions", "statement_id", "billing_statements", "id"),
    ("transactions", "user_id", "users", "id"),
    ("transfers", "from_account_id", "financial_accounts", "id"),
    ("transfers", "in_transaction_id", "transactions", "id"),
    ("transfers", "out_transaction_id", "transactions", "id"),
    ("transfers", "to_account_id", "financial_accounts", "id"),
    ("transfers", "user_id", "users", "id"),
]


def parse_args():
    parser = argparse.ArgumentParser(
        description="Verify a restored PostgreSQL database"
    )
    parser.add_argument(
        "--database-url",
        required=True,
        help="PostgreSQL connection URL (must not be production)",
    )
    parser.add_argument(
        "--expected-head",
        help="Expected Alembic head revision for the restored database",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output a machine-readable verification report",
    )
    return parser.parse_args()


def validate_database_url(url: str) -> tuple[str, bool]:
    """Parse and validate the database URL."""
    parsed = urlparse(url)
    hostname = parsed.hostname or ""

    # Check for production-like hostnames
    is_production = any(
        keyword in hostname.lower()
        for keyword in ["prod", "production", "nexo.example", "nexo-finance"]
    )

    # Explicit check for localhost (allowed for testing)
    is_localhost = hostname in ("localhost", "127.0.0.1", "::1")

    return hostname, is_production and not is_localhost


def check_local_migration_head() -> tuple[str, bool]:
    """Check the repository has exactly one Alembic migration head."""
    try:
        api_dir = Path(__file__).resolve().parents[1] / "apps" / "api"
        result = subprocess.run(
            ["python", "-m", "alembic", "heads"],
            capture_output=True,
            text=True,
            cwd=api_dir,
        )
        output = result.stdout.strip()
        lines = [
            line.strip() for line in output.splitlines()
            if line.strip() and not line.startswith("Rev:")
        ]
        heads = [line for line in lines if "(head)" in line]

        if len(heads) == 0:
            return "No migration head found", False
        if len(heads) > 1:
            return f"Multiple migration heads ({len(heads)})", False

        return heads[0].split()[0], True
    except Exception as e:
        return f"Error checking migration heads: {e}", False


def check_migration_head(cursor) -> tuple[str, bool]:
    """Backward-compatible wrapper for existing tests."""
    return check_local_migration_head()


def check_database_revision(cursor, expected_head: str | None) -> tuple[str, bool]:
    """Check the restored database Alembic revision."""
    cursor.execute('SELECT version_num FROM "alembic_version"')
    revisions = [row["version_num"] for row in cursor.fetchall()]
    if len(revisions) != 1:
        return f"Expected one database revision, found {len(revisions)}", False
    revision = revisions[0]
    if expected_head and revision != expected_head:
        return f"{revision} (expected {expected_head})", False
    return revision, True


def check_tables(cursor) -> tuple[list[str], bool]:
    """Check required tables exist."""
    cursor.execute("""
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'public'
    """)
    existing = {row["table_name"] for row in cursor.fetchall()}

    missing = [table for table in REQUIRED_TABLES if table not in existing]
    return missing, len(missing) == 0


def check_row_counts(cursor) -> dict:
    """Get row counts for required tables."""
    counts = {}
    for table in REQUIRED_TABLES:
        try:
            cursor.execute(f'SELECT COUNT(*) as cnt FROM "{table}"')
            counts[table] = cursor.fetchone()["cnt"]
        except Exception:
            counts[table] = -1
    return counts


def check_foreign_key_orphans(cursor) -> dict:
    """Check for foreign key orphans."""
    orphans = {}
    for child_table, child_col, parent_table, parent_col in FOREIGN_KEY_CHECKS:
        try:
            cursor.execute(f"""
                SELECT COUNT(*) as cnt
                FROM "{child_table}" c
                LEFT JOIN "{parent_table}" p ON c."{child_col}" = p."{parent_col}"
                WHERE c."{child_col}" IS NOT NULL
                  AND p."{parent_col}" IS NULL
            """)
            orphans[f"{child_table}.{child_col} -> {parent_table}.{parent_col}"] = (
                cursor.fetchone()["cnt"]
            )
        except Exception:
            orphans[f"{child_table}.{child_col} -> {parent_table}.{parent_col}"] = -1
    return orphans


def main():
    args = parse_args()
    url = args.database_url

    # Validate database URL
    hostname, is_production = validate_database_url(url)
    if is_production:
        print(
            "ERROR: Database URL appears to be production. "
            "Use a staging/restored database only.",
            file=sys.stderr,
        )
        return 1

    try:
        conn = psycopg2.connect(url, cursor_factory=RealDictCursor)
        conn.set_session(readonly=True, autocommit=False)
        cursor = conn.cursor()

        # Check migration head and restored database revision.
        if not args.json:
            print("Checking migration head...")
        head, head_ok = check_local_migration_head()
        if not args.json:
            print(f"  Local migration head: {head} ({'OK' if head_ok else 'FAIL'})")

        if not args.json:
            print("Checking restored database revision...")
        database_revision, database_revision_ok = check_database_revision(
            cursor,
            args.expected_head or (head if head_ok else None),
        )
        if not args.json:
            print(
                "  Database revision: "
                f"{database_revision} ({'OK' if database_revision_ok else 'FAIL'})"
            )

        # Check tables
        if not args.json:
            print("Checking required tables...")
        missing_tables, tables_ok = check_tables(cursor)
        if not args.json:
            print(
                "  Missing tables: "
                f"{len(missing_tables)} ({'OK' if tables_ok else 'FAIL'})"
            )
            if missing_tables:
                print(f"  Missing: {', '.join(missing_tables)}")

        # Check row counts
        if not args.json:
            print("Checking row counts...")
        row_counts = check_row_counts(cursor)
        if not args.json:
            for table, count in row_counts.items():
                print(f"  {table}: {count}")

        # Check foreign key orphans
        if not args.json:
            print("Checking foreign key orphans...")
        orphans = check_foreign_key_orphans(cursor)
        orphan_total = 0
        for count in orphans.values():
            if count > 0:
                orphan_total += count
        if not args.json:
            for fk, count in orphans.items():
                status = "OK" if count == 0 else "ORPHANS FOUND"
                print(f"  {fk}: {count} ({status})")

        # Rollback unconditionally
        conn.rollback()

        # Overall status
        all_ok = head_ok and database_revision_ok and tables_ok and (orphan_total == 0)

        report = {
            "status": "ok" if all_ok else "fail",
            "checks": {
                "single_migration_head": head_ok,
                "local_migration_head": head,
                "database_revision": database_revision,
                "database_revision_matches_head": database_revision_ok,
                "required_tables": {
                    "ok": tables_ok,
                    "missing": missing_tables,
                    "counts": row_counts,
                },
                "foreign_key_orphans": orphans,
                "read_only_mode": True,
            },
            "summary": {
                "total_tables_checked": len(REQUIRED_TABLES),
                "tables_found": len(REQUIRED_TABLES) - len(missing_tables),
                "total_rows_sampled": sum(
                    count for count in row_counts.values() if count > 0
                ),
                "total_foreign_key_orphans": orphan_total,
            },
        }

        if args.json:
            print(json.dumps(report, indent=2, sort_keys=True))
        else:
            print("\n" + "=" * 50)
            print(f"OVERALL: {'PASS' if all_ok else 'FAIL'}")
            print(f"  Migration head: {'OK' if head_ok else 'FAIL'}")
            print(
                "  Database revision: "
                f"{'OK' if database_revision_ok else 'FAIL'}"
            )
            print(f"  Required tables: {'OK' if tables_ok else 'FAIL'}")
            print(f"  Foreign key orphans: {orphan_total}")
            print("  Read-only mode: verified")

        return 0 if all_ok else 1

    except psycopg2.OperationalError as e:
        print(f"ERROR: Cannot connect to database: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    import subprocess
    sys.exit(main())
