from datetime import datetime, timezone
from decimal import Decimal
from uuid import uuid4

import pytest

from tests.conftest import TestingSessionLocal
from tests.test_financial import (_register_and_get_token, _auth_header, _create_account,
                                  _create_category, _create_credit_card)
from app.models.transaction import Transaction

BASE = '/integrations/apple-pay'


def setup(client):
    user = _register_and_get_token(client)
    auth = _auth_header(user)
    account = _create_account(client, user, initial_balance='1000.00')
    category = _create_category(client, user, name='Mercado')
    r = client.post(BASE + '/token', json={'expiresInDays': 90}, headers=auth)
    assert r.status_code == 201, r.text
    token = r.json()['token']
    r = client.put(BASE + '/settings', json={'enabled': True, 'defaultCategoryId': category['id']}, headers=auth)
    assert r.status_code == 200, r.text
    r = client.put(BASE + '/mappings/wallet', json={'accountId': account['id']}, headers=auth)
    assert r.status_code == 200, r.text
    return user, auth, _auth_header(token), account, category


def payload(**changes):
    p = dict(eventId=str(uuid4()), amount='85.90', currency='BRL', merchant='Supermercado Exemplo',
             cardReference='wallet', occurredAt='2026-11-28T13:30:00-03:00', source='apple_pay')
    p.update(changes)
    return p


def test_debit_idempotency_and_legitimate_equal_purchases(client):
    _, auth, bearer, account, category = setup(client)
    p = payload()
    a = client.post(BASE + '/transactions', json=p, headers=bearer)
    assert a.status_code == 201, a.text
    assert a.json()['status'] == 'created'
    b = client.post(BASE + '/transactions', json=p, headers=bearer)
    assert b.status_code == 200 and b.json()['status'] == 'duplicate'
    assert b.json()['transactionId'] == a.json()['transactionId']
    assert client.post(BASE + '/transactions', json=payload(), headers=bearer).status_code == 201
    txs = client.get('/financial/transactions?origin=APPLE_PAY', headers=auth).json()
    assert len(txs) == 2 and all(t['origin'] == 'APPLE_PAY' for t in txs)
    assert txs[0]['category_id'] == category['id']
    assert txs[0]['integration_event_id'] is not None
    balance = client.get(f"/financial/accounts/{account['id']}/balance", headers=auth).json()
    assert Decimal(balance['current_balance']) == Decimal('828.20')
    assert client.get(BASE + '/events', headers=auth).json()[0]['reviewRequired'] is True


def test_conflicting_reuse_of_uuid(client):
    _, _, bearer, _, _ = setup(client)
    p = payload()
    assert client.post(BASE + '/transactions', json=p, headers=bearer).status_code == 201
    assert client.post(BASE + '/transactions', json={**p, 'amount': '99'}, headers=bearer).status_code == 409


def test_credit_updates_invoice_without_cash_debit_and_manual_edit(client):
    user, auth, bearer, account, _ = setup(client)
    card = _create_credit_card(client, user, account['id'])
    assert client.put(BASE + '/mappings/credit', json={'cardId': card['id']}, headers=auth).status_code == 200
    r = client.post(BASE + '/transactions', json=payload(cardReference='credit'), headers=bearer)
    assert r.status_code == 201, r.text
    txid = r.json()['transactionId']
    edited = client.patch(BASE + f'/transactions/{txid}', json={'amount': '100.00', 'description': 'Corrigido'}, headers=auth)
    assert edited.status_code == 200, edited.text
    dashboard = client.get('/financial/dashboard', headers=auth).json()
    assert Decimal(dashboard['total_balance']) == Decimal('1000')
    assert Decimal(dashboard['open_statement_total']) == Decimal('100')
    assert Decimal(dashboard['period_expenses']) >= 0


