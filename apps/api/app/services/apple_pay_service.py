"""Wallet event ingestion. All ledger writes share the event's database transaction."""
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import hashlib
import json
import secrets
import unicodedata

from fastapi import HTTPException
from sqlalchemy import func, or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.integration import ApplePayIntegration, ApplePayMapping, ApplePayEvent, ApplePayCategoryRule
from app.models.transaction import Transaction
from app.models.category import Category
from app.models.credit_card import CreditCard
from app.models.billing_statement import BillingStatement
from app.schemas.apple_pay import IncomingTransaction, ImportedEdit
from app.services import financial_service as fs

ERRORS = {
    'mapping_missing': 'Vincule a referência da Wallet a uma conta ou cartão ativo e reenvie o evento.',
    'category_missing': 'Configure uma categoria ativa para revisão.',
    'processing_failed': 'Não foi possível processar. Tente novamente com o mesmo identificador.',
    'statement_closed': 'A compra pertence a uma fatura já paga. Revise e registre um ajuste financeiro, sem duplicar a compra.',
}


def now():
    return datetime.now(timezone.utc)


def utc(value):
    return value.replace(tzinfo=timezone.utc) if value and value.tzinfo is None else value


def merchant_key(value: str | None):
    return ''.join(c for c in unicodedata.normalize('NFKD', value or '').casefold() if not unicodedata.combining(c)).strip()


def integration_for_user(db: Session, user_id: int, *, create=False):
    row = db.query(ApplePayIntegration).filter_by(user_id=user_id).with_for_update().first()
    if row is None and create:
        try:
            with db.begin_nested():
                row = ApplePayIntegration(user_id=user_id)
                db.add(row)
                db.flush()
        except IntegrityError:
            row = db.query(ApplePayIntegration).filter_by(user_id=user_id).with_for_update().one()
    return row


def issue_token(db, user_id, days):
    row = integration_for_user(db, user_id, create=True)
    token = 'nexo_ap_' + secrets.token_urlsafe(32)
    row.token_hash = hashlib.sha256(token.encode()).hexdigest()
    row.revoked_at = None
    row.expires_at = now() + timedelta(days=days) if days else None
    db.commit()
    return {'token': token, 'expiresAt': row.expires_at}


def category(db, user_id, category_id):
    row = db.query(Category).filter_by(id=category_id, user_id=user_id, is_archived=False).first()
    if not row:
        raise HTTPException(404, 'Categoria ativa não encontrada.')
    return row


def resolve_mapping(db, row, reference):
    # An explicitly supplied unknown reference must never fall back to another card.
    reference = reference if reference is not None else row.default_reference
    mapping = db.query(ApplePayMapping).filter_by(integration_id=row.id, external_reference=reference).first()
    if not mapping:
        return None
    try:
        if mapping.card_id:
            card = fs._get_card(db, row.user_id, mapping.card_id)
            if card.is_archived:
                return None
            account = fs.get_account(db, row.user_id, card.payment_account_id)
        else:
            account = fs.get_account(db, row.user_id, mapping.account_id)
        if account.is_archived:
            return None
    except HTTPException:
        return None
    return mapping


def determine_category(db, row, merchant):
    available = db.query(Category).filter_by(user_id=row.user_id, is_archived=False).all()
    ids = {c.id for c in available}
    key = merchant_key(merchant)
    rule = db.query(ApplePayCategoryRule).filter_by(integration_id=row.id, merchant_key=key).first() if key else None
    if rule and rule.category_id in ids:
        return rule.category_id, False
    if key:
        history = db.query(Transaction).outerjoin(ApplePayEvent, Transaction.integration_event_id == ApplePayEvent.id).filter(
            Transaction.user_id == row.user_id, Transaction.is_deleted.is_(False),
            Transaction.type.in_(['expense', 'card_purchase']),
            Transaction.category_id.in_(ids), Transaction.merchant_original.isnot(None),
            or_(Transaction.origin != 'APPLE_PAY', ApplePayEvent.review_required.is_(False)),
        ).order_by(Transaction.id.desc()).all()
        for tx in history:
            if merchant_key(tx.merchant_original) == key:
                return tx.category_id, False
        # Manual entries have no separate merchant field: use exact descriptions only.
        manual = db.query(Transaction).filter(
            Transaction.user_id == row.user_id, Transaction.is_deleted.is_(False),
            Transaction.type.in_(['expense', 'card_purchase']), Transaction.category_id.in_(ids),
            func.lower(Transaction.description) == merchant.casefold(),
        ).order_by(Transaction.id.desc()).first()
        if manual:
            return manual.category_id, False
        defaults = [(['ifood', 'restaurante'], ['alimentacao']), (['uber', '99', 'posto', 'combustivel'], ['transporte']),
                    (['netflix', 'spotify'], ['assinaturas']), (['drogaria', 'farmacia'], ['saude']),
                    (['supermercado', 'mercado'], ['mercado', 'supermercado'])]
        for words, names in defaults:
            if any(w in key for w in words):
                for c in available:
                    if merchant_key(c.name) in names:
                        return c.id, False
    if row.default_category_id in ids:
        return row.default_category_id, True
    return None, True


def event_result(event, duplicate=False):
    created = event.status == 'created'
    return {
        'success': created,
        'status': 'duplicate' if duplicate and created else event.status,
        'transactionId': event.transaction_id,
        'eventId': event.external_id,
        'reviewRequired': event.review_required,
        'errorCode': event.error_code,
        'message': 'Evento já processado.' if duplicate and created else 'Despesa registrada com sucesso.' if created else ERRORS.get(event.error_code, 'Evento pendente.'),
    }


