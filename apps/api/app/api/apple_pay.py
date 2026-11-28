from datetime import date
import hashlib
import re

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import JSONResponse
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.deps import get_verified_user, security
from app.core.config import settings
from app.core.database import get_db
from app.core.rate_limit import auth_rate_limiter, RateLimitExceeded, RateLimitUnavailable
from app.models.integration import ApplePayIntegration, ApplePayMapping, ApplePayEvent
from app.models.transaction import Transaction
from app.models.user import User
from app.schemas.apple_pay import IncomingTransaction, TokenRequest, SettingsUpdate, MappingInput, ConnectionTest, ImportedEdit
from app.schemas.financial import TransactionResponse
from app.services import apple_pay_service as service, financial_service as fs

router = APIRouter(prefix='/integrations/apple-pay', tags=['apple-pay'])


def limit(bucket, identity, count):
    try:
        auth_rate_limiter.check(bucket, identity, count, 60)
    except RateLimitExceeded as error:
        raise HTTPException(429, 'Muitas solicitações. Aguarde e tente novamente.', headers={'Retry-After': str(error.retry_after)}) from None
    except RateLimitUnavailable:
        raise HTTPException(503, 'Proteção temporariamente indisponível.', headers={'Retry-After': '30'}) from None


def _is_https_request(request: Request) -> bool:
    if request.url.scheme == 'https':
        return True
    direct_host = request.client.host if request.client else ''
    if direct_host in settings.proxy_ips:
        forwarded_proto = request.headers.get('x-forwarded-proto', '').split(',', 1)[0].strip().lower()
        return forwarded_proto == 'https'
    return False


def integration_auth(request: Request, credentials=Depends(security), db: Session = Depends(get_db)):
    if settings.environment.lower() == 'production' and not _is_https_request(request):
        raise HTTPException(400, 'HTTPS obrigatório.')
    def invalid():
        # The Next.js proxy may share one address across users. Only bad credentials
        # consume this bucket; valid integrations have an independent per-ID limit.
        limit('apple-pay-invalid', request.client.host if request.client else 'unknown', 120)
        raise HTTPException(401, 'Token de integração inválido ou indisponível.')
    token = credentials.credentials
    if not token.startswith('nexo_ap_') or len(token) > 128:
        invalid()
    row = db.query(ApplePayIntegration).filter_by(token_hash=hashlib.sha256(token.encode()).hexdigest()).with_for_update().first()
    if not row or not row.enabled or row.revoked_at or (row.expires_at and service.utc(row.expires_at) <= service.now()):
        invalid()
    user = db.query(User).filter_by(id=row.user_id).first()
    if not user or user.email_verified_at is None:
        invalid()
    limit('apple-pay-integration', str(row.id), 60)
    row.last_used_at = service.now()
    return row


@router.get('')
def state(user=Depends(get_verified_user), db: Session = Depends(get_db)):
    row = service.integration_for_user(db, user.id)
    if not row:
        return {'status': 'inactive', 'enabled': False, 'hasCredential': False, 'mappings': [], 'importedCount': 0, 'pendingCount': 0, 'lastSyncAt': None, 'defaultCategoryId': None, 'defaultReference': None}
    expired = bool(row.expires_at and service.utc(row.expires_at) <= service.now())
    mappings = db.query(ApplePayMapping).filter_by(integration_id=row.id).order_by(ApplePayMapping.id).all()
    counts = dict(db.query(ApplePayEvent.status, func.count(ApplePayEvent.id)).filter_by(integration_id=row.id).group_by(ApplePayEvent.status).all())
    return {'status': 'revoked' if row.revoked_at else 'expired' if expired else 'active' if row.enabled and row.token_hash else 'inactive',
            'enabled': row.enabled, 'hasCredential': bool(row.token_hash), 'lastSyncAt': row.last_sync_at, 'lastUsedAt': row.last_used_at, 'expiresAt': row.expires_at,
            'defaultCategoryId': row.default_category_id, 'defaultReference': row.default_reference,
            'importedCount': counts.get('created', 0), 'pendingCount': counts.get('pending', 0) + counts.get('failed', 0),
            'mappings': [{'reference': m.external_reference, 'accountId': m.account_id, 'cardId': m.card_id} for m in mappings]}


@router.post('/token', status_code=201)
def issue(body: TokenRequest, user=Depends(get_verified_user), db: Session = Depends(get_db)):
    limit('apple-pay-token', str(user.id), 10)
    return service.issue_token(db, user.id, body.expiresInDays)


@router.delete('/token')
def revoke(user=Depends(get_verified_user), db: Session = Depends(get_db)):
    row = service.integration_for_user(db, user.id)
    if row:
        row.token_hash = None
        row.revoked_at = service.now()
        row.enabled = False
        db.commit()
    return {'success': True}


@router.put('/settings')
def update_settings(body: SettingsUpdate, user=Depends(get_verified_user), db: Session = Depends(get_db)):
    if body.defaultCategoryId is not None:
        service.category(db, user.id, body.defaultCategoryId)
    row = service.integration_for_user(db, user.id, create=True)
    if body.defaultReference is not None and not db.query(ApplePayMapping).filter_by(integration_id=row.id, external_reference=body.defaultReference).first():
        raise HTTPException(404, 'Referência vinculada não encontrada.')
    for field, attr in [('enabled', 'enabled'), ('defaultCategoryId', 'default_category_id'), ('defaultReference', 'default_reference')]:
        if field in body.model_fields_set:
            if field == 'enabled' and body.enabled is None:
                raise HTTPException(422, 'Informe se a integração está ativa.')
            setattr(row, attr, getattr(body, field))
    db.commit()
    return state(user, db)