def test_pending_event_reprocessing_and_filters(client):
    _, auth, bearer, account, _ = setup(client)
    p = payload(cardReference='missing')
    r = client.post(BASE + '/transactions', json=p, headers=bearer)
    assert r.status_code == 202 and r.json()['status'] == 'pending'
    events = client.get(BASE + '/events?status=pending&cardReference=missing&startDate=2026-11-28&endDate=2026-11-28', headers=auth).json()
    assert len(events) == 1 and events[0]['errorCode'] == 'mapping_missing'
    assert client.put(BASE + '/mappings/missing', json={'accountId': account['id']}, headers=auth).status_code == 200
    rr = client.post(BASE + f"/events/{events[0]['id']}/retry", headers=auth)
    assert rr.status_code == 201, rr.text
    assert client.post(BASE + f"/events/{events[0]['id']}/retry", headers=auth).json()['status'] == 'duplicate'


@pytest.mark.parametrize('changes', [dict(amount=None), dict(amount=0), dict(amount=-1), dict(amount='1.234'),
    dict(amount='NaN'), dict(currency='USD'), dict(occurredAt='bad'), dict(occurredAt='2026-11-28T13:30:00'),
    dict(eventId='bad'), dict(source='pix'), dict(merchant=''), dict(userId=77)])
def test_invalid_input_never_creates_financial_record(client, changes):
    _, _, bearer, _, _ = setup(client)
    r = client.post(BASE + '/transactions', json=payload(**changes), headers=bearer)
    assert r.status_code == 422, r.text
    assert 'input' not in r.text and '85.90' not in r.text
    with TestingSessionLocal() as db:
        assert db.query(Transaction).count() == 0


def test_missing_merchant_fallback_and_test_without_expense(client):
    _, auth, bearer, _, _ = setup(client)
    assert client.post(BASE + '/test', json={'cardReference': 'wallet'}, headers=bearer).json()['success']
    assert client.get('/financial/transactions', headers=auth).json() == []
    r = client.post(BASE + '/transactions', json=payload(merchant=None), headers=bearer)
    assert r.status_code == 201
    assert client.get(BASE + '/events', headers=auth).json()[0]['reviewRequired']


def test_scope_lifecycle_and_no_token_leaks(client):
    _, auth, bearer, _, _ = setup(client)
    assert client.get('/financial/accounts', headers=bearer).status_code == 401
    state = client.get(BASE, headers=auth)
    assert 'token' not in state.text.lower()
    assert client.post(BASE + '/transactions', json=payload(), headers=_auth_header('fake')).status_code == 401
    assert client.put(BASE + '/settings', json={'enabled': False}, headers=auth).status_code == 200
    assert client.post(BASE + '/transactions', json=payload(), headers=bearer).status_code == 401
    client.put(BASE + '/settings', json={'enabled': True}, headers=auth)
    client.post(BASE + '/token', json={}, headers=auth)
    assert client.post(BASE + '/transactions', json=payload(), headers=bearer).status_code == 401
    assert client.delete(BASE + '/token', headers=auth).status_code == 200


def test_owner_isolation(client):
    _, auth, bearer, account, category = setup(client)
    other = _register_and_get_token(client, email='other@example.com')
    oa = _auth_header(other)
    otheraccount = _create_account(client, other)
    assert client.put(BASE + '/mappings/evil', json={'accountId': otheraccount['id']}, headers=auth).status_code == 404
    assert client.put(BASE + '/settings', json={'defaultCategoryId': category['id']}, headers=oa).status_code == 404
    client.post(BASE + '/transactions', json=payload(), headers=bearer)
    event = client.get(BASE + '/events', headers=auth).json()[0]
    assert client.get(BASE + '/events', headers=oa).json() == []
    assert client.post(BASE + f"/events/{event['id']}/retry", headers=oa).status_code == 404
    assert client.patch(BASE + f"/transactions/{event['transactionId']}", json={'description': 'evil'}, headers=oa).status_code == 404


def test_category_rule_and_fallback(client):
    user, auth, bearer, _, default = setup(client)
    custom = _create_category(client, user, name='Personalizada')
    r = client.post(BASE + '/transactions', json=payload(merchant='Uber'), headers=bearer)
    edited = client.patch(BASE + f"/transactions/{r.json()['transactionId']}", json={'categoryId': custom['id'], 'saveRule': True}, headers=auth)
    assert edited.status_code == 200, edited.text
    client.post(BASE + '/transactions', json=payload(merchant='UBER'), headers=bearer)
    with TestingSessionLocal() as db:
        assert all(t.category_id == custom['id'] for t in db.query(Transaction).all())


