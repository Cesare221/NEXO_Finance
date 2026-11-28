"""
Tests for verify-restored-database.py verifier.
"""
import pytest
from unittest.mock import Mock, MagicMock, patch
import sys
import os

# Add scripts to path (project root/scripts)
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", "scripts"))

from verify_restored_database import (
    FOREIGN_KEY_CHECKS,
    REQUIRED_TABLES,
    parse_args,
    validate_database_url,
    check_migration_head,
    check_database_revision,
    check_tables,
    check_row_counts,
    check_foreign_key_orphans,
    main,
)


class TestValidateDatabaseUrl:
    """Test database URL validation."""

    def test_production_url_rejected(self):
        """Production URLs should be rejected."""
        urls = [
            "postgresql://user:pass@prod-db.nexo.example/db",
            "postgresql://user:pass@production.nexo-finance.com/db",
            "postgresql://user:pass@nexo-production.amazonaws.com/db",
        ]
        for url in urls:
            hostname, is_prod = validate_database_url(url)
            assert is_prod is True, f"Should reject {url}"

    def test_staging_url_accepted(self):
        """Staging/restored URLs should be accepted."""
        urls = [
            "postgresql://user:pass@staging-db.internal/db",
            "postgresql://user:pass@restored-db.staging/db",
            "postgresql://user:pass@localhost:5432/db",
            "postgresql://user:pass@127.0.0.1:5432/db",
            "postgresql://user:pass@db-staging.internal/db",
        ]
        for url in urls:
            hostname, is_prod = validate_database_url(url)
            assert is_prod is False, f"Should accept {url}"

    def test_parse_hostname(self):
        """Hostname should be extracted correctly."""
        hostname, _ = validate_database_url(
            "postgresql://user:pass@my-host.internal:5432/db"
        )
        assert hostname == "my-host.internal"


class TestCheckMigrationHead:
    """Test migration head checking."""

    @patch("verify_restored_database.subprocess.run")
    def test_single_head_ok(self, mock_run):
        """Single head should pass."""
        mock_run.return_value = Mock(
            stdout="c91d4e7a2f10 (head)\n",
            stderr="",
            returncode=0,
        )
        mock_cursor = Mock()
        head, ok = check_migration_head(mock_cursor)
        assert ok is True
        assert head == "c91d4e7a2f10"

    @patch("verify_restored_database.subprocess.run")
    def test_no_head_fails(self, mock_run):
        """No head should fail."""
        mock_run.return_value = Mock(
            stdout="",
            stderr="",
            returncode=0,
        )
        mock_cursor = Mock()
        head, ok = check_migration_head(mock_cursor)
        assert ok is False
        assert "No migration head" in head

    @patch("verify_restored_database.subprocess.run")
    def test_multiple_heads_fails(self, mock_run):
        """Multiple heads should fail."""
        mock_run.return_value = Mock(
            stdout="c91d4e7a2f10 (head)\nabc123def456 (head)\n",
            stderr="",
            returncode=0,
        )
        mock_cursor = Mock()
        head, ok = check_migration_head(mock_cursor)
        assert ok is False
        assert "Multiple migration heads" in head


class TestCheckTables:
    """Test table existence checking."""

    def test_all_tables_present(self):
        """All required tables present should pass."""
        mock_cursor = Mock()
        mock_cursor.fetchall.return_value = [
            {"table_name": table} for table in REQUIRED_TABLES
        ]
        missing, ok = check_tables(mock_cursor)
        assert missing == []
        assert ok is True

    def test_missing_tables(self):
        """Missing tables should fail."""
        mock_cursor = Mock()
        mock_cursor.fetchall.return_value = [
            {"table_name": t} for t in ["users", "accounts"]
        ]
        missing, ok = check_tables(mock_cursor)
        assert len(missing) == len(REQUIRED_TABLES) - 1
        assert ok is False


class TestCheckDatabaseRevision:
    """Test restored database Alembic revision checking."""

    def test_database_revision_matches_expected_head(self):
        """The restored database revision should match the expected head."""
        mock_cursor = Mock()
        mock_cursor.fetchall.return_value = [{"version_num": "e3b7a12c9d40"}]
        revision, ok = check_database_revision(mock_cursor, "e3b7a12c9d40")
        assert ok is True
        assert revision == "e3b7a12c9d40"

    def test_database_revision_mismatch_fails(self):
        """A restored database at an old revision should fail."""
        mock_cursor = Mock()
        mock_cursor.fetchall.return_value = [{"version_num": "c91d4e7a2f10"}]
        revision, ok = check_database_revision(mock_cursor, "e3b7a12c9d40")
        assert ok is False
        assert "expected e3b7a12c9d40" in revision

    def test_multiple_database_revisions_fail(self):
        """The restored database should have exactly one revision row."""
        mock_cursor = Mock()
        mock_cursor.fetchall.return_value = [
            {"version_num": "one"},
            {"version_num": "two"},
        ]
        revision, ok = check_database_revision(mock_cursor, None)
        assert ok is False
        assert "Expected one database revision" in revision