def ingest(db: Session, row: ApplePayIntegration, body: IncomingTransaction, *, retry=False):
    payload = body.model_dump(mode='json')
    payload['amount'] = format(body.amount.quantize(Decimal('.01')), 'f')
    payload['occurredAt'] = body.occurredAt.astimezone(timezone.utc).isoformat()
    digest = hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    event = db.query(ApplePayEvent).filter_by(integration_id=row.id, external_id=str(body.eventId)).first()
    if event:
        if event.payload_hash != digest:
            raise HTTPException(409, 'Este identificador já foi usado com outros dados.')
        if event.status == 'created':
            db.commit()
            return 200, event_result(event, duplicate=True)
        if not retry:
            db.commit()
            return (503 if event.status == 'failed' else 202), event_result(event)
    else:
        event = ApplePayEvent(integration_id=row.id, external_id=str(body.eventId), payload=payload,
                             payload_hash=digest, occurred_on=body.occurredAt.date(), card_reference=body.cardReference)
        db.add(event)
        db.flush()
    mapping = resolve_mapping(db, row, body.cardReference)
    category_id, review = determine_category(db, row, body.merchant)
    event.review_required = review or body.merchant is None
    if mapping is None or category_id is None:
        event.status = 'pending'
        event.error_code = 'mapping_missing' if mapping is None else 'category_missing'
        db.commit()
        return 202, event_result(event)
    # Flag similar independent events for review; never discard a legitimate purchase.
    similar = db.query(ApplePayEvent).filter(
        ApplePayEvent.integration_id == row.id, ApplePayEvent.id != event.id,
        ApplePayEvent.occurred_on == event.occurred_on,
        ApplePayEvent.card_reference == event.card_reference,
        ApplePayEvent.status == 'created',
    ).all()
    event.review_required |= any(
        e.payload['amount'] == payload['amount'] and merchant_key(e.payload.get('merchant')) == merchant_key(body.merchant)
        and abs((datetime.fromisoformat(e.payload['occurredAt']) - body.occurredAt).total_seconds()) <= 120
        for e in similar
    )
    try:
        # Keep the audit event if the financial operation rolls back.
        with db.begin_nested():
            args = dict(db=db, user_id=row.user_id, amount=body.amount, description=body.merchant or 'Apple Pay — estabelecimento não informado',
                        category_id=category_id, occurred_on=event.occurred_on, commit=False)
            if mapping.card_id:
                tx = fs.create_card_purchase(card_id=mapping.card_id, **args)
            else:
                tx = fs.create_transaction(transaction_type='expense', account_id=mapping.account_id, origin='APPLE_PAY', **args)
            tx.origin = 'APPLE_PAY'
            tx.integration_event_id = event.id
            tx.merchant_original = body.merchant
            tx.occurred_at = body.occurredAt
            tx.currency = body.currency
            db.flush()
            event.transaction_id = tx.id
            event.status = 'created'
            event.error_code = None
            event.processed_at = now()
            row.last_sync_at = now()
        db.commit()
        return 201, event_result(event)
    except Exception as error:
        # Never persist exception text, which may include SQL parameters or credentials.
        event.status = 'failed'
        is_closed = isinstance(error, HTTPException) and error.status_code == 409 and mapping.card_id
        event.error_code = 'statement_closed' if is_closed else 'processing_failed'
        event.transaction_id = None
        db.commit()
        return (409 if is_closed else 503), event_result(event)


def edit_import(db: Session, user_id: int, tx_id: int, body: ImportedEdit):
    row = integration_for_user(db, user_id)
    tx = db.query(Transaction).filter_by(id=tx_id, user_id=user_id, origin='APPLE_PAY', is_deleted=False).with_for_update().first()
    if not row or not tx:
        raise HTTPException(404, 'Lançamento importado não encontrado.')
    if body.categoryId is not None:
        category(db, user_id, body.categoryId)
    if tx.credit_card_id and (body.amount is not None or body.occurredOn is not None):
        card = db.query(CreditCard).filter_by(id=tx.credit_card_id, user_id=user_id).with_for_update().one()
        statement = db.query(BillingStatement).filter_by(id=tx.statement_id, user_id=user_id).with_for_update().one()
        if statement.status != 'open' or statement.paid_amount:
            raise HTTPException(409, 'Corrija compras de faturas já pagas com um ajuste financeiro próprio.')
        target = fs._get_or_create_statement(db, user_id, card, body.occurredOn or tx.occurred_on)
        if target.status != 'open' or target.paid_amount:
            raise HTTPException(409, 'A fatura de destino não está aberta.')
        statement.total_amount = Decimal(statement.total_amount) - Decimal(tx.amount)
        target.total_amount = Decimal(target.total_amount) + (body.amount or Decimal(tx.amount))
        tx.statement_id = target.id
    for field, attr in [('amount', 'amount'), ('description', 'description'), ('categoryId', 'category_id'), ('occurredOn', 'occurred_on')]:
        if field in body.model_fields_set:
            setattr(tx, attr, getattr(body, field))
    if body.saveRule:
        key = merchant_key(tx.merchant_original)
        if not key:
            raise HTTPException(409, 'O evento não contém estabelecimento para salvar uma regra.')
        rule = db.query(ApplePayCategoryRule).filter_by(integration_id=row.id, merchant_key=key).first()
        if not rule:
            rule = ApplePayCategoryRule(integration_id=row.id, merchant_key=key)
            db.add(rule)
        rule.category_id = body.categoryId
    if 'categoryId' in body.model_fields_set and body.categoryId and tx.integration_event_id:
        event = db.query(ApplePayEvent).filter_by(id=tx.integration_event_id, integration_id=row.id).first()
        if event:
            event.review_required = False
    db.commit()
    return tx