def test_atomic_failure_persists_sanitized_error_without_expense(client, monkeypatch):
    _, auth, bearer, _, _ = setup(client)
    from app.services import financial_service
    original = financial_service.create_transaction
    def broken(*a, **kw):
        original(*a, **kw)
        raise RuntimeError('secret card data must never escape')
    monkeypatch.setattr(financial_service, 'create_transaction', broken)
    r = client.post(BASE + '/transactions', json=payload(), headers=bearer)
    assert r.status_code == 503 and 'secret' not in r.text
    with TestingSessionLocal() as db:
        assert db.query(Transaction).count() == 0
    events = client.get(BASE + '/events', headers=auth).json()
    assert events[0]['errorCode'] == 'processing_failed'


def test_expiration_hash_storage_last_use_and_revoked_token(client):
    _, auth, bearer, _, _ = setup(client)
    from app.models.integration import ApplePayIntegration
    import hashlib
    raw = bearer['Authorization'].split()[1]
    with TestingSessionLocal() as db:
        row = db.query(ApplePayIntegration).one()
        assert row.token_hash == hashlib.sha256(raw.encode()).hexdigest()
        assert raw not in repr(row.__dict__)
    assert client.post(BASE + '/test', json={'cardReference': 'wallet'}, headers=bearer).status_code == 200
    assert client.get(BASE, headers=auth).json()['lastUsedAt']
    with TestingSessionLocal() as db:
        row = db.query(ApplePayIntegration).one()
        row.expires_at = datetime(2000, 1, 1, tzinfo=timezone.utc)
        db.commit()
    assert client.post(BASE + '/test', json={}, headers=bearer).status_code == 401
    client.post(BASE + '/token', json={}, headers=auth)
    new = client.post(BASE + '/token', json={}, headers=auth).json()['token']
    client.delete(BASE + '/token', headers=auth)
    assert client.post(BASE + '/test', json={}, headers=_auth_header(new)).status_code == 401


def test_explicit_default_never_substitutes_unknown_card_and_keeps_local_date_on_retry(client):
    _, auth, bearer, account, _ = setup(client)
    client.put(BASE + '/settings', json={'defaultReference': 'wallet'}, headers=auth)
    assert client.post(BASE + '/transactions', json=payload(cardReference=None), headers=bearer).status_code == 201
    p = payload(cardReference='unknown', occurredAt='2026-11-28T23:30:00-03:00')
    assert client.post(BASE + '/transactions', json=p, headers=bearer).status_code == 202
    client.put(BASE + '/mappings/unknown', json={'accountId': account['id']}, headers=auth)
    event = client.get(BASE + '/events?status=pending', headers=auth).json()[0]
    r = client.post(BASE + f"/events/{event['id']}/retry", headers=auth)
    assert r.status_code == 201
    with TestingSessionLocal() as db:
        assert db.get(Transaction, r.json()['transactionId']).occurred_on.isoformat() == '2026-11-28'


def test_missing_category_pending_and_rate_limiting(client, monkeypatch):
    _, auth, bearer, _, _ = setup(client)
    client.put(BASE + '/settings', json={'defaultCategoryId': None}, headers=auth)
    r = client.post(BASE + '/transactions', json=payload(merchant='Desconhecido'), headers=bearer)
    assert r.status_code == 202 and r.json()['errorCode'] == 'category_missing'
    from app.core.rate_limit import auth_rate_limiter, RateLimitExceeded
    def limited(*args, **kw):
        raise RateLimitExceeded(20)
    monkeypatch.setattr(auth_rate_limiter, 'check', limited)
    r = client.post(BASE + '/test', json={}, headers=bearer)
    assert r.status_code == 429 and r.headers['Retry-After'] == '20'


