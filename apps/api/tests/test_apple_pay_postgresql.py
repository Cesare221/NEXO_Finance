"""Real database locks/migrations; each test owns a disposable PostgreSQL database."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from uuid import uuid4

from alembic import command
from alembic.config import Config
import sqlalchemy as sa
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.models import User, FinancialAccount, Category, CreditCard, Transaction, BillingStatement
from app.models.integration import ApplePayIntegration, ApplePayMapping, ApplePayEvent
from app.schemas.apple_pay import IncomingTransaction
from app.services.apple_pay_service import ingest
from tests.test_identity_migration import isolated_postgresql_database  # noqa: F401


def test_apple_pay_migration_preserves_existing_rows(isolated_postgresql_database, monkeypatch):
    monkeypatch.setattr(settings, 'database_url', isolated_postgresql_database)
    config = Config(str(Path(__file__).resolve().parents[1] / 'alembic.ini'))
    command.upgrade(config, 'e3b7a12c9d40')
    engine = sa.create_engine(isolated_postgresql_database)
    try:
        with engine.begin() as conn:
            uid = conn.execute(sa.text("INSERT INTO users(name,email,password_hash) VALUES ('Existing','existing@example.com','hash') RETURNING id")).scalar_one()
            aid = conn.execute(sa.text("INSERT INTO financial_accounts(user_id,name,type,initial_balance,is_archived) VALUES (:uid,'Existing','checking',1000,false) RETURNING id"), {'uid': uid}).scalar_one()
            conn.execute(sa.text("INSERT INTO transactions(user_id,account_id,type,amount,occurred_on,origin,is_deleted) VALUES (:uid,:aid,'expense',12.34,'2026-11-28','manual',false)"), {'uid': uid, 'aid': aid})
        command.upgrade(config, 'head')
        with engine.connect() as conn:
            assert conn.execute(sa.text('SELECT amount FROM transactions')).scalar_one() == Decimal('12.34')
            assert conn.execute(sa.text('SELECT integration_event_id FROM transactions')).scalar_one() is None
        command.downgrade(config, 'e3b7a12c9d40')
        with engine.connect() as conn:
            assert conn.execute(sa.text('SELECT amount FROM transactions')).scalar_one() == Decimal('12.34')
        command.upgrade(config, 'head')
        assert 'apple_pay_events' in sa.inspect(engine).get_table_names()
    finally:
        engine.dispose()


def test_concurrent_events_and_card_invoice_atomicity(isolated_postgresql_database, monkeypatch):
    monkeypatch.setattr(settings, 'database_url', isolated_postgresql_database)
    command.upgrade(Config(str(Path(__file__).resolve().parents[1] / 'alembic.ini')), 'head')
    engine = sa.create_engine(isolated_postgresql_database)
    Session = sessionmaker(bind=engine, autoflush=False)
    try:
        with Session.begin() as db:
            user = User(name='Concurrency', email='concurrency@example.com', password_hash='hash', email_verified_at=datetime.now(timezone.utc))
            db.add(user); db.flush()
            account = FinancialAccount(user_id=user.id, name='Cash', initial_balance=1000, type='checking')
            category = Category(user_id=user.id, name='Mercado')
            db.add_all([account, category]); db.flush()
            card = CreditCard(user_id=user.id, payment_account_id=account.id, name='Credit', limit_amount=1000, closing_day=10, due_day=17)
            integration = ApplePayIntegration(user_id=user.id, enabled=True, default_category_id=category.id)
            db.add_all([card, integration]); db.flush()
            iid, uid, aid = integration.id, user.id, account.id
            db.add(ApplePayMapping(integration_id=iid, external_reference='credit', card_id=card.id))

        same = str(uuid4())
        def submit(event_id):
            with Session() as db:
                row = db.query(ApplePayIntegration).filter_by(id=iid).with_for_update().one()
                body = IncomingTransaction(eventId=event_id, amount='10.00', currency='BRL', merchant='Loja', cardReference='credit', occurredAt='2026-11-28T13:30:00-03:00', source='apple_pay')
                return ingest(db, row, body)
        with ThreadPoolExecutor(max_workers=6) as pool:
            results = list(pool.map(submit, [same]*6))
        assert sum(status == 201 for status, _ in results) == 1
        assert sum(result['status'] == 'duplicate' for _, result in results) == 5
        with ThreadPoolExecutor(max_workers=6) as pool:
            results = list(pool.map(submit, [str(uuid4()) for _ in range(6)]))
        assert all(status == 201 for status, _ in results)
        with Session() as db:
            assert db.query(Transaction).count() == 7
            assert db.query(ApplePayEvent).count() == 7
            assert db.query(BillingStatement).count() == 1
            assert db.query(BillingStatement).one().total_amount == Decimal('70.00')
            from app.services.financial_service import get_account_balance
            assert get_account_balance(db, uid, aid) == Decimal('1000.00')
            statement_id = db.query(BillingStatement).one().id
        from threading import Barrier
        gate = Barrier(2)
        def pay():
            from app.services.financial_service import pay_statement
            with Session() as db:
                gate.wait()
                pay_statement(db, uid, statement_id, datetime.now().date())
        def late_import():
            gate.wait()
            return submit(str(uuid4()))
        with ThreadPoolExecutor(max_workers=2) as pool:
            a, b = pool.submit(pay), pool.submit(late_import)
            a.result(); b.result()
        with Session() as db:
            statement = db.query(BillingStatement).one()
            assert statement.status == 'paid'
            assert statement.paid_amount == statement.total_amount
            assert get_account_balance(db, uid, aid) == Decimal('1000') - statement.paid_amount
    finally:
        engine.dispose()