class TestCheckRowCounts:
    """Test row count queries."""

    def test_counts_returned(self):
        """Counts should be returned for each table."""
        mock_cursor = Mock()
        mock_cursor.fetchone.side_effect = [
            {"cnt": index} for index in range(len(REQUIRED_TABLES))
        ]
        counts = check_row_counts(mock_cursor)
        assert len(counts) == len(REQUIRED_TABLES)
        assert counts["users"] == 0
        assert counts["transactions"] == REQUIRED_TABLES.index("transactions")


class TestCheckForeignKeyOrphans:
    """Test foreign key orphan checking."""

    def test_no_orphans(self):
        """No orphans should return zero counts."""
        mock_cursor = Mock()
        mock_cursor.fetchone.return_value = {"cnt": 0}
        orphans = check_foreign_key_orphans(mock_cursor)
        assert all(v == 0 for v in orphans.values())
        assert len(orphans) == len(FOREIGN_KEY_CHECKS)

    def test_orphans_found(self):
        """Orphans should be reported."""
        mock_cursor = Mock()
        target = ("mfa_methods", "user_id", "users", "id")
        mock_cursor.fetchone.side_effect = [
            {"cnt": 3 if check == target else 0} for check in FOREIGN_KEY_CHECKS
        ]
        orphans = check_foreign_key_orphans(mock_cursor)
        assert orphans["mfa_methods.user_id -> users.id"] == 3


class TestMain:
    """Test main entry point."""

    @patch("verify_restored_database.psycopg2.connect")
    @patch("verify_restored_database.validate_database_url")
    @patch("verify_restored_database.check_local_migration_head")
    @patch("verify_restored_database.check_database_revision")
    @patch("verify_restored_database.check_tables")
    @patch("verify_restored_database.check_row_counts")
    @patch("verify_restored_database.check_foreign_key_orphans")
    def test_main_success(
        self,
        mock_orphans,
        mock_counts,
        mock_tables,
        mock_database_revision,
        mock_head,
        mock_validate,
        mock_connect,
    ):
        """Successful verification should return 0."""
        # Setup mocks
        mock_validate.return_value = ("staging-host", False)
        mock_head.return_value = ("c91d4e7a2f10", True)
        mock_database_revision.return_value = ("c91d4e7a2f10", True)
        mock_tables.return_value = ([], True)
        mock_counts.return_value = {table: 10 for table in REQUIRED_TABLES}
        mock_orphans.return_value = {
            f"{child_table}.{child_col} -> {parent_table}.{parent_col}": 0
            for child_table, child_col, parent_table, parent_col in FOREIGN_KEY_CHECKS
        }

        mock_conn = Mock()
        mock_cursor = Mock()
        mock_connect.return_value = mock_conn
        mock_conn.cursor.return_value = mock_cursor

        with patch.object(sys, "argv", [
            "verify-restored-database.py",
            "--database-url",
            "postgresql://user:pass@staging-host/db"
        ]):
            result = main()

        assert result == 0
        mock_conn.rollback.assert_called_once()

    @patch("verify_restored_database.validate_database_url")
    def test_main_rejects_production(self, mock_validate):
        """Production URL should be rejected."""
        mock_validate.return_value = ("prod.nexo.example", True)

        with patch.object(sys, "argv", [
            "verify-restored-database.py",
            "--database-url",
            "postgresql://user:pass@prod.nexo.example/db"
        ]):
            result = main()

        assert result == 1

    @patch("verify_restored_database.psycopg2.connect")
    @patch("verify_restored_database.validate_database_url")
    def test_main_connection_error(self, mock_validate, mock_connect):
        """Connection error should return 1."""
        mock_validate.return_value = ("staging-host", False)
        mock_connect.side_effect = Exception("Connection failed")

        with patch.object(sys, "argv", [
            "verify-restored-database.py",
            "--database-url",
            "postgresql://user:pass@staging-host/db"
        ]):
            result = main()

        assert result == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