def test_production_requires_https(client, monkeypatch):
    _, _, bearer, _, _ = setup(client)
    from app.core.config import settings
    monkeypatch.setattr(settings, 'environment', 'production')
    assert client.post(BASE + '/test', json={}, headers=bearer).status_code == 400
    assert client.post(BASE + '/test', json={}, headers={**bearer, 'X-Forwarded-Proto': 'https'}).status_code == 400
    monkeypatch.setattr(settings, 'trusted_proxy_ips', 'testclient')
    assert client.post(BASE + '/test', json={}, headers={**bearer, 'X-Forwarded-Proto': 'https'}).status_code == 200


def test_paid_invoice_never_hides_late_wallet_debt(client):
    user, auth, bearer, account, _ = setup(client)
    card = _create_credit_card(client, user, account['id'])
    client.put(BASE + '/mappings/credit', json={'cardId': card['id']}, headers=auth)
    p = payload(cardReference='credit')
    assert client.post(BASE + '/transactions', json=p, headers=bearer).status_code == 201
    from app.models.billing_statement import BillingStatement
    with TestingSessionLocal() as db:
        statement = db.query(BillingStatement).one()
        statement.paid_amount = statement.total_amount
        statement.status = 'paid'
        db.commit()
    r = client.post(BASE + '/transactions', json=payload(cardReference='credit'), headers=bearer)
    assert r.status_code == 409 and r.json()['errorCode'] == 'statement_closed'
    with TestingSessionLocal() as db:
        assert db.query(Transaction).count() == 1
        assert db.query(BillingStatement).one().total_amount == Decimal('85.90')


def test_no_secret_locals_in_observability():
    from app.core.observability import scrub_sentry_event
    event = {'exception': {'values': [{'stacktrace': {'frames': [{'filename': 'test.py', 'vars': {'token': 'SECRET', 'credentials': 'PRIVATE'}}]}}]}}
    result = scrub_sentry_event(event, None)
    assert 'SECRET' not in str(result) and 'PRIVATE' not in str(result)


def test_oversized_payload_and_proxy_shared_ip_does_not_block_valid_users(client):
    _, _, bearer, _, _ = setup(client)
    assert client.post(BASE + '/transactions', content='x' * 16385, headers={**bearer, 'Content-Type': 'application/json'}).status_code == 413
    from app.core.rate_limit import auth_rate_limiter, RateLimitExceeded
    for _ in range(120):
        auth_rate_limiter.check('apple-pay-invalid', 'testclient', 120, 60)
    assert client.post(BASE + '/test', json={'cardReference': 'wallet'}, headers=bearer).status_code == 200


def test_fallback_category_is_not_learned_until_user_reviews(client):
    _, auth, bearer, _, cat = setup(client)
    first = client.post(BASE + '/transactions', json=payload(merchant='Loja sem regra'), headers=bearer).json()
    client.post(BASE + '/transactions', json=payload(merchant='Loja sem regra'), headers=bearer)
    assert all(e['reviewRequired'] for e in client.get(BASE + '/events', headers=auth).json())
    assert client.patch(BASE + f"/transactions/{first['transactionId']}", json={'categoryId': cat['id']}, headers=auth).status_code == 200
    # Different timestamp avoids the independent similar-purchase warning.
    client.post(BASE + '/transactions', json=payload(merchant='Loja sem regra', occurredAt='2026-11-28T14:30:00-03:00'), headers=bearer)
    assert client.get(BASE + '/events', headers=auth).json()[0]['reviewRequired'] is False


def test_privacy_export_includes_events_without_credential_hash(client):
    _, auth, bearer, _, _ = setup(client)
    client.post(BASE + '/transactions', json=payload(), headers=bearer)
    response = client.get('/auth/me/export', headers=auth)
    assert response.status_code == 200, response.text
    data = response.json()
    assert len(data['apple_pay_events']) == 1
    assert 'token_hash' not in str(data['apple_pay_integrations'])


def test_export_value_serializes_date_datetime_and_decimal():
    from datetime import date, datetime, timezone
    from decimal import Decimal
    from app.services.auth_service import _export_value

    assert _export_value(date(2026, 11, 28)) == '2026-11-28'
    assert _export_value(datetime(2026, 11, 28, 14, 30, tzinfo=timezone.utc)) == '2026-11-28T14:30:00+00:00'
    assert _export_value(Decimal('42.50')) == '42.50'
    assert _export_value('plain') == 'plain'
