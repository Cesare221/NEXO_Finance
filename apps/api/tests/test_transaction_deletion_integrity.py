"""Generic deletion must never detach movements from financial aggregates."""
from decimal import Decimal

import pytest

from app.models.billing_statement import BillingStatement
from app.models.installment import Installment
from app.models.recurring_rule import RecurringRule
from app.models.transaction import Transaction
from app.models.transfer import Transfer
from tests.conftest import TestingSessionLocal
from tests.test_financial import (
    _auth_header,
    _create_account,
    _create_credit_card,
    _register_and_get_token,
)


def _post(client, token, path, payload, expected=201):
    response = client.post(path, headers=_auth_header(token), json=payload)
    assert response.status_code == expected, response.text
    return response.json()


def _snapshot():
    with TestingSessionLocal() as db:
        return {
            model.__tablename__: [
                tuple(getattr(row, column.name) for column in model.__table__.columns)
                for row in db.query(model).order_by(model.id).all()
            ]
            for model in (Transaction, Transfer, BillingStatement, Installment, RecurringRule)
        }


def _linked_movement(client, token, kind):
    account = _create_account(client, token, initial_balance="100.00")
    if kind.startswith("transfer"):
        other = _create_account(client, token, name="Other")
        transfer = _post(client, token, "/financial/transfers", {
            "from_account_id": account["id"], "to_account_id": other["id"],
            "amount": "25.00", "occurred_on": "2026-10-01",
        })
        key = "out_transaction_id" if kind == "transfer_out" else "in_transaction_id"
        return transfer[key], [account["id"], other["id"]]
    if kind in {"card_purchase", "statement_payment"}:
        card = _create_credit_card(client, token, account["id"])
        purchase = _post(client, token, f"/financial/credit-cards/{card['id']}/purchases", {
            "amount": "25.00", "occurred_on": "2026-10-01",
        })
        if kind == "card_purchase":
            return purchase["id"], [account["id"]]
        _post(client, token, f"/financial/statements/{purchase['statement_id']}/pay",
              {"paid_on": "2026-10-02"}, expected=200)
        with TestingSessionLocal() as db:
            payment = db.query(Transaction).filter(Transaction.type == "statement_payment").one()
            return payment.id, [account["id"]]
    if kind == "installment":
        plan = _post(client, token, "/financial/installment-plans", {
            "type": "expense", "account_id": account["id"], "amount": "50.00",
            "installments_count": 2, "first_due_on": "2026-10-01",
        })
        installment = _post(client, token,
            f"/financial/installments/{plan['installments'][0]['id']}/confirm", {}, expected=200)
        return installment["transaction_id"], [account["id"]]
    rule = _post(client, token, "/financial/recurring-rules", {
        "type": "expense", "account_id": account["id"], "amount": "25.00",
        "frequency": "monthly", "next_occurrence_on": "2026-10-01",
    })
    first = _post(client, token, f"/financial/recurring-rules/{rule['id']}/confirm", {}, expected=200)
    if kind == "recurring_previous":
        _post(client, token, f"/financial/recurring-rules/{rule['id']}/confirm", {}, expected=200)
    return first["last_transaction_id"], [account["id"]]


def _balances(client, token, accounts):
    values = []
    for account_id in accounts:
        response = client.get(f"/financial/accounts/{account_id}/balance", headers=_auth_header(token))
        assert response.status_code == 200
        values.append(Decimal(response.json()["current_balance"]))
    return values


@pytest.mark.parametrize("kind", [
    "transfer_out", "transfer_in", "card_purchase", "statement_payment",
    "installment", "recurring", "recurring_previous",
])
def test_linked_deletion_conflicts_without_changing_aggregates(client, kind):
    token = _register_and_get_token(client)
    transaction_id, accounts = _linked_movement(client, token, kind)
    before = _snapshot()
    balances = _balances(client, token, accounts)
    response = client.delete(f"/financial/transactions/{transaction_id}", headers=_auth_header(token))
    assert response.status_code == 409, response.text
    assert _snapshot() == before
    assert _balances(client, token, accounts) == balances
    if kind.startswith("transfer"):
        assert sum(balances) == Decimal("100.00")


@pytest.mark.parametrize("kind", ["transfer_out", "card_purchase", "installment", "recurring"])
def test_existing_links_protect_legacy_rows_even_with_manual_metadata(client, kind):
    token = _register_and_get_token(client)
    transaction_id, _ = _linked_movement(client, token, kind)
    with TestingSessionLocal() as db:
        row = db.get(Transaction, transaction_id)
        row.type, row.origin = "expense", "manual"
        db.commit()
    before = _snapshot()
    response = client.delete(f"/financial/transactions/{transaction_id}", headers=_auth_header(token))
    assert response.status_code == 409
    assert _snapshot() == before


@pytest.mark.parametrize("origin", ["manual", "fin", "fin_ai"])
def test_standalone_deletion_still_updates_balance(client, origin):
    token = _register_and_get_token(client)
    account = _create_account(client, token, initial_balance="100.00")
    transaction = _post(client, token, "/financial/transactions", {
        "type": "income", "account_id": account["id"], "amount": "25.00",
        "occurred_on": "2026-10-01", "origin": origin,
    })
    assert _balances(client, token, [account["id"]]) == [Decimal("125.00")]
    response = client.delete(f"/financial/transactions/{transaction['id']}", headers=_auth_header(token))
    assert response.status_code == 200
    assert response.json()["is_deleted"] is True
    assert _balances(client, token, [account["id"]]) == [Decimal("100.00")]


def test_foreign_linked_movement_is_not_disclosed(client):
    owner = _register_and_get_token(client)
    transaction_id, _ = _linked_movement(client, owner, "transfer_out")
    other = _register_and_get_token(client, email="other@example.com")
    before = _snapshot()
    response = client.delete(f"/financial/transactions/{transaction_id}", headers=_auth_header(other))
    assert response.status_code == 404
    assert _snapshot() == before