@router.put('/mappings/{reference}')
def put_mapping(reference: str, body: MappingInput, user=Depends(get_verified_user), db: Session = Depends(get_db)):
    if not re.fullmatch(r'[a-zA-Z0-9_-]{1,80}', reference):
        raise HTTPException(422, 'Referência inválida. Use letras, números, hífen ou sublinhado.')
    if body.cardId:
        card = fs._get_card(db, user.id, body.cardId)
        if card.is_archived:
            raise HTTPException(409, 'Cartão arquivado.')
        account = fs.get_account(db, user.id, card.payment_account_id)
    else:
        account = fs.get_account(db, user.id, body.accountId)
    if account.is_archived:
        raise HTTPException(409, 'Conta arquivada.')
    row = service.integration_for_user(db, user.id, create=True)
    mapping = db.query(ApplePayMapping).filter_by(integration_id=row.id, external_reference=reference).first()
    if not mapping:
        mapping = ApplePayMapping(integration_id=row.id, external_reference=reference)
        db.add(mapping)
    mapping.account_id, mapping.card_id = body.accountId, body.cardId
    db.commit()
    return {'success': True}


@router.delete('/mappings/{reference}')
def delete_mapping(reference: str, user=Depends(get_verified_user), db: Session = Depends(get_db)):
    row = service.integration_for_user(db, user.id)
    if row:
        db.query(ApplePayMapping).filter_by(integration_id=row.id, external_reference=reference).delete()
        if row.default_reference == reference:
            row.default_reference = None
        db.commit()
    return {'success': True}


@router.post('/transactions')
def receive(body: IncomingTransaction, row=Depends(integration_auth), db: Session = Depends(get_db)):
    status, result = service.ingest(db, row, body)
    return JSONResponse(result, status_code=status)


@router.post('/test')
def connectivity(body: ConnectionTest, row=Depends(integration_auth), db: Session = Depends(get_db)):
    mapping = service.resolve_mapping(db, row, body.cardReference)
    category_id, _ = service.determine_category(db, row, None)
    db.commit()
    return {'success': mapping is not None and category_id is not None, 'status': 'test', 'financialWrite': False,
            'mappingValid': mapping is not None, 'categoryValid': category_id is not None}


@router.get('/events')
def events(status: str | None = None, cardReference: str | None = None, startDate: date | None = None,
           endDate: date | None = None, limit: int = Query(100, ge=1, le=200), offset: int = Query(0, ge=0),
           user=Depends(get_verified_user), db: Session = Depends(get_db)):
    row = service.integration_for_user(db, user.id)
    if not row:
        return []
    query = db.query(ApplePayEvent).filter_by(integration_id=row.id)
    if status:
        if status not in {'created', 'pending', 'failed'}:
            raise HTTPException(422, 'Status inválido.')
        query = query.filter_by(status=status)
    if cardReference:
        query = query.filter_by(card_reference=cardReference)
    if startDate:
        query = query.filter(ApplePayEvent.occurred_on >= startDate)
    if endDate:
        query = query.filter(ApplePayEvent.occurred_on <= endDate)
    result = []
    for event in query.order_by(ApplePayEvent.id.desc()).offset(offset).limit(limit).all():
        tx = db.query(Transaction).filter_by(id=event.transaction_id, user_id=user.id).first() if event.transaction_id else None
        account = fs.get_account(db, user.id, tx.account_id) if tx else None
        card = fs._get_card(db, user.id, tx.credit_card_id) if tx and tx.credit_card_id else None
        cat = db.query(service.Category).filter_by(id=tx.category_id, user_id=user.id).first() if tx else None
        result.append({'id': event.id, **service.event_result(event), 'receivedAt': event.received_at,
            'occurredAt': event.payload['occurredAt'], 'processedAt': event.processed_at,
            'merchant': event.payload.get('merchant'), 'amount': str(tx.amount) if tx else event.payload['amount'],
            'currency': event.payload['currency'], 'cardReference': event.card_reference,
            'accountId': tx.account_id if tx else None, 'cardId': tx.credit_card_id if tx else None,
            'destination': card.name if card else account.name if account else None,
            'categoryId': tx.category_id if tx else None, 'category': cat.name if cat else None,
            'deleted': tx.is_deleted if tx else False})
    return result


@router.post('/events/{event_id}/retry')
def retry(event_id: int, user=Depends(get_verified_user), db: Session = Depends(get_db)):
    row = service.integration_for_user(db, user.id)
    if not row:
        raise HTTPException(404, 'Evento não encontrado.')
    event = db.query(ApplePayEvent).filter_by(id=event_id, integration_id=row.id).first()
    if not event:
        raise HTTPException(404, 'Evento não encontrado.')
    if not row.enabled or row.revoked_at or not row.token_hash or (row.expires_at and service.utc(row.expires_at) <= service.now()):
        raise HTTPException(409, 'Reative a integração antes de reprocessar.')
    status, result = service.ingest(db, row, IncomingTransaction.model_validate(event.payload), retry=True)
    return JSONResponse(result, status_code=status)


@router.patch('/transactions/{transaction_id}', response_model=TransactionResponse)
def edit(transaction_id: int, body: ImportedEdit, user=Depends(get_verified_user), db: Session = Depends(get_db)):
    return service.edit_import(db, user.id, transaction_id, body)
